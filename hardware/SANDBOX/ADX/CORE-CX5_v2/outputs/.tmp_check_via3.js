
    const sleep = (ms) => new Promise(r => setTimeout(r, ms));
    await eda.dmt_Project.openProject("ca4594ac9ef735e1bac1b39ea9eafc31a3a9c2b8d5a11202be8647d77d7b0045");
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    await eda.dmt_EditorControl.openDocument("e59225a77e251a86");
    await sleep(3000);
    const drc = await eda.pcb_Drc.check(true, false, true);
    const summary = (drc || []).map(c => ({
      name: c.name,
      subs: (c.list || []).map(s => ({ net: s.name, cnt: (s.list || []).length }))
    }));
    const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
    const v0 = vias[0];
    const src = String(await eda.sys_FileManager.getDocumentSource() || "");
    const viaLines = src.split(/\r?\n/).filter(l => l.startsWith('["VIA"') || l.includes('"VIA"')).slice(0, 2);
    return {
      viasLen: vias.length,
      v0Type: v0?.getState_ViaType?.(),
      v0Hole: v0?.getState_HoleDiameter?.(),
      v0Dia: v0?.getState_Diameter?.(),
      viaLines,
      summary,
      nonGndConn: (summary.find(x => x.name === "Connection Error")?.subs || []).filter(s => s.net !== "GND"),
    };
  