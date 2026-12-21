# EasyEDA Pro Agent Operating Rules (Safety and Reproducibility)

Common operating rules for an AI agent on Ubuntu controlling EasyEDA Pro on a Windows development PC via MCP.
These rules are based on the constraints in the official guide ([cli-for-ai.md](https://prodocs.easyeda.com/storage/texts/api/guide/cli-for-ai.md)), with additional safeguards for ADX development.

---

## 1. Mandatory Checks Before Starting a Session

1. **Verify connectivity**: Always run `doctor` (`easyeda-pro.call` / `path: "doctor"`) before performing any operations and confirm `connected: true`.
   - If not connected, ask the user to start the EasyEDA Pro GUI and `start_easyeda_bridge.bat` on Windows.
2. **Confirm the target project explicitly**:
   - Always confirm whether to **create a new project or modify an existing one**, and confirm the **target project name and save location**.
   - During PoCs and experiments, do not touch production projects (existing ADX cloud or production PCB data); restrict work to a dedicated local test `.eprj3` project.
3. **Check existing sessions**: Run `session.list` to inspect currently open windows, and do not destroy or close `origin: "user"` sessions where the user is actively working.

---

## 2. Strict Rules When Calling `invoke`

1. **Be explicit about built-in permissions (`extUuid: "eda"`)**:
   - MCP `invoke` defaults to `eda`, but keep `extUuid: "eda"` in mind when running scripts that save files or call system APIs.
2. **Use forward slashes (`/`) for all paths**:
   - Even for Windows paths, use `C:/Users/...` inside JS code to avoid backslash escaping mistakes.
3. **Never calculate pin coordinates by hand**:
   - Immediately after calling `create()` on a component, call `eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(id)` to get actual pin coordinates, and pass those measured values to `SCH_PrimitiveWire.create()`.
4. **Batch large placements**:
   - Limit component placement to **20–25 components per `invoke` call** to avoid timeouts and partial failures.
5. **Wait for state to settle after edits (Settle Wait)**:
   - After placing components, wiring, or saving, wait **5–10 seconds** before running DRC, netlist export, or image export so internal editor updates complete.
6. **Always inspect the actual return value**:
   - MCP `ok: true` only means the JS snippet exited without throwing an exception. Always verify the API return value itself, any error arrays, and files written to disk.

---

## 3. Verification, Deliverables, and Shutdown

1. **Always run schematic DRC**:
   - After creating or modifying a schematic, run `eda.sch_Document.save()` -> wait -> `eda.sch_Drc.check(true, false, true)`, and report the violation count and details.
2. **Evidence for human review**:
   - After significant changes, export PNG screenshots, netlists, BOMs, or similar verification artifacts to support visual review on Windows.
3. **Clean up agent-created sessions**:
   - When finished, close any sessions newly created via `open` using `session.close` (`destroy: true`). Do not close windows opened manually by the user or windows requested to remain open for review.
4. **Maintain non-resident operation**:
   - Never print secret tokens (`~/.config/easyeda-bridge/token` or `bridge.config.local.ps1`) to logs, documentation, or Git commits.
   - When work is complete, notify the user that it is safe to stop the Windows `.bat` launcher with `Ctrl+C`.
