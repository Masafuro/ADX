# EasyEDA Pro Agent Operation Manual (Daily Workflow)

Daily startup, circuit design execution, and safe shutdown procedures after completing initial setup ([setup_manual.md](setup_manual.md)).

---

## 1. Starting a Session (~30 seconds)

1. **Windows: Start EasyEDA Pro Desktop**
   - Verify that Half-Offline Mode is enabled.
2. **Windows: Start the non-resident bridge**
   - Double-click `%USERPROFILE%\easyeda-bridge\start_easyeda_bridge.bat` (or run `.\start_easyeda_bridge.bat` in PowerShell).
   - Confirm these messages appear in order:
     - `[1/5]` Config loaded (`target=AG-G3`, `port=3030`)
     - `[2/5]` EasyEDA Pro GUI connected (`bridgeVersion=...`)
     - `[3/5]` MCP server is listening on `127.0.0.1:3030`
     - `[4/5]` Windows local MCP self-test passed on path `/mcp`
     - `[5/5]` `Authenticated to ... using "publickey".`
   - Leave this window open (minimized is fine) while working.
3. **Ubuntu: Verify connectivity (optional, recommended)**
   - From a terminal:
     ```bash
     /home/ubuntu/AgentWorkspace/Dev/github/ADX/mcp/easyeda/ubuntu/check_bridge.sh 3030
     ```
     (Ready when all 4 items in `SUMMARY` show `PASS`.)
   - From Antigravity chat:
     > "Check EasyEDA Pro `doctor` and `session.list` and report the connection status."

---

## 2. Operating EasyEDA Pro from the Agent

### 2.1 Basic Prompt Template

To prevent accidental edits or damage to production projects, include these four items in your prompt (see [agent_rules.md](agent_rules.md) for details):

1. **Target project** (new vs. existing, and project name)
2. **Circuit and specs** (e.g., component rules such as preferring JLCPCB Basic Parts)
3. **Verification criteria** (0 SCH DRC / PCB DRC violations, netlist check, 0 unrouted ratsnests)
4. **Deliverables for review** (PNG screenshots, BOM, Gerber, etc.)

#### Example Prompt (Build a New Test Circuit)
> Follow `mcp/easyeda/agent_rules.md`, connect to EasyEDA Pro, and create a new local test project named `Test_LED_Card` (`.eprj3`).
> Build the schematic using JLCPCB Basic Parts, wire using measured pin coordinates, wait after saving to confirm 0 SCH DRC violations, and export the schematic PNG and BOM to `mcp/easyeda/result/`.

#### Example Prompt (Schematic -> PCB)
> Sync the current test project schematic to PCB (`importChanges`), place components within a `25.4 × 20.32 mm` outline, route traces, and add a GND copper pour. Once PCB DRC shows 0 violations and 0 unrouted nets, export a PCB preview PNG and Gerber ZIP.

---

### 2.2 Running Commands and Scripts Manually from the Terminal (`mcp_call.mjs`)

For reproducible workflows and debugging, use [mcp_call.mjs](ubuntu/mcp_call.mjs) on Ubuntu:

```bash
HELPER="/home/ubuntu/AgentWorkspace/Dev/github/ADX/mcp/easyeda/ubuntu/mcp_call.mjs"

# 1. Check connection and sessions
node "$HELPER" doctor '{}'
node "$HELPER" session.list '{}'

# 2. Open a new editor session (note the returned sessionId)
node "$HELPER" open '{}'

# 3. Look up API reference (UTF-8 JSON, no garbled text)
node "$HELPER" doc.api '{"className":"SCH_PrimitiveComponent","methodName":"create"}'

# 4. Run a JS script (--ext-uuid eda is added automatically)
node "$HELPER" invoke --session "<SESSION_ID>" --file /path/to/script.js --timeout 60000

# 5. Close the CLI-opened session
node "$HELPER" session.close '{"session":"<SESSION_ID>","destroy":true}'
```

