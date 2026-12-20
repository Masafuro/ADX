
    const sleep = (ms) => new Promise(r => setTimeout(r, ms));
    await eda.dmt_Project.openProject("ca4594ac9ef735e1bac1b39ea9eafc31a3a9c2b8d5a11202be8647d77d7b0045");
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    await eda.dmt_EditorControl.openDocument("e59225a77e251a86");
    await sleep(3000);
    const vias = await eda.pcb_PrimitiveVia.getAll();
    const out = [];
    for (const v of (vias || []).slice(0, 3)) {
      out.push({
        id: v.getState_PrimitiveId?.(),
        net: v.getState_Net?.(),
        x_mm: +(v.getState_X() * 0.0254).toFixed(3),
        y_mm: +(v.getState_Y() * 0.0254).toFixed(3),
        hole_mm: +(v.getState_HoleDiameter() * 0.0254).toFixed(3),
        dia_mm: +(v.getState_Diameter() * 0.0254).toFixed(3),
        type: v.getState_ViaType?.(),
        json: JSON.stringify(v).slice(0, 200),
      });
    }
    const src = String(await eda.sys_FileManager.getDocumentSource() || "");
    const lines = src.split("\n");
    return {
      viasLen: (vias || []).length,
      out,
      viaRaw: lines.filter(l => l.startsWith('{"type":"VIA"')).slice(0, 3),
      lineRaw: lines.filter(l => l.startsWith('{"type":"LINE"') && l.includes('"3V3"')).slice(0, 3),
    };
  