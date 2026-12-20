
    const sleep = (ms) => new Promise(r => setTimeout(r, ms));
    await eda.dmt_Project.openProject("ca4594ac9ef735e1bac1b39ea9eafc31a3a9c2b8d5a11202be8647d77d7b0045");
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    await eda.dmt_EditorControl.openDocument("e59225a77e251a86");
    await sleep(3000);
    const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
    const v0 = vias[0];
    const src = String(await eda.sys_FileManager.getDocumentSource() || "");
    const lines = src.split("\n");
    const viaLines = lines.filter(l => l.startsWith('{"type":"VIA"')).slice(0, 2);
    // Also test modifying v0 with explicit viaType / checking all layer info
    const layers = await eda.pcb_Layer?.getAllLayers?.() || [];
    return {
      viasLen: vias.length,
      v0Type: v0?.getState_ViaType?.(),
      v0Layer: v0?.getState_Layer?.(),
      v0Start: v0?.getState_StartLayer?.(),
      v0End: v0?.getState_EndLayer?.(),
      v0Net: v0?.getState_Net?.(),
      viaLines,
      drcLen: (await eda.pcb_Drc.check(true, false, true) || []).map(c => ({ name: c.name, cnt: (c.list||[]).reduce((a,s)=>a+(s.list||[]).length, 0) })),
      layers: layers.slice(0, 5),
    };
  