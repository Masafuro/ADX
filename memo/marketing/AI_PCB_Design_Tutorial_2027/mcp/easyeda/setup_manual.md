# EasyEDA Pro Agent Setup Manual

Initial setup guide for controlling the **EasyEDA Pro desktop client** on a Windows development PC within the local network from an AI agent (such as Antigravity) running on Ubuntu (LXD container).

- **Architecture**: Non-resident design with no persistent services (such as `sshd`) on Windows; connect safely on demand via a `.bat` launcher and an **SSH reverse tunnel**.
- **Audience**: Developers reproducing this environment on another PC or new setup. For daily startup, shutdown, and usage, see [operation_manual.md](operation_manual.md).

---

## 1. Prerequisites and Verified Environment

| Item | Windows Dev PC | Ubuntu (LXD Container) |
| :--- | :--- | :--- |
| OS | Windows 10 / 11 (x64) | Ubuntu 22.04+ (LXD container supported) |
| Required software | EasyEDA Pro Desktop (International edition, **v4.1.70+**, verified on `4.1.105`) | Node.js **v20+** (verified on `v20.20.2`), `curl`, `python3` |
| SSH | Built-in OpenSSH **client** (`ssh.exe`; no resident service needed) | `sshd` running (key-based login from Windows enabled) |
| Firewall | **No inbound ports required** (outbound SSH from Windows only) | Reachable via SSH on the LAN |

---

## 2. Step 1: Install EasyEDA Pro Desktop on Windows

