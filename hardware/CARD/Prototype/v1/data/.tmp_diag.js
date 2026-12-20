
    await eda.dmt_Project.openProject("27d678cddcd0f5e01014152db24dd28b15b9f5fa16bac75cf90f09c4943bfe96");
    await new Promise(r=>setTimeout(r,3000));
    await eda.dmt_EditorControl.openDocument("0d8fdff7b5a9662a");
    await new Promise(r=>setTimeout(r,2000));
    const pads = await eda.pcb_PrimitivePad.getAll();
    const lines = await eda.pcb_PrimitiveLine.getAll();
    const pick = (n) => {
      const p = pads.find(x => String(x.getState_PadNumber?.()) === n);
      if (!p) return null;
      return {
        num: p.getState_PadNumber?.(),
        id: p.getState_PrimitiveId?.(),
        net: p.getState_Net?.(),
        layer: p.getState_Layer?.(),
        x: +(p.getState_X?.()*0.0254).toFixed(3),
        y: +(p.getState_Y?.()*0.0254).toFixed(3),
        plated: p.getState_Metallization?.() ?? p.getState_Plated?.(),
        pad: p.getState_Pad?.(),
        hole: p.getState_Hole?.(),
      };
    };
    const tb01 = pick("TB01"), bb01 = pick("BB01"), u2 = pick("U_2_2");
    const cn = (await eda.pcb_PrimitiveComponent.getAll()).find(c => c.getState_Designator()==="CN1001");
    const cnp = (await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(cn.getState_PrimitiveId())).find(p => String(p.getState_PadNumber())==="1");
    const cn1 = {
      num: cnp.getState_PadNumber?.(), net: cnp.getState_Net?.(), layer: cnp.getState_Layer?.(),
      x: +(cnp.getState_X?.()*0.0254).toFixed(3), y: +(cnp.getState_Y?.()*0.0254).toFixed(3),
      pad: cnp.getState_Pad?.(), hole: cnp.getState_Hole?.(),
    };
    const gndLines = lines.filter(l => l.getState_Net?.() === "GND").slice(0, 4).map(l => ({
      layer: l.getState_Layer?.(),
      x1: +(l.getState_StartX?.()*0.0254).toFixed(3), y1: +(l.getState_StartY?.()*0.0254).toFixed(3),
      x2: +(l.getState_EndX?.()*0.0254).toFixed(3), y2: +(l.getState_EndY?.()*0.0254).toFixed(3),
    }));
    return { totalPads: pads.length, totalLines: lines.length, tb01, bb01, u2, cn1, gndLines };
  