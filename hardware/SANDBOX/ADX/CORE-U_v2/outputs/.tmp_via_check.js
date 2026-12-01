
    const sleep = (ms) => new Promise(r=>setTimeout(r,ms));
    await eda.dmt_Project.openProject("bc94762350596314cfe00ef9b0a3cef8a140f1ee51b30ecfd6caca9567687365");
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    await eda.dmt_EditorControl.openDocument("11d03759edce0686");
    await sleep(3000);
    const vs = (await eda.pcb_PrimitiveVia.getAll()) || [];
    const raw = String(await eda.sys_FileManager.getDocumentSource());
    const vlines = raw.split(/\r?\n/).filter(l => l.startsWith('{"type":"VIA"')).slice(0, 3);
    return { count: vs.length, v0: vs[0] ? { net: vs[0].getState_Net(), x: vs[0].getState_X(), y: vs[0].getState_Y(), hole: vs[0].getState_HoleDiameter(), dia: vs[0].getState_Diameter() } : null, vlines };
  