### 2.1 Installation and Sign-In
1. Download and install **EasyEDA Pro Desktop (International edition / v4.1.70 or later)** from the [EasyEDA download page](https://easyeda.com/page/download).
2. Launch it and sign in with your existing EasyEDA account (shared with the Web edition).

### 2.2 Verify or Switch to Half-Offline Mode
To keep agent-managed local `.eprj3` files isolated from production cloud data, use **Half-Offline Mode** (projects stored locally; LCSC system library accessed online).

- Open **gear icon (Settings)** at the top right of the start page, or **right-click start page -> Setting -> Switch Run Mode** (or top menu **Setting -> Desktop Client Setting -> Running Mode Setting**), and select **Half-Offline Mode**.
- Local projects are stored by default in `%USERPROFILE%\Documents\EasyEDA-Pro\projects`.

### 2.3 Verify CLI Connectivity (PowerShell)
With the EasyEDA Pro GUI running, open Windows PowerShell and run:

> **Tips**: Because `easyeda-pro.exe` is a GUI subsystem executable, append **`| Out-Host`** in PowerShell so it waits for completion and prints output cleanly. To avoid garbled non-ASCII comments, run `[Console]::OutputEncoding = [System.Text.Encoding]::UTF8` first.

```powershell
# Check CLI version and help (if not in PATH, add C:\Program Files\easyeda-pro\ to PATH)
easyeda-pro --help | Out-Host

# Check MCP server options (verify --host / --port / --token are available)
easyeda-pro --mcp --help | Out-Host

# Verify connection to the GUI bridge
easyeda-pro doctor | Out-Host
```

**Expected result**: The `doctor` JSON output returns `"ok": true`, `"connected": true`, and `"versionMatch": true`.

---

## 3. Step 2: Verify Windows -> Ubuntu (LXD) SSH Key Authentication

Confirm that Windows PowerShell can log in to the Ubuntu environment (or LXD container) where the agent runs **without a password prompt (key authentication)**.

```powershell
# Verify OpenSSH client is available
ssh -V

# Using your SSH config Host alias (e.g., AG-G3), confirm the workspace is visible
ssh AG-G3 "ls /home/ubuntu/AgentWorkspace/Dev/github/ADX/mcp/easyeda"
```

- **Check (LXD environments)**: If `checklist.md` and `win` appear in the listing, SSH is landing directly inside the **LXD container** rather than the host.
- If `~/.ssh/config` defines a custom port (e.g., `Port 2222`) or key file (`IdentityFile`), set `$UBUNTU_HOST` in `bridge.config.local.ps1` to that `Host` alias in the next step.

---

## 4. Step 3: Deploy and Configure the Non-Resident Windows Launcher

### 4.1 Copy the Launcher Files
Copy the repository's `mcp/easyeda/win/` directory to any folder on Windows (e.g., `%USERPROFILE%\easyeda-bridge`).

```powershell
scp -r AG-G3:/home/ubuntu/AgentWorkspace/Dev/github/ADX/mcp/easyeda/win "$env:USERPROFILE\easyeda-bridge"
cd "$env:USERPROFILE\easyeda-bridge"
```

### 4.2 Create the Auth Token and Local Config File
Using `bridge.config.example.ps1` as a reference, create **`bridge.config.local.ps1`** (excluded from Git).

> **Important (common pitfall)**: When using a `~/.ssh/config` `Host` alias (such as `AG-G3`), **leave `$UBUNTU_USER`, `$SSH_PORT`, and `$SSH_KEY` as empty strings `""`**. Setting values like `22` or a hostname here overrides `~/.ssh/config` port (e.g., `2222`) and key settings, causing connection failures.

```powershell
$token = -join ((1..32) | ForEach-Object { '{0:x}' -f (Get-Random -Maximum 16) })
@"
`$UBUNTU_USER = ""
`$UBUNTU_HOST = "AG-G3"
`$SSH_PORT    = ""
`$SSH_KEY     = ""
`$MCP_PORT    = 3030
`$MCP_TOKEN   = "$token"
"@ | Set-Content -Encoding ASCII ".\bridge.config.local.ps1"

Write-Host "Generated Token (configure this same value on Ubuntu in Step 4): $token"
```

*(If connecting directly by IP without `~/.ssh/config`, explicitly set `$UBUNTU_USER = "ubuntu"`, `$UBUNTU_HOST = "<Ubuntu LAN IP>"`, `$SSH_PORT = 22`, and `$SSH_KEY = "$env:USERPROFILE\.ssh\id_ed25519"`.)*

---

## 5. Step 4: Store the Token on Ubuntu and Test Connectivity

### 5.1 Save the Token File (Not in Git, Mode 600)
In a terminal on Ubuntu, save the exact same token generated in Step 3:

```bash
mkdir -p ~/.config/easyeda-bridge && chmod 700 ~/.config/easyeda-bridge
printf '%s' '<TOKEN_GENERATED_IN_STEP_3>' > ~/.config/easyeda-bridge/token
chmod 600 ~/.config/easyeda-bridge/token
```

### 5.2 Start and Run the 4-Step Connectivity Check
1. With the EasyEDA Pro GUI running on Windows, execute:
   ```powershell
   cd "$env:USERPROFILE\easyeda-bridge"
   .\start_easyeda_bridge.bat
   ```
   - Steps `[1/5]` through `[4/5]` should show `[OK]`, and `[5/5]` should show `Authenticated to ... using "publickey".`.
2. Run the diagnostic script on Ubuntu:
   ```bash
   /home/ubuntu/AgentWorkspace/Dev/github/ADX/mcp/easyeda/ubuntu/check_bridge.sh 3030
   ```
   - Setup succeeds when `SUMMARY` shows `PASS` for all 4 items:
     ```text
     SUMMARY
       [1/4] Tunnel port  : PASS
       [2/4] Auth reject  : PASS
       [3/4] Initialize   : PASS (/mcp)
       [4/4] tools/list   : PASS
     ```

### 5.3 Verify Non-Resident Shutdown
1. Press **`Ctrl+C`** in the Windows `.bat` window.
2. Confirm `[CLEANUP]` displays `[OK] Port 127.0.0.1:3030 is closed (non-resident verified).`, then press a key to close the window.
3. Run `check_bridge.sh 3030` again on Ubuntu and verify `[1/4] Tunnel port : FAIL` (port closed).

---

## 6. Step 5: Register the MCP Server in Antigravity on Ubuntu

Add the following to `~/.gemini/config/mcp_config.json` on Ubuntu. The token is read dynamically from `~/.config/easyeda-bridge/token`, so no secrets are stored in `mcp_config.json`.

```json
{
  "mcpServers": {
    "easyeda-pro": {
      "command": "node",
      "args": [
        "/home/ubuntu/AgentWorkspace/Dev/github/ADX/mcp/easyeda/ubuntu/easyeda_mcp_stdio.mjs"
      ]
    }
  }
}
```

### Post-Registration Check
1. Validate JSON syntax:
   ```bash
   python3 -m json.tool ~/.gemini/config/mcp_config.json
   ```
2. Open **Additional Options (...) > MCP Servers** in the Antigravity UI and confirm `easyeda-pro` is registered.
   - **Note**: [easyeda_mcp_stdio.mjs](ubuntu/easyeda_mcp_stdio.mjs) supports **offline standby mode**, so Antigravity starts cleanly even when the Windows `.bat` bridge is stopped, and tool calls work without restart as soon as `.bat` is launched.

---

## 7. Troubleshooting (Verified Cases)

| Symptom | Cause | Fix |
| :--- | :--- | :--- |
| `easyeda-pro doctor` returns `connected: false` | EasyEDA Pro GUI is not running, or no editor session is open | Launch EasyEDA Pro Desktop (or run `easyeda-pro open`) |
| PowerShell prompt returns before JSON output appears | `easyeda-pro.exe` is a GUI binary, so PowerShell does not wait for it | Append `\| Out-Host` to the command |
| `doc api` descriptions look garbled in PowerShell | PowerShell 5.1 defaults to Shift-JIS (CP932) when displaying UTF-8 | Run `[Console]::OutputEncoding = [System.Text.Encoding]::UTF8` (MCP uses UTF-8 directly, so it is unaffected) |
| `Warning: Identity file AG-G3 not accessible` | Host alias was mistakenly set in `$SSH_KEY` inside `bridge.config.local.ps1` | Set `$UBUNTU_HOST = "AG-G3"` and `$SSH_KEY = ""` |
| `Permission denied (publickey)` (connecting to port 22) | `$SSH_PORT = 22` overrides the custom port in `~/.ssh/config` (e.g., `2222`) | Set `$UBUNTU_USER = ""` and `$SSH_PORT = ""` in `bridge.config.local.ps1` |
| `错误：非全离线客户端环境无法调用本接口！` *(error: API cannot be called outside a full-offline client environment)* | Called a full-offline-only API (such as `getLibrariesPaths()`) in Half-Offline Mode | Do not call `getLibrariesPaths()` in Half-Offline Mode (use `getByLcscIds()` or `getCurrentProjectInfo()`) |

---

## Related Documentation
- Daily startup, operation, and shutdown: [operation_manual.md](operation_manual.md)
- Agent safety operating rules: [agent_rules.md](agent_rules.md)
- Upstream status summary and PoC results: `status_summary.md` (not included in this repository)
