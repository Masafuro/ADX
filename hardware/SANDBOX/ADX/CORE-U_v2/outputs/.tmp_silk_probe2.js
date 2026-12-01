
      const sleep = ms => new Promise(r => setTimeout(r, ms));
      if (true) {
        await eda.dmt_Project.openProject("bc94762350596314cfe00ef9b0a3cef8a140f1ee51b30ecfd6caca9567687365");
        await sleep(3500);
        await eda.dmt_EditorControl.openDocument("11d03759edce0686");
        await sleep(3000);
      }
      const raw = String(await eda.sys_FileManager.getDocumentSource() || "");
      const lines = raw.split(/\r?\n/);
      const sampleAttr = lines.filter(l => l.includes("Designator") || l.includes("R505") || l.includes("C202")).slice(0, 6);
      const strs = (await eda.pcb_PrimitiveString.getAll()) || [];
      return { strCount: strs.length, sampleStrs: strs.slice(0, 5).map(s => ({ id: s.getState_PrimitiveId(), text: s.getState_Text?.(), rot: s.getState_Rotation?.(), layer: s.getState_Layer?.() })), sampleAttr };
    