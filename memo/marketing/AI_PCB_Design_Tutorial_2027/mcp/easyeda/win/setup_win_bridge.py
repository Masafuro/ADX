#!/usr/bin/env python3
"""
Interactive Windows setup helper for EasyEDA Pro Bridge (non-resident SSH reverse tunnel).

Standard library only (Python 3.8+). Safe to run either:
  - Inside a cloned ADX repo (agent/easyeda/win/setup_win_bridge.py), or
  - As a standalone single script copied to a new Windows 10/11 PC.

What it automates:
  1. Checks ssh / scp / ssh-keygen and EasyEDA Pro CLI (`easyeda-pro doctor`).
  2. Creates ~/.ssh/id_ed25519 if missing and copies the public key to clipboard when needed.
  3. Safely adds/updates the target Host block in ~/.ssh/config (with timestamped backup).
  4. Tests key-based SSH auth to Ubuntu (pauses cleanly until public key is registered).
  5. Installs launcher files into %USERPROFILE%\\easyeda-bridge (local copy or scp).
  6. Generates a fresh 32-char hex Bearer token, writes bridge.config.local.ps1, and
     securely syncs the token to Ubuntu (~/.config/easyeda-bridge/token, mode 600) via SSH stdin.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import secrets
import shutil
import socket
import subprocess
import sys
from pathlib import Path, PurePosixPath
from typing import List, Optional, Tuple

DEFAULT_ALIAS = "AG-G3"
DEFAULT_USER = "ubuntu"
DEFAULT_SSH_PORT = 22
DEFAULT_MCP_PORT = 3030
DEFAULT_REMOTE_WIN_DIR = "/home/ubuntu/AgentWorkspace/Dev/github/ADX/agent/easyeda/win"
LAUNCHER_FILES = (
    "start_easyeda_bridge.bat",
    "start_easyeda_bridge.ps1",
    "bridge.config.example.ps1",
    ".gitignore",
)


def configure_console_utf8() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def step_header(step: str, title: str) -> None:
    print(f"\n=== {step} {title} ===")


def ok(msg: str) -> None:
    print(f"  [OK]   {msg}")


def warn(msg: str) -> None:
    print(f"  [WARN] {msg}")


def fail(msg: str) -> None:
    print(f"  [FAIL] {msg}")


def info(msg: str) -> None:
    print(f"  [INFO] {msg}")


def mask_token(token: str) -> str:
    if len(token) <= 4:
        return "*" * len(token)
    return f"{token[:4]}{'*' * min(8, len(token) - 4)} (len={len(token)})"


def prompt_str(label: str, default: Optional[str] = None, pattern: Optional[str] = None) -> str:
    while True:
        suffix = f" [{default}]" if default else ""
        raw = input(f"  {label}{suffix}: ").strip()
        value = raw if raw else (default or "")
        if not value:
            print("    -> Value cannot be empty. Please enter a value.")
            continue
        if pattern and not re.fullmatch(pattern, value):
            print(f"    -> Contains disallowed characters ({pattern}).")
            continue
        return value


def prompt_int(label: str, default: int, min_val: int = 1, max_val: int = 65535) -> int:
    while True:
        raw = input(f"  {label} [{default}]: ").strip()
        if not raw:
            return default
        try:
            val = int(raw)
        except ValueError:
            print("    -> Please enter an integer.")
            continue
        if not (min_val <= val <= max_val):
            print(f"    -> Please enter a value between {min_val} and {max_val}.")
            continue
        return val


def prompt_yes_no(label: str, default: bool = True) -> bool:
    hint = "Y/n" if default else "y/N"
    while True:
        raw = input(f"  {label} [{hint}]: ").strip().lower()
        if not raw:
            return default
        if raw in ("y", "yes"):
            return True
        if raw in ("n", "no"):
            return False
        print("    -> Please enter y or n.")


def copy_to_clipboard(text: str) -> bool:
    clip = shutil.which("clip") or shutil.which("clip.exe")
    if not clip:
        return False
    try:
        subprocess.run([clip], input=text.encode("utf-8"), check=True)
        return True
    except Exception:
        return False


def find_easyeda_executable() -> Optional[str]:
    found = shutil.which("easyeda-pro")
    if found:
        return found
    candidates = [
        Path(r"C:\Program Files\easyeda-pro\easyeda-pro.exe"),
        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "easyeda-pro" / "easyeda-pro.exe",
    ]
    for cand in candidates:
        if cand.is_file():
            return str(cand)
    return None


def check_prerequisites() -> None:
    step_header("[1/6]", "Check prerequisites & EasyEDA Pro")

    missing = [cmd for cmd in ("ssh", "ssh-keygen", "scp") if not shutil.which(cmd)]
    if missing:
        fail(f"Required commands not found: {', '.join(missing)}")
        print("  Enable the OpenSSH Client in Windows Optional Features.")
        sys.exit(1)
    ok("OpenSSH client (ssh / ssh-keygen / scp) found.")

    easyeda_exe = find_easyeda_executable()
    if not easyeda_exe:
        warn("'easyeda-pro' was not found on PATH.")
        info(r"Add the install directory (usually C:\Program Files\easyeda-pro\) to PATH.")
        return

    ok(f"easyeda-pro: {easyeda_exe}")
    if not shutil.which("easyeda-pro"):
        warn("start_easyeda_bridge.ps1 looks up 'easyeda-pro' on PATH. Adding it to PATH is recommended.")

    try:
        res = subprocess.run(
            [easyeda_exe, "doctor"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
        )
        raw = (res.stdout or "").strip()
        if raw:
            data = json.loads(raw)
            val = data.get("value") or {}
            if data.get("ok") and val.get("connected"):
                ok(
                    f"EasyEDA Pro GUI connected "
                    f"(bridgeVersion={val.get('bridgeVersion')}, versionMatch={val.get('versionMatch')})"
                )
            else:
                warn("EasyEDA Pro GUI is not connected (connected=false). You can start it later.")
        else:
            warn(f"'easyeda-pro doctor' produced no output (exit={res.returncode}).")
    except Exception as exc:
        warn(f"Warning while checking 'easyeda-pro doctor': {exc}")


def ensure_ssh_key() -> Tuple[Path, str]:
    step_header("[2/6]", "Check / generate SSH key (~/.ssh/id_ed25519)")

    ssh_dir = Path.home() / ".ssh"
    ssh_dir.mkdir(parents=True, exist_ok=True)
    key_path = ssh_dir / "id_ed25519"
    pub_path = ssh_dir / "id_ed25519.pub"

    if key_path.is_file() and pub_path.is_file():
        ok(f"Found existing SSH key: {key_path}")
    else:
        info("No SSH key (id_ed25519) found; generating a new one with an empty passphrase for non-interactive use.")
        comment = f"easyeda-bridge@{socket.gethostname()}"
        subprocess.run(
            ["ssh-keygen", "-t", "ed25519", "-f", str(key_path), "-N", "", "-C", comment],
            check=True,
        )
        ok(f"Generated new SSH key: {key_path}")

    pub_key = pub_path.read_text(encoding="utf-8").strip()
    if not pub_key.startswith("ssh-"):
        fail(f"Unexpected public key format: {pub_path}")
        sys.exit(1)

    ok(f"Loaded public key ({pub_key.split()[0]} ... {pub_key.split()[-1]})")
    return key_path, pub_key


def find_ssh_host_block(lines: List[str], alias: str) -> Optional[Tuple[int, int]]:
    """Return (start_idx, end_idx) slice of the matching Host block, or None."""
    target = alias.lower()
    start: Optional[int] = None
    for idx, line in enumerate(lines):
        m_host = re.match(r"^\s*Host\s+(.+)$", line, flags=re.IGNORECASE)
        m_match = re.match(r"^\s*Match\s+", line, flags=re.IGNORECASE)
        if start is not None and (m_host or m_match):
            return (start, idx)
        if start is None and m_host:
            patterns = m_host.group(1).split("#", 1)[0].split()
            if any(p.lower() == target for p in patterns):
                start = idx
    if start is not None:
        return (start, len(lines))
    return None


def upsert_ssh_config_text(existing: str, alias: str, block_text: str) -> str:
    lines = existing.splitlines()
    found = find_ssh_host_block(lines, alias)
    new_block_lines = block_text.strip().splitlines()

    if found is not None:
        s, e = found
        # Preserve one blank line separation cleanly
        before = lines[:s]
        after = lines[e:]
        result_lines = before + new_block_lines + ([""] if after and after[0].strip() else []) + after
    else:
        result_lines = list(lines)
        if result_lines and result_lines[-1].strip() != "":
            result_lines.append("")
        result_lines.extend(new_block_lines)

    return "\n".join(result_lines).rstrip("\n") + "\n"


def format_host_block(alias: str, hostname: str, port: int, user: str) -> str:
    return (
        f"Host {alias}\n"
        f"    HostName {hostname}\n"
        f"    Port {port}\n"
        f"    User {user}\n"
        f"    IdentityFile ~/.ssh/id_ed25519\n"
    )


def backup_file(path: Path) -> Optional[Path]:
    if not path.is_file():
        return None
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    bak = path.with_name(f"{path.name}.bak.{ts}")
    shutil.copy2(path, bak)
    return bak


def fix_windows_ssh_config_acl(config_path: Path) -> None:
    """Restrict ~/.ssh/config ACL on Windows so OpenSSH does not reject inherited user permissions."""
    if os.name != "nt" or not config_path.is_file():
        return
    icacls = shutil.which("icacls")
    if not icacls:
        return
    user_id = os.environ.get("USERNAME", "")
    domain = os.environ.get("USERDOMAIN", "")
    principal = f"{domain}\\{user_id}" if (domain and user_id) else user_id
    if not principal:
        return
    res = subprocess.run(
        [
            icacls,
            str(config_path),
            "/inheritance:r",
            "/grant:r",
            f"{principal}:(F)",
            "*S-1-5-18:(F)",
            "*S-1-5-32-544:(F)",
        ],
        capture_output=True,
        text=True,
        errors="replace",
    )
    if res.returncode == 0:
        ok("Updated ~/.ssh/config ACL for Windows OpenSSH.")
    else:
        warn(f"Failed to update ~/.ssh/config ACL: {(res.stderr or res.stdout).strip()}")


def configure_ssh_config(
    alias: str,
    hostname: Optional[str],
    port: Optional[int],
    user: str,
    force_edit: bool = False,
) -> None:
    step_header("[3/6]", f"Configure ~/.ssh/config (Host {alias})")

    config_path = Path.home() / ".ssh" / "config"
    existing_text = config_path.read_text(encoding="utf-8", errors="replace") if config_path.is_file() else ""
    existing_lines = existing_text.splitlines()
    found = find_ssh_host_block(existing_lines, alias)

    if found is not None and not force_edit and hostname is None and port is None:
        s, e = found
        ok(f"Host {alias} is already defined:")
        for line in existing_lines[s:e]:
            print(f"    {line}")
        if prompt_yes_no("Keep this existing configuration?", default=True):
            return

    info("Enter the Ubuntu (LXD) connection details from your laptop's ~/.ssh/config.")
    chosen_host = hostname or prompt_str("HostName (Ubuntu LAN IP or hostname)", pattern=r"[A-Za-z0-9._:-]+")
    chosen_port = port if port is not None else prompt_int("Port (SSH port)", default=DEFAULT_SSH_PORT)
    chosen_user = prompt_str("User", default=user, pattern=r"[A-Za-z0-9._-]+")

    block = format_host_block(alias, chosen_host, chosen_port, chosen_user)
    if config_path.is_file():
        bak = backup_file(config_path)
        if bak:
            info(f"Backed up existing config to: {bak}")

    updated = upsert_ssh_config_text(existing_text, alias, block)
    config_path.parent.mkdir(parents=True, exist_ok=True)
    config_path.write_text(updated, encoding="utf-8", newline="\n")
    ok(f"Wrote Host {alias} to ~/.ssh/config.")
    fix_windows_ssh_config_acl(config_path)


def test_ssh_connection(alias: str, remote_win_dir: str) -> Tuple[bool, str]:
    remote_check_dir = str(PurePosixPath(remote_win_dir.rstrip("/")).parent)
    cmd = [
        "ssh",
        "-o",
        "BatchMode=yes",
        "-o",
        "ConnectTimeout=8",
        "-o",
        "StrictHostKeyChecking=accept-new",
        alias,
        f"test -d '{remote_check_dir}' && echo EASYEDA_SSH_OK",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode == 0 and "EASYEDA_SSH_OK" in (res.stdout or ""):
        return True, ""
    detail = ((res.stderr or "") + "\n" + (res.stdout or "")).strip()
    return False, detail


def verify_ssh_with_handoff(alias: str, pub_key: str, remote_win_dir: str, user: str) -> None:
    step_header("[4/6]", f"Verify SSH connectivity (ssh {alias})")

    while True:
        passed, detail = test_ssh_connection(alias, remote_win_dir)
        if passed:
            ok(f"Key-based SSH login to {alias} and workspace check succeeded.")
            return

        warn(f"ssh {alias} did not succeed yet.")
        if detail:
            for line in detail.splitlines()[:6]:
                print(f"    ssh: {line}")

        copied = copy_to_clipboard(pub_key)
        print("\n  --- Public key for this machine (add this line to ~/.ssh/authorized_keys on Ubuntu) ---")
        print(f"  {pub_key}")
        print("  --------------------------------------------------------------------------------------")
        if copied:
            ok("Copied public key to clipboard.")
        print("  How to register:")
        print("    (A) Paste the line above into the agent chat to have it registered")
        print("    (B) Add it directly on Ubuntu:")
        print(f"        printf '%s\\n' '{pub_key}' >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys")

        choice = input("\n  After registering, press [Enter] to retry / [e] edit .ssh/config / [q] quit: ").strip().lower()
        if choice == "q":
            info("Aborted. Re-run the same command after registering the public key.")
            sys.exit(0)
        if choice == "e":
            configure_ssh_config(alias=alias, hostname=None, port=None, user=user, force_edit=True)


def install_launcher_files(alias: str, target_dir: Path, remote_win_dir: str) -> None:
    step_header("[5/6]", f"Install launcher files ({target_dir})")

    target_dir.mkdir(parents=True, exist_ok=True)
    script_dir = Path(__file__).resolve().parent

    local_has_all = all((script_dir / name).is_file() for name in LAUNCHER_FILES)
    if local_has_all:
        if script_dir.resolve() == target_dir.resolve():
            ok("Launcher files are already present in the target directory.")
        else:
            for name in LAUNCHER_FILES:
                shutil.copy2(script_dir / name, target_dir / name)
            ok(f"Copied launcher files ({len(LAUNCHER_FILES)} files) from local directory.")
        return

    info("Running standalone; fetching launcher files from Ubuntu via scp...")
    for name in LAUNCHER_FILES:
        remote_spec = f"{alias}:{remote_win_dir.rstrip('/')}/{name}"
        dest = str(target_dir / name)
        res = subprocess.run(
            ["scp", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=accept-new", remote_spec, dest],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if res.returncode != 0:
            fail(f"scp failed: {remote_spec}")
            if res.stderr:
                print(f"    {res.stderr.strip()}")
            sys.exit(1)
    ok(f"Fetched launcher files ({len(LAUNCHER_FILES)} files) from Ubuntu.")


def sync_token_to_ubuntu(alias: str, token: str) -> None:
    remote_cmd = (
        "umask 077 && mkdir -p ~/.config/easyeda-bridge && chmod 700 ~/.config/easyeda-bridge && "
        "cat > ~/.config/easyeda-bridge/token && chmod 600 ~/.config/easyeda-bridge/token && "
        "wc -c < ~/.config/easyeda-bridge/token"
    )
    res = subprocess.run(
        ["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=accept-new", alias, remote_cmd],
        input=token.encode("ascii"),
        capture_output=True,
    )
    if res.returncode != 0:
        fail("Failed to sync token to Ubuntu.")
        err = res.stderr.decode("utf-8", errors="replace").strip()
        if err:
            print(f"    {err}")
        sys.exit(1)
    byte_count = res.stdout.decode("utf-8", errors="replace").strip()
    if byte_count != str(len(token)):
        fail(f"Ubuntu token byte count mismatch (expected={len(token)}, actual={byte_count}).")
        sys.exit(1)
    ok(f"Updated ~/.config/easyeda-bridge/token on Ubuntu (chmod 600, {byte_count} bytes).")


def fetch_existing_ubuntu_token(alias: str) -> Optional[str]:
    res = subprocess.run(
        [
            "ssh",
            "-o",
            "BatchMode=yes",
            "-o",
            "StrictHostKeyChecking=accept-new",
            alias,
            "test -r ~/.config/easyeda-bridge/token && tr -d '\\r\\n' < ~/.config/easyeda-bridge/token",
        ],
        capture_output=True,
    )
    if res.returncode != 0:
        return None
    token = res.stdout.decode("ascii", errors="ignore").strip()
    return token if len(token) >= 16 else None


def configure_bridge_local_and_token(alias: str, target_dir: Path, mcp_port: int, keep_token: bool) -> None:
    step_header("[6/6]", "Create bridge.config.local.ps1 & sync auth token")

    cfg_path = target_dir / "bridge.config.local.ps1"
    if cfg_path.is_file():
        bak = backup_file(cfg_path)
        if bak:
            info(f"Backed up existing bridge.config.local.ps1 to: {bak}")

    token: Optional[str] = None
    if keep_token:
        info("Reading existing token from Ubuntu...")
        token = fetch_existing_ubuntu_token(alias)
        if token:
            ok(f"Retrieved existing token: {mask_token(token)}")
        else:
            warn("No valid existing token found on Ubuntu; generating a new one instead.")

    rotate = token is None
    if rotate:
        token = secrets.token_hex(16)  # 32 hex chars
        ok(f"Generated new auth token: {mask_token(token)}")

    ps_content = (
        "# Auto-generated by setup_win_bridge.py (git-ignored)\r\n"
        "$UBUNTU_USER = \"\"\r\n"
        f"$UBUNTU_HOST = \"{alias}\"\r\n"
        "$SSH_PORT    = \"\"\r\n"
        "$SSH_KEY     = \"\"\r\n"
        f"$MCP_PORT    = {mcp_port}\r\n"
        f"$MCP_TOKEN   = \"{token}\"\r\n"
    )
    cfg_path.write_bytes(ps_content.encode("ascii"))
    ok(f"Created: {cfg_path}")

    if rotate:
        sync_token_to_ubuntu(alias, token)
    else:
        ok("Keeping existing token (no update needed on Ubuntu).")


def parse_args() -> argparse.Namespace:
    default_target = str(Path.home() / "easyeda-bridge")
    parser = argparse.ArgumentParser(
        description="Interactive Windows setup helper for EasyEDA Pro Bridge (SSH reverse tunnel)"
    )
    parser.add_argument("--alias", default=DEFAULT_ALIAS, help=f"Host alias in ~/.ssh/config (default: {DEFAULT_ALIAS})")
    parser.add_argument("--hostname", default=None, help="Ubuntu LAN IP or hostname")
    parser.add_argument("--port", type=int, default=None, help="SSH port number (e.g., 22, 2222)")
    parser.add_argument("--user", default=DEFAULT_USER, help=f"SSH username (default: {DEFAULT_USER})")
    parser.add_argument("--mcp-port", type=int, default=DEFAULT_MCP_PORT, help=f"MCP port (default: {DEFAULT_MCP_PORT})")
    parser.add_argument("--target-dir", default=default_target, help=f"Install directory (default: {default_target})")
    parser.add_argument("--remote-win-dir", default=DEFAULT_REMOTE_WIN_DIR, help="Path to agent/easyeda/win on Ubuntu")
    parser.add_argument(
        "--keep-token",
        action="store_true",
        help="Reuse existing token on Ubuntu instead of generating and syncing a new one",
    )
    return parser.parse_args()


def main() -> None:
    configure_console_utf8()
    args = parse_args()

    if not re.fullmatch(r"[A-Za-z0-9._-]+", args.alias):
        fail(f"Invalid --alias: {args.alias}")
        sys.exit(1)

    target_dir = Path(args.target_dir).expanduser()

    print("=================================================================")
    print(" EasyEDA Pro Bridge -- Windows Setup Helper")
    print("=================================================================")

    check_prerequisites()
    _, pub_key = ensure_ssh_key()
    configure_ssh_config(alias=args.alias, hostname=args.hostname, port=args.port, user=args.user)
    verify_ssh_with_handoff(alias=args.alias, pub_key=pub_key, remote_win_dir=args.remote_win_dir, user=args.user)
    install_launcher_files(alias=args.alias, target_dir=target_dir, remote_win_dir=args.remote_win_dir)
    configure_bridge_local_and_token(
        alias=args.alias,
        target_dir=target_dir,
        mcp_port=args.mcp_port,
        keep_token=args.keep_token,
    )

    bat_path = target_dir / "start_easyeda_bridge.bat"
    print("\n=================================================================")
    print(" Setup Complete")
    print("=================================================================")
    print(f"  Install dir : {target_dir}")
    print(f"  SSH Host    : {args.alias}")
    print(f"  MCP Port    : {args.mcp_port}")
    print("\n  Next steps:")
    print("    1. Make sure the EasyEDA Pro desktop GUI is running")
    print(f"    2. Start the launcher:\n         cd \"{target_dir}\"\n         .\\start_easyeda_bridge.bat")
    print(
        f"    3. Run the 4-step diagnostic check on Ubuntu:\n"
        f"         /home/ubuntu/AgentWorkspace/Dev/github/ADX/agent/easyeda/ubuntu/check_bridge.sh {args.mcp_port}"
    )

    if os.name == "nt" and bat_path.is_file():
        if prompt_yes_no("\nStart start_easyeda_bridge.bat now?", default=False):
            subprocess.run(["cmd", "/c", str(bat_path)], cwd=str(target_dir))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n  [INFO] Aborted.")
        sys.exit(130)
