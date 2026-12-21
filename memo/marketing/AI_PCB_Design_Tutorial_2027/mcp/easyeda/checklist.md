# EasyEDA Agent Environment Setup Checklist

Practical checklist following the milestone plan (`milestone_plan.md`, upstream ADX note not included in this repository).
Verify each milestone item in order and isolate any issues as they arise.

> **Note**: Do not record sensitive values such as connection tokens or private key passphrases in this file or in Git.

---

## Environment Notes (Fill In as You Go)

- **EasyEDA Pro version**: `4.1.105.0339a6cd / International` (Half-Offline Mode enabled)
- **EasyEDA Pro executable path**: `C:\Program Files\easyeda-pro\easyeda-pro.exe`
- **Local project storage directory**: `C:\Users\User\Documents\EasyEDA-Pro\projects` (confirmed from M4 project info)
- **Node.js version (Windows / Ubuntu)**: `Windows: not used (not required) / Ubuntu: v20.20.2`
- **Connection method**: `[x] SSH reverse tunnel (recommended, via AG-G3)` / `[ ] Node.js foreground relay`
- **Local port used**: `3030` (update here if changed)

---

## M0: Install EasyEDA Pro Desktop on Windows

- [x] Downloaded and installed **EasyEDA Pro Desktop (International edition / v4.1.70 or later)** from the [EasyEDA download page](https://easyeda.com/page/download)
- [x] Signed in to EasyEDA Pro with an existing Web account
- [x] Verified Half-Offline / local storage mode settings and the existence of `Documents\EasyEDA-Pro\projects`
- [x] Confirmed `easyeda-pro --help` runs in Command Prompt / PowerShell and prints version information
  - *(If not on `PATH`, add the installation directory to the `PATH` environment variable.)*
- [x] Ran `easyeda-pro --mcp --help` and recorded available options for `--mcp http` (`--port`, `--token`, host option, etc.)
- [x] With the EasyEDA Pro GUI running, ran `easyeda-pro doctor` and confirmed `"ok": true` and `"connected": true`

---
### Developer Log
2026/11/26 08:46

```
PS C:\Users\User> easyeda-pro doctor | Out-Host

{"ok":true,"value":{"endpoint":"EasyEDAPro740b1ecb","connected":true,"bridgeVersion":"4.1.105.0339a6cd","versionMatch":true,"resultChannel":true},"logs":[],"durationMs":107}

```

2026/11/26 08:48
```
PS C:\Users\User> easyeda-pro session list | Out-Host

{"ok":true,"value":[{"sessionId":"29c84e56-61d9-46b7-a429-6a3998366756","renderId":2,"status":"alive","headless":false,"origin":"user","path":null,"title":"JLCEDA Pro - V4.1.105"}],"logs":[],"durationMs":1}
PS C:\Users\User> easyeda-pro open | Out-Host

{"ok":true,"value":{"sessionId":"374efcd5-3462-4103-9f72-3385fcd916c7","renderId":3,"path":"","headless":false},"logs":[],"durationMs":2189}


```

2026/11/26 08:49

```
PS C:\Users\User> $S = "374efcd5-3462-4103-9f72-3385fcd916c7"
PS C:\Users\User> easyeda-pro invoke --session $S --ext-uuid eda --code 'return { isClient: eda.sys_Environment.isClient(), isHalfOfflineMode: eda.sys_Environment.isHalfOfflineMode(), version: eda.sys_Environment.getEditorCurrentVersion(), projectsPaths: await eda.sys_FileSystem.getProjectsPaths() };' | Out-Host

{"ok":true,"value":{"isClient":true,"isHalfOfflineMode":true,"version":"4.1.105","projectsPaths":[]},"logs":[],"durationMs":152}


PS C:\Users\User> [Console]::OutputEncoding = [System.Text.Encoding]::UTF8

PS C:\Users\User> easyeda-pro doc api --class-name DMT_Project | Out-Host

{"ok":true,"value":{"title":"文档树 / 工程管理类","visibility":"public","methods":[{"name":"openProject","comment":"打开工程","visibility":"public"},{"name":"createProject","comment":"创建工程","visibility":"beta"},{"name":"modifyProjectFriendlyName","comment":"修改工程友好名称"},{"name":"modifyProjectDescription","comment":"修改工程描述"},{"name":"modifyProjectCollaborationMode","comment":"修改工程协作模式"},{"name":"moveProject","comment":"移动工程"},{"name":"moveProjectToFolder","comment":"移动工程到文件夹","visibility":"public"},{"name":"copyProject","comment":"复制工程"},{"name":"getAllProjectsUuid","comment":"获取所有工程的 UUID","visibility":"public"},{"name":"getProjectInfo","comment":"获取工程属性","visibility":"public"},{"name":"getCurrentProjectInfo","comment":"获取当前工程的详细属性","visibility":"public"},{"name":"deleteProject","comment":"删除工程"},{"name":"waitForReady","comment":"等待工程就绪","visibility":"beta"},{"name":"getReadyState","comment":"获取工程的就绪状态","visibility":"beta"}],"callPath":"dmt_Project"},"logs":[],"durationMs":452}


PS C:\Users\User> easyeda-pro session close --session $S --destroy | Out-Host

{"ok":true,"value":{"sessionId":"374efcd5-3462-4103-9f72-3385fcd916c7","status":"closed","headless":false},"logs":[],"durationMs":30}
```



---



## M1: Standalone Windows CLI Automation PoC

- [x] Ran `easyeda-pro open` in a Windows terminal and confirmed `ok: true` and a returned `sessionId`
- [x] Using that `sessionId`, verified internal API execution with:
  ```bat
  easyeda-pro invoke --session <SESSION_ID> --ext-uuid eda --code "return eda.sys_Environment.getEditorCurrentVersion()"
  ```
- [x] Confirmed `easyeda-pro doc api` returns the API class listing as JSON
- [x] Confirmed `easyeda-pro session list` shows the running session
- [x] Confirmed `easyeda-pro session close --session <SESSION_ID> --destroy` cleanly closes the CLI-opened window

---

## M2: Non-Resident `.bat` Launcher and Ubuntu <-> Windows Connectivity

### Connection Prerequisites (Primary Option: SSH Reverse Tunnel)
- [x] Confirmed `ssh -V` runs on Windows (built-in Windows OpenSSH client)
- [x] Confirmed Ubuntu accepts SSH connections (`sshd` running, reachable on LAN; `AG-G3` / port 2222 lands directly in the LXD container)
- [x] Confirmed Windows -> Ubuntu login works with **SSH key authentication** (no password prompt or via SSH agent)
- [ ] *(Alternative option only, not needed here)* Installed Node.js (v20+ recommended) on Windows and verified `node -v`

### Non-Resident Launcher Setup and Verification
- [x] Generated a random MCP auth token and stored it in local files excluded from Git (Windows `bridge.config.local.ps1` / Ubuntu `~/.config/easyeda-bridge/token`)
- [x] Created an on-demand `.bat` launcher (`win/start_easyeda_bridge.bat` + `start_easyeda_bridge.ps1`)
  - [x] Checks that the EasyEDA Pro GUI is running (`doctor`)
  - [x] Starts `easyeda-pro --mcp http --port 3030 --token <TOKEN>`
  - [x] Connects `ssh -N -R 127.0.0.1:3030:127.0.0.1:3030 AG-G3` in the foreground
- [x] Confirmed reachability to `127.0.0.1:3030` from Ubuntu while `.bat` is running (upstream log `result/20261126_1502.md`)
- [x] Confirmed unauthenticated requests are rejected with `401` and requests with the valid token return `200` for `initialize` / `tools/list`
- [x] **Non-resident verification (critical)**:
  - [x] Stopped `.bat` with `Ctrl+C` (upstream log `result/20261126_1457.md`)
  - [x] Confirmed only the `--mcp` process tree started by the launcher exited and port `127.0.0.1:3030` was closed
  - [x] Confirmed no unnecessary resident services (e.g., `sshd`) were added on Windows
  - [x] Confirmed Ubuntu could no longer connect to `127.0.0.1:3030` after shutdown

---

## M3: MCP Integration on Ubuntu Agent and Operating Rules

- [x] Added the EasyEDA Pro MCP configuration to `~/.gemini/config/mcp_config.json` on Ubuntu
- [x] Created the zero-dependency Node.js stdio bridge for on-demand non-resident operation ([ubuntu/easyeda_mcp_stdio.mjs](ubuntu/easyeda_mcp_stdio.mjs)) and verified both live and offline-standby modes
- [ ] Visually confirm on the user side that `easyeda-pro` is enabled under **Additional Options (...) > MCP Servers** in the Antigravity UI
- [x] Executed the following read-only operations via the stdio bridge with no errors:
  - [x] `doctor` (connection status: `connected: true`)
  - [x] `session.list` (session list)
  - [x] `doc.api` (API reference lookup for `SCH_PrimitiveComponent`, no garbled text)
- [x] Documented the safety rules from the official `cli-for-ai.md` in [agent_rules.md](agent_rules.md)

---

## M4: "Hello Circuit" Automated Build PoC

- [x] Automatically created a test project isolated from production data (`Agent_Hello_Circuit` / `.eprj3`)
- [x] Completed the following automated build loop solely from the Ubuntu agent:
  - [x] Searched active JLCPCB Basic Parts (`C21190` / `C25804` / `C14663` / `C2286`) in the LCSC library
  - [x] Placed 5 components (`R1`, `R2`, `C1`, `R3`, `LED1`) on the schematic sheet and set their Designators
  - [x] Retrieved absolute pin coordinates and polarity (`LED1` Pin1=`A` top / Pin2=`K` bottom) via `getAllPinsByPrimitiveId()`
  - [x] Created orthogonal wiring with `SCH_PrimitiveWire` using measured pin coordinates (11 segments, split at T-junctions)
  - [x] Placed `VCC` / `GND` net flags
  - [x] Saved, waited 8 seconds for settle, ran `SCH_Drc.check(true, false, true)` / `check(true, false, false)`, and confirmed **strict mode passed with 0 violations**
  - [x] Exported netlist (upstream `result/hello_circuit_netlist.enet`), BOM (upstream `result/hello_circuit_bom.csv`), and schematic PNG (upstream `result/hello_circuit_sch.png`), and completed visual and net verification
- [x] Human visually inspected the generated schematic layout and connections in EasyEDA Pro on Windows
- [x] *(Additional PoC, Option A)* Completed syncing the same test circuit to PCB -> `1000×800 mil` outline -> placement -> 15 mil routing -> GND pour -> PCB DRC 0 violations / 0 unrouted -> PNG / Gerber / CPL export
- [ ] After finishing, close any unused CLI sessions with `session close --destroy` and stop `.bat` cleanly

---

## M5: Applying to the ADX Design Workflow

- [ ] Set up a path for the agent to reference ADX-specific specs (`ADX_PINOUT.md`, upstream ADX spec not in this repository / 8858 form factor)
- [ ] Tested read-only review (net checks, BOM aggregation, ERC/DRC checks) against an existing circuit copy
- [ ] Verified automated draft schematic generation for a small ADX CARD
- [ ] Evaluated whether repeated patterns (20-pin IDC connector placement, protection circuit blocks, etc.) should be templated or packaged as `.eext` extensions

---

## Daily Operation Cheat Sheet (Every Session)

### Startup
- [ ] Start EasyEDA Pro Desktop on Windows
- [ ] Double-click `start_easyeda_bridge.bat` on Windows
- [ ] Run `doctor` from the Ubuntu agent and confirm `connected: true`

### Shutdown
- [ ] Save and close any agent-created sessions (`session close --destroy`)
- [ ] Stop the Windows `.bat` window with `Ctrl+C` (or close it after cleanup completes)
- [ ] Organize test results and outputs in Git as needed (verify no tokens or secrets are included)
