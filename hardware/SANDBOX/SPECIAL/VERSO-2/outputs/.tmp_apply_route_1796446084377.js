const INPUT = {"pcbUuid":"216eb9f9d47fb147"};

    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    await eda.pcb_Document.save();
    await sleep(1500);
    await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
    await sleep(1500);

    const drcRaw = await eda.pcb_Drc.check(false, false, true);
    const nonConn = [];
    const unroutedByNet = {};
    for (const cat of (drcRaw || [])) {
      if (cat.name === "Connection Error") {
        for (const sub of (cat.list || [])) {
          const items = sub.list || [];
          for (const it of items) {
            const n = String(it?.obj1?.net || it?.explanation?.param?.net || sub.name || "UNKNOWN");
            unroutedByNet[n] = (unroutedByNet[n] || 0) + 1;
          }
        }
        continue;
      }
      for (const sub of (cat.list || [])) {
        for (const it of (sub.list || [])) {
          nonConn.push({
            cat: cat.name,
            sub: sub.name,
            rule: it.ruleName,
            obj1: (it.obj1?.typeName || "") + " " + (it.obj1?.suffix || ""),
            obj2: it.obj2 ? ((it.obj2.typeName || "") + " " + (it.obj2.suffix || "")) : "",
            net1: it.obj1?.net || "",
            net2: it.obj2?.net || "",
            pos_mm: it.pos ? { x: +(it.pos.x * 0.254).toFixed(2), y: +(it.pos.y * 0.254).toFixed(2) } : null,
            explanation: it.explanation || null,
          });
        }
      }
    }

    const lines = ((await eda.pcb_PrimitiveLine.getAll()) || []).filter((l) => [1, 2, 15, 16].includes(l.getState_Layer?.()));
    const l2Count = lines.filter((l) => l.getState_Layer?.() === 15).length;
    const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
    const readbackClasses = (await eda.pcb_Drc.getAllNetClasses()) || [];
    const readbackDiffs = (await eda.pcb_Drc.getAllDifferentialPairs()) || [];

    const toB64 = async (fileObj) => {
      const buf = await fileObj.arrayBuffer();
      const bytes = new Uint8Array(buf);
      let bin = "";
      for (let i = 0; i < bytes.length; i += 8192) bin += String.fromCharCode(...bytes.subarray(i, i + 8192));
      return btoa(bin);
    };
    let pngBase64 = null;
    try {
      await eda.dmt_EditorControl?.zoomToRegion?.(-200, 2720, 4530, -200);
      await sleep(800);
      const imgFile = await eda.dmt_EditorControl?.getCurrentRenderedAreaImage?.();
      if (imgFile) pngBase64 = await toB64(imgFile);
    } catch {}

    return {
      savedTrackCount: lines.length,
      savedViaCount: vias.length,
      l2SignalTrackCount: l2Count,
      preservedNetClassCount: readbackClasses.length,
      preservedDiffPairCount: readbackDiffs.length,
      nonConnDrcCount: nonConn.length,
      nonConnDrcErrors: nonConn,
      unroutedByNet,
      pngBase64,
    };
    