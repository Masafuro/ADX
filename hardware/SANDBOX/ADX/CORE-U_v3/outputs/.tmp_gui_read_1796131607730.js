const INPUT = {"projectUuid":"f095edfff0154b74bc472f7efcd987a6a8eba8256b6bc83b481318487fc17b52","pcbUuid":"c7bd38f178d3c92b"};

      const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
      await eda.dmt_Project.openProject(INPUT.projectUuid);
      await sleep(3500);
      if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
      await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
      await sleep(3000);
      const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
      const rawL = (await eda.pcb_PrimitiveLine?.getAll?.()) || [];
      const copperLines = Array.isArray(rawL) ? rawL.filter((l) => [1, 2].includes(l.getState_Layer?.())) : [];
      const vias = (await eda.pcb_PrimitiveVia?.getAll?.()) || [];
      const rawSrc = String((await eda.sys_FileManager.getDocumentSource()) || "");
      const lockedById = {};
      for (const ln of rawSrc.split(/\r?\n/)) {
        if (!ln.startsWith('{"type":"COMPONENT"')) continue;
        const parts = ln.split("||");
        if (parts.length < 2) continue;
        try {
          const hdr = JSON.parse(parts[0]);
          const bodyStr = parts[1].endsWith("|") ? parts[1].slice(0, -1) : parts[1];
          const body = JSON.parse(bodyStr);
          lockedById[hdr.id] = Boolean(body.locked);
        } catch {}
      }
      const liveDrcRaw = await eda.pcb_Drc.check(true, false, true);
      const nonConnDrcErrors = [];
      for (const cat of (liveDrcRaw || [])) {
        if (cat.name === "Connection Error") continue;
        for (const sub of (cat.list || [])) {
          for (const item of (sub.list || [])) {
            nonConnDrcErrors.push({
              cat: cat.name,
              sub: sub.name,
              rule: item.ruleName,
              obj1: (item.obj1?.typeName || "") + " " + (item.obj1?.suffix || ""),
              obj2: item.obj2 ? ((item.obj2.typeName || "") + " " + (item.obj2.suffix || "")) : "",
            });
          }
        }
      }
      const items = [];
      for (const c of comps) {
        const cid = c.getState_PrimitiveId();
        const ref = c.getState_Designator();
        const x_mm = +(c.getState_X() * 0.0254).toFixed(3);
        const y_mm = +(c.getState_Y() * 0.0254).toFixed(3);
        const rot = c.getState_Rotation();
        const layer = c.getState_Layer();
        const apiLock = typeof c.getState_PrimitiveLock === "function" ? Boolean(c.getState_PrimitiveLock()) : null;
        const locked = (cid in lockedById) ? lockedById[cid] : Boolean(apiLock);
        const pins = (await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(cid)) || [];
        const pads = pins.map((pin) => ({
          num: String(pin.getState_PadNumber()),
          net: pin.getState_Net?.() || "",
          x_mm: +(pin.getState_X() * 0.0254).toFixed(3),
          y_mm: +(pin.getState_Y() * 0.0254).toFixed(3),
          layer: pin.getState_Layer?.(),
        }));
        items.push({ ref, x_mm, y_mm, rot, layer, locked, apiLock, pads });
      }
      items.sort((a, b) => a.ref.localeCompare(b.ref, undefined, { numeric: true }));
      return {
        curDoc: null,
        compCount: items.length,
        copperTrackCount: copperLines.length,
        viaCount: Array.isArray(vias) ? vias.length : 0,
        nonConnDrcErrorCount: nonConnDrcErrors.length,
        nonConnDrcErrors,
        items,
      };
      