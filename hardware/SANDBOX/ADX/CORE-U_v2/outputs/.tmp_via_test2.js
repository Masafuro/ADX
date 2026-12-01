
    const sleep = (ms) => new Promise(r=>setTimeout(r,ms));
    await eda.dmt_Project.openProject("bc94762350596314cfe00ef9b0a3cef8a140f1ee51b30ecfd6caca9567687365");
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    await eda.dmt_EditorControl.openDocument("11d03759edce0686");
    await sleep(3000);
    const vs = (await eda.pcb_PrimitiveVia.getAll()) || [];
    const info = [];
    for (const v of vs) {
      let adj = [];
      try { adj = (await v.getAdjacentPrimitives()) || []; } catch {}
      info.push({ net: v.getState_Net(), x: +(v.getState_X()*0.0254).toFixed(3), y: +(v.getState_Y()*0.0254).toFixed(3), hole: v.getState_HoleDiameter(), dia: v.getState_Diameter(), type: v.getState_ViaType(), rule: v.getState_DesignRuleBlindViaName(), adjCount: adj.length });
    }
    // Check if pcb_PrimitiveVia.create(net, x, y, hole, dia, viaType) accepts 1 or 2 or ruleName
    const testTypes = [];
    for (const vt of [0, 1, 2, "THROUGH", "NORMAL"]) {
      try {
        const tv = await eda.pcb_PrimitiveVia.create("VBUS_VSENSE", 500, 500, 11.811, 21.654, vt);
        if (tv) {
          const raw = String(await eda.sys_FileManager.getDocumentSource());
          const ln = raw.split(/\r?\n/).find(l => l.includes(tv.getState_PrimitiveId())) || "";
          testTypes.push({ vt, ok: true, getType: tv.getState_ViaType(), ln });
          await eda.pcb_PrimitiveVia.delete([tv.getState_PrimitiveId()]);
        } else {
          testTypes.push({ vt, ok: false });
        }
      } catch (e) { testTypes.push({ vt, err: String(e?.message||e) }); }
    }
    return { info, testTypes };
  