#### Reference PoC Scripts
Verified scripts are located in [poc_hello_circuit/](poc_hello_circuit/):
1. `step1_create_and_place.js`: Project creation, LCSC component placement, pin coordinate measurement
2. `step2_wire_drc_export.js`: Orthogonal wiring, net flags, SCH DRC, PNG / BOM / netlist export
3. `step3_pcb_import_place.js`: PCB sync, board outline creation, component placement, pad coordinate measurement
4. `step4_pcb_route_drc_export.js`: Top-layer routing, GND pour, PCB DRC, PNG / Gerber / CPL export

---

## 3. Ending a Session (Non-Resident Cleanup)

When finished, clean up in the following order:

1. **Close CLI sessions opened by the agent**
   - After visual inspection, ask the agent to save and close the CLI-opened EasyEDA session, or run:
     ```bash
     node /home/ubuntu/AgentWorkspace/Dev/github/ADX/mcp/easyeda/ubuntu/mcp_call.mjs \
       session.close '{"session":"<SESSION_ID>","destroy":true}'
     ```
   - *(The EasyEDA Pro GUI instance launched manually by the user remains open.)*
2. **Stop the Windows `.bat` bridge with `Ctrl+C`**
   - **Important**: Press **`Ctrl+C`**, do **not** click the window's **`×` button**, so the `finally` cleanup block runs reliably.
   - Confirm the console displays the following before closing:
     ```text
     [CLEANUP] Stopping MCP server started by this launcher...
               Stopping PID tree rooted at PID=...
               [OK]   Port 127.0.0.1:3030 is closed (non-resident verified).
     ```
3. **Verify port closure (optional)**
   - Run `check_bridge.sh 3030` on Ubuntu and confirm `[1/4] Tunnel port : FAIL` (fully stopped).

---

## 4. Maintenance and Quick Troubleshooting

### Updating the Windows Launcher Scripts
When `start_easyeda_bridge.bat` / `.ps1` are updated in the repository, copy only the launcher scripts so `bridge.config.local.ps1` is preserved:

```powershell
scp AG-G3:/home/ubuntu/AgentWorkspace/Dev/github/ADX/mcp/easyeda/win/start_easyeda_bridge.bat `
    AG-G3:/home/ubuntu/AgentWorkspace/Dev/github/ADX/mcp/easyeda/win/start_easyeda_bridge.ps1 `
    "$env:USERPROFILE\easyeda-bridge\"
```

### Rotating the Token
1. Replace `$MCP_TOKEN` in Windows `bridge.config.local.ps1` with a new random string.
2. Overwrite Ubuntu `~/.config/easyeda-bridge/token` with the exact same string (keep `chmod 600`).
3. No Antigravity restart is required (`easyeda_mcp_stdio.mjs` reads the token file on demand).

### Common Operational Errors

| Message / Symptom | Cause | Fix |
| :--- | :--- | :--- |
| `Cannot reach EasyEDA Pro bridge at http://127.0.0.1:3030/mcp (ECONNREFUSED)` | Windows `start_easyeda_bridge.bat` is not running | Start `start_easyeda_bridge.bat` on Windows and retry (no Antigravity restart required) |
| `EasyEDA MCP HTTP 401: Unauthorized` | Windows and Ubuntu tokens do not match | Check contents and trailing newlines of `bridge.config.local.ps1` and `~/.config/easyeda-bridge/token` |
| `Port 127.0.0.1:3030 is already in use` (on Windows startup) | An older MCP process remained (e.g., closed with the `×` button) | End only the stale `--mcp` process in Task Manager (leave GUI running), or reboot |
| False positives or stale results from DRC immediately after edits | Asynchronous internal editor updates have not settled | Wait 5–10 seconds after `save()` before calling `check()` again |

---

## Related Documentation
- Initial setup guide: [setup_manual.md](setup_manual.md)
- Safety and reproducibility rules: [agent_rules.md](agent_rules.md)
- Upstream status summary and PoC results: `status_summary.md` (not included in this repository)
