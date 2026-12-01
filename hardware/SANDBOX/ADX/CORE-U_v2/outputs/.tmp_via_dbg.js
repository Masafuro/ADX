
    const sleep = (ms) => new Promise(r=>setTimeout(r,ms));
    await eda.dmt_Project.openProject("bc94762350596314cfe00ef9b0a3cef8a140f1ee51b30ecfd6caca9567687365");
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    await eda.dmt_EditorControl.openDocument("11d03759edce0686");
    await sleep(3000);
    const vs = (await eda.pcb_PrimitiveVia.getAll()) || [];
    const vMethods = vs[0] ? Object.getOwnPropertyNames(Object.getPrototypeOf(vs[0])).filter(k=>k!=="constructor") : [];
    // Check layer list & via state
    const layers = await eda.pcb_Layer?.getAllLayers?.().catch?.(()=>null) ?? null;
    const v0State = vs[0] ? {
      id: vs[0].getState_PrimitiveId(),
      net: vs[0].getState_Net(),
      x: vs[0].getState_X(),
      y: vs[0].getState_Y(),
      hole: vs[0].getState_HoleDiameter(),
      dia: vs[0].getState_Diameter(),
      type: vs[0].getState_ViaType?.(),
    } : null;
    // Also inspect 1 L2 track raw .epcb line!
    const raw = String(await eda.sys_FileManager.getDocumentSource());
    const l2lines = raw.split(/\r?\n/).filter(l => l.startsWith('{"type":"LINE"') && l.includes('"layerId":2')).slice(0, 3);
    const l1lines = raw.split(/\r?\n/).filter(l => l.startsWith('{"type":"LINE"') && l.includes('"netName":"VBUS_VSENSE"')).slice(0, 5);
    return { vMethods, v0State, layers, l2lines, l1lines };
  