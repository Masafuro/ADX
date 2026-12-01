const INPUT = {};

    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    function toB64(blob) {
      if (!blob) return null;
      return new Promise((res, rej) => {
        const fr = new FileReader();
        fr.onload = () => res(String(fr.result).split(",")[1] || "");
        fr.onerror = rej;
        fr.readAsDataURL(blob);
      });
    }

    const sigs = {
      sym_updateDoc: eda.lib_Symbol.updateDocumentSource?.toString?.().slice(0, 400),
      fp_updateDoc: eda.lib_Footprint.updateDocumentSource?.toString?.().slice(0, 400),
      fm_getDevFile: eda.sys_FileManager.getDeviceFileByDeviceUuid?.toString?.().slice(0, 400),
      fm_getSymFile: eda.sys_FileManager.getSymbolFileBySymbolUuid?.toString?.().slice(0, 400),
      fm_getFpFile: eda.sys_FileManager.getFootprintFileByFootprintUuid?.toString?.().slice(0, 400),
      fm_importLib: eda.sys_FileManager.importLibrary?.toString?.().slice(0, 400),
      fm_importLibByProj: eda.sys_FileManager.importLibraryByProjectUuid?.toString?.().slice(0, 400),
      fm_extractLib: eda.sys_FileManager.extractLibInfo?.toString?.().slice(0, 400),
      ll_registerExt: eda.lib_LibrariesList.registerExtendLibrary?.toString?.().slice(0, 400),
    };

    const tag = Date.now().toString().slice(-5);
    const projA = await eda.dmt_Project.createProject(
      "Sandbox_ReducerPad_SpikeA_" + tag,
      "sandbox-reducerpad-spikea-" + tag,
      undefined, undefined,
      "Phase 0 Spike A: Library Authoring",
      undefined, EDMT_ProjectFileFormat.EPRJ3
    );
    await eda.dmt_Project.openProject(projA);
    await sleep(3000);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();

    const libUuidsInProj = {
      system: await eda.lib_LibrariesList.getSystemLibraryUuid().catch(e => "ERR:"+e?.message),
      personal: await eda.lib_LibrariesList.getPersonalLibraryUuid().catch(e => "ERR:"+e?.message),
      project: await eda.lib_LibrariesList.getProjectLibraryUuid().catch(e => "ERR:"+e?.message),
      all: await eda.lib_LibrariesList.getAllLibrariesList().catch(e => "ERR:"+e?.message),
    };

    // Inspect an existing device to see exact association & property schema
    const sampleDevices = await eda.lib_Device.search("C17477", libUuidsInProj.system, undefined, undefined, 2);
    let sampleDevDetail = null;
    if (sampleDevices?.[0]) {
      sampleDevDetail = await eda.lib_Device.get(sampleDevices[0].uuid, sampleDevices[0].libraryUuid);
    }

    // Create Symbol in project library
    const projLib = libUuidsInProj.project || "project";
    const symUuid = await eda.lib_Symbol.create(projLib, "ADX_SYM_REDUCER_2P", "", 2, "ADX Logical Reducer Pad Symbol (Pin1=Wide, Pin2=Thin)");
    const rawSymDefault = await eda.lib_Symbol.getDocumentSource(symUuid, projLib);

    // Build custom trapezoid symbol source (Pin 1 at left x=-20, Pin 2 at right x=+20, trapezoid body x=-10..+10, y=+-8 left -> +-3 right)
    const now = Date.now();
    const customSymSrc = [
      '{"type":"DOCHEAD"}||{"docType":"SYMBOL","client":"adx001","uuid":"' + symUuid + '","updateTime":' + now + ',"version":"' + now + '","editVersion":"4.1.105","user":{}}|',
      '{"type":"CANVAS","ticket":1,"id":"CANVAS","client":"adx001"}||{"originX":0,"originY":0}|',
      '{"type":"PART","ticket":2,"id":"ADX_SYM_REDUCER_2P.1","client":"adx001"}||{"BBOX":[-10,8,10,-8],"title":"ADX_SYM_REDUCER_2P.1"}|',
      '{"type":"ATTR","ticket":3,"id":"e1","client":"adx001"}||{"partId":"ADX_SYM_REDUCER_2P.1","groupId":"","locked":false,"zIndex":1,"parentId":"","key":"Designator","value":"NT?","keyVisible":false,"valueVisible":true,"x":-10,"y":12,"rotation":0,"color":null,"fillColor":null,"fontFamily":null,"fontSize":8,"strikeout":null,"underline":false,"italic":false,"fontWeight":false,"align":"LEFT_BOTTOM","version":"2.0"}|',
      '{"type":"PIN","ticket":4,"id":"e2","client":"adx001"}||{"partId":"ADX_SYM_REDUCER_2P.1","groupId":"","locked":false,"zIndex":2,"display":true,"x":-20,"y":0,"length":10,"rotation":0,"color":null,"pinShape":"NONE"}|',
      '{"type":"ATTR","ticket":5,"id":"e3","client":"adx001"}||{"partId":"ADX_SYM_REDUCER_2P.1","groupId":"","locked":false,"zIndex":3,"parentId":"e2","key":"Pin Name","value":"W","keyVisible":false,"valueVisible":false,"x":-7,"y":2,"rotation":0,"color":null,"fillColor":null,"fontFamily":null,"fontSize":7,"strikeout":null,"underline":false,"italic":false,"fontWeight":false,"align":"LEFT_BOTTOM","version":"2.0"}|',
      '{"type":"ATTR","ticket":6,"id":"e4","client":"adx001"}||{"partId":"ADX_SYM_REDUCER_2P.1","groupId":"","locked":false,"zIndex":4,"parentId":"e2","key":"Pin Number","value":"1","keyVisible":false,"valueVisible":false,"x":-15,"y":1,"rotation":0,"color":null,"fillColor":null,"fontFamily":null,"fontSize":7,"strikeout":null,"underline":false,"italic":false,"fontWeight":false,"align":"RIGHT_BOTTOM","version":"2.0"}|',
      '{"type":"ATTR","ticket":7,"id":"e5","client":"adx001"}||{"partId":"ADX_SYM_REDUCER_2P.1","groupId":"","locked":false,"zIndex":5,"parentId":"e2","key":"Pin Type","value":"PASSIVE","keyVisible":false,"valueVisible":false,"x":-20,"y":0,"rotation":0,"color":null,"fillColor":null,"fontFamily":null,"fontSize":null,"strikeout":null,"underline":false,"italic":false,"fontWeight":false,"align":"LEFT_BOTTOM","version":"2.0"}|',
      '{"type":"PIN","ticket":8,"id":"e6","client":"adx001"}||{"partId":"ADX_SYM_REDUCER_2P.1","groupId":"","locked":false,"zIndex":6,"display":true,"x":20,"y":0,"length":10,"rotation":180,"color":null,"pinShape":"NONE"}|',
      '{"type":"ATTR","ticket":9,"id":"e7","client":"adx001"}||{"partId":"ADX_SYM_REDUCER_2P.1","groupId":"","locked":false,"zIndex":7,"parentId":"e6","key":"Pin Name","value":"T","keyVisible":false,"valueVisible":false,"x":7,"y":2,"rotation":0,"color":null,"fillColor":null,"fontFamily":null,"fontSize":7,"strikeout":null,"underline":false,"italic":false,"fontWeight":false,"align":"RIGHT_BOTTOM","version":"2.0"}|',
      '{"type":"ATTR","ticket":10,"id":"e8","client":"adx001"}||{"partId":"ADX_SYM_REDUCER_2P.1","groupId":"","locked":false,"zIndex":8,"parentId":"e6","key":"Pin Number","value":"2","keyVisible":false,"valueVisible":false,"x":15,"y":1,"rotation":0,"color":null,"fillColor":null,"fontFamily":null,"fontSize":7,"strikeout":null,"underline":false,"italic":false,"fontWeight":false,"align":"LEFT_BOTTOM","version":"2.0"}|',
      '{"type":"ATTR","ticket":11,"id":"e9","client":"adx001"}||{"partId":"ADX_SYM_REDUCER_2P.1","groupId":"","locked":false,"zIndex":9,"parentId":"e6","key":"Pin Type","value":"PASSIVE","keyVisible":false,"valueVisible":false,"x":20,"y":0,"rotation":0,"color":null,"fillColor":null,"fontFamily":null,"fontSize":null,"strikeout":null,"underline":false,"italic":false,"fontWeight":false,"align":"LEFT_BOTTOM","version":"2.0"}|',
      '{"type":"POLY","ticket":12,"id":"e10","client":"adx001"}||{"partId":"ADX_SYM_REDUCER_2P.1","groupId":"","locked":false,"zIndex":10,"path":[-10,8,10,3,10,-3,-10,-8,-10,8],"strokeColor":"#8800AA","strokeStyle":0,"fillColor":"#F3E5F5","strokeWidth":1.5,"fillStyle":1}|',
    ].join("\n");

    let symUpdateRes = null;
    try {
      symUpdateRes = await eda.lib_Symbol.updateDocumentSource(symUuid, projLib, customSymSrc);
    } catch (e) {
      symUpdateRes = "ERR:" + String(e?.message || e);
    }
    const symDocAfter = await eda.lib_Symbol.getDocumentSource(symUuid, projLib);

    // Helper to build custom Footprint source (mil coordinates: 1mm = 39.3701 mil)
    // Pad 1 (Wide 1.50mm): x=-25 mil, width=24 mil (0.61mm), height=59.055 mil (1.50mm)
    // Pad 2 (Thin 0.20mm): x=+25 mil, width=16 mil (0.41mm), height=7.874 mil (0.20mm)
    // SolderMask & PasteMask completely closed (-3937 mil)
    // Document Layer (13) trapezoid outline (NO silkscreen clutter!)
    const makeFpSrc = (fpUuid, fpName, includeBridgeFill) => {
      const lines = [
        '{"type":"DOCHEAD"}||{"docType":"FOOTPRINT","client":"adx001","uuid":"' + fpUuid + '","updateTime":' + now + ',"version":"' + now + '","editVersion":"4.1.105","user":{}}|',
        '{"type":"LAYER","ticket":1,"id":"[\"LAYER\",1]","client":"adx001"}||{"layerType":"TOP","layerName":"Top Layer","use":true,"show":true,"locked":false,"activeColor":"#FF0000","activateTransparency":1,"inactiveColor":"#7F0000","inactiveTransparency":1}|',
        '{"type":"LAYER","ticket":2,"id":"[\"LAYER\",2]","client":"adx001"}||{"layerType":"BOTTOM","layerName":"Bottom Layer","use":true,"show":true,"locked":false,"activeColor":"#0000FF","activateTransparency":1,"inactiveColor":"#00007F","inactiveTransparency":1}|',
        '{"type":"LAYER","ticket":3,"id":"[\"LAYER\",3]","client":"adx001"}||{"layerType":"TOP_SILK","layerName":"Top Silkscreen Layer","use":true,"show":true,"locked":false,"activeColor":"#FFCC00","activateTransparency":1,"inactiveColor":"#7F6600","inactiveTransparency":1}|',
        '{"type":"LAYER","ticket":4,"id":"[\"LAYER\",5]","client":"adx001"}||{"layerType":"TOP_SOLDER_MASK","layerName":"Top Solder Mask Layer","use":true,"show":true,"locked":false,"activeColor":"#800080","activateTransparency":1,"inactiveColor":"#400040","inactiveTransparency":1}|',
        '{"type":"LAYER","ticket":5,"id":"[\"LAYER\",7]","client":"adx001"}||{"layerType":"TOP_PASTE_MASK","layerName":"Top Paste Mask Layer","use":true,"show":true,"locked":false,"activeColor":"#808080","activateTransparency":1,"inactiveColor":"#404040","inactiveTransparency":1}|',
        '{"type":"LAYER","ticket":6,"id":"[\"LAYER\",9]","client":"adx001"}||{"layerType":"TOP_ASSEMBLY","layerName":"Top Assembly Layer","use":true,"show":true,"locked":false,"activeColor":"#33CC99","activateTransparency":1,"inactiveColor":"#19664C","inactiveTransparency":1}|',
        '{"type":"LAYER","ticket":7,"id":"[\"LAYER\",13]","client":"adx001"}||{"layerType":"DOCUMENT","layerName":"Document Layer","use":true,"show":true,"locked":false,"activeColor":"#FFFFFF","activateTransparency":1,"inactiveColor":"#7F7F7F","inactiveTransparency":1}|',
        '{"type":"CANVAS","ticket":8,"id":"CANVAS","client":"adx001"}||{"originX":0,"originY":0,"unit":"mm","gridXSize":10,"gridYSize":10,"snapXSize":0.03937,"snapYSize":0.03937,"gridType":"NONE","multiGridType":"NONE","highlightValue":0.5,"layerBrightness":"NORMAL"}|',
        // Pad 1 (Wide 1.50mm, left)
        '{"type":"PAD","ticket":9,"id":"e1","client":"adx001"}||{"groupId":0,"netName":"","layerId":1,"num":"1","centerX":-25,"centerY":0,"padAngle":0,"hole":null,"defaultPad":{"padType":"RECT","width":24,"height":59.055,"radius":0},"specialPad":[],"padOffsetX":0,"padOffsetY":0,"relativeAngle":0,"plated":true,"padType":"NORMAL","topSolderExpansion":-3937,"bottomSolderExpansion":-3937,"topPasteExpansion":-3937,"bottomPasteExpansion":-3937,"locked":false,"zIndex":1,"connectMode":null,"spokeSpace":null,"spokeWidth":null,"spokeAngle":null,"padLen":0}|',
        // Pad 2 (Thin 0.20mm, right)
        '{"type":"PAD","ticket":10,"id":"e2","client":"adx001"}||{"groupId":0,"netName":"","layerId":1,"num":"2","centerX":25,"centerY":0,"padAngle":0,"hole":null,"defaultPad":{"padType":"RECT","width":16,"height":7.874,"radius":0},"specialPad":[],"padOffsetX":0,"padOffsetY":0,"relativeAngle":0,"plated":true,"padType":"NORMAL","topSolderExpansion":-3937,"bottomSolderExpansion":-3937,"topPasteExpansion":-3937,"bottomPasteExpansion":-3937,"locked":false,"zIndex":2,"connectMode":null,"spokeSpace":null,"spokeWidth":null,"spokeAngle":null,"padLen":0}|',
        // Document / Top Assembly trapezoid indicator (for clear GUI visibility, zero silkscreen!)
        '{"type":"POLY","ticket":11,"id":"e3","client":"adx001"}||{"groupId":0,"netName":"","layerId":9,"width":4,"path":[-37,-29.528,"L",-25,-29.528,25,-3.937,33,-3.937,33,3.937,25,3.937,-25,29.528,-37,29.528,-37,-29.528],"locked":false,"zIndex":3,"polyType":"NORMAL"}|',
      ];
      if (includeBridgeFill) {
        lines.push(
          '{"type":"FILL","ticket":12,"id":"e4","client":"adx001"}||{"groupId":0,"netName":"","layerId":1,"width":0.2,"fillStyle":"SOLID","path":[[-25,-29.528,"L",25,-3.937,25,3.937,-25,29.528,-25,-29.528]],"locked":false,"zIndex":4,"isBridgingCopper":true,"networkList":[],"refs":[]}|'
        );
      }
      lines.push(
        '{"type":"ATTR","ticket":13,"id":"e5","client":"adx001"}||{"groupId":0,"parentId":"","layerId":9,"x":null,"y":null,"key":"Designator","value":"NT?","keyVisible":false,"valueVisible":false,"fontFamily":"default","fontSize":35,"strokeWidth":4,"bold":false,"italic":false,"origin":"LEFT_BOTTOM","angle":0,"reverse":false,"expansion":0,"mirror":false,"locked":false,"zIndex":5}|'
      );
      return lines.join("\n");
    };

    const fpAUuid = await eda.lib_Footprint.create(projLib, "ADX_FP_RED_150_020_NOFILL", "", "Reducer 1.50->0.20mm (pads only)");
    const fpAUpdateRes = await eda.lib_Footprint.updateDocumentSource(fpAUuid, projLib, makeFpSrc(fpAUuid, "ADX_FP_RED_150_020_NOFILL", false)).catch(e => "ERR:" + String(e?.message || e));
    const fpADocAfter = await eda.lib_Footprint.getDocumentSource(fpAUuid, projLib);

    const fpBUuid = await eda.lib_Footprint.create(projLib, "ADX_FP_RED_150_020_EMBED", "", "Reducer 1.50->0.20mm (embedded bridge copper)");
    const fpBUpdateRes = await eda.lib_Footprint.updateDocumentSource(fpBUuid, projLib, makeFpSrc(fpBUuid, "ADX_FP_RED_150_020_EMBED", true)).catch(e => "ERR:" + String(e?.message || e));
    const fpBDocAfter = await eda.lib_Footprint.getDocumentSource(fpBUuid, projLib);

    // Create Devices in project library using the exact association format observed from sampleDevDetail
    const mkDev = async (name, fpUuid) => {
      const assoc = {
        symbolType: 2,
        symbolUuid: symUuid,
        footprintUuid: fpUuid,
        symbolLibraryUuid: projLib,
        footprintLibraryUuid: projLib,
      };
      const prop = {
        designator: "NT?",
        addIntoBom: false,
        addIntoPcb: true,
        otherProperty: {
          "ADX_Type": "ReducerPad",
          "ADX_Wide_mm": "1.50",
          "ADX_Thin_mm": "0.20",
        },
      };
      try {
        const uuid = await eda.lib_Device.create(projLib, name, "", assoc, "ADX Reducer Pad 1.50->0.20mm", prop);
        const got = uuid ? await eda.lib_Device.get(uuid, projLib).catch(e => "GET_ERR:"+e?.message) : null;
        return { ok: true, uuid, got };
      } catch (e) {
        return { ok: false, err: String(e?.message || JSON.stringify(e)) };
      }
    };

    const devA = await mkDev("ADX_RED_150_020_A", fpAUuid);
    const devB = await mkDev("ADX_RED_150_020_B", fpBUuid);

    // Try exporting Device A as a library file (.elibz)
    let devAFileMeta = null;
    let devAFileB64 = null;
    if (devA.ok && devA.uuid) {
      try {
        const f = await eda.sys_FileManager.getDeviceFileByDeviceUuid(devA.uuid, projLib, "ADX_RED_150_020_A");
        devAFileMeta = f ? { name: f.name, size: f.size, type: f.type } : null;
        if (f) devAFileB64 = await toB64(f);
      } catch (e) {
        devAFileMeta = { err: String(e?.message || JSON.stringify(e)) };
      }
    }

    // Also test placing devA and devB on Project A schematic & importing into PCB to inspect FP-A vs FP-B!
    const pagesA = await eda.dmt_Schematic.getAllSchematicPagesInfo();
    await eda.dmt_EditorControl.openDocument(pagesA[0].uuid);
    await sleep(1500);

    let placeA = null, placeB = null;
    if (devA.ok && devA.uuid) {
      try {
        const c = await eda.sch_PrimitiveComponent.create({ libraryUuid: projLib, uuid: devA.uuid }, 300, 400, undefined, 0, false, false, true);
        const pid = c.getState_PrimitiveId();
        const pins = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(pid);
        placeA = {
          pid,
          des: c.getState_Designator?.(),
          bom: c.getState_AddIntoBom?.(),
          pcb: c.getState_AddIntoPcb?.(),
          pins: (pins || []).map(p => ({ num: p.getState_PinNumber?.(), name: p.getState_PinName?.(), x: p.getState_X?.(), y: p.getState_Y?.() })),
        };
      } catch (e) {
        placeA = { err: String(e?.message || JSON.stringify(e)) };
      }
    }
    if (devB.ok && devB.uuid) {
      try {
        const c = await eda.sch_PrimitiveComponent.create({ libraryUuid: projLib, uuid: devB.uuid }, 500, 400, undefined, 0, false, false, true);
        const pid = c.getState_PrimitiveId();
        const pins = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(pid);
        placeB = {
          pid,
          des: c.getState_Designator?.(),
          bom: c.getState_AddIntoBom?.(),
          pcb: c.getState_AddIntoPcb?.(),
          pins: (pins || []).map(p => ({ num: p.getState_PinNumber?.(), name: p.getState_PinName?.(), x: p.getState_X?.(), y: p.getState_Y?.() })),
        };
      } catch (e) {
        placeB = { err: String(e?.message || JSON.stringify(e)) };
      }
    }

    // Wire both devices to distinct nets on SCH so PCB sees NET_W1/NET_T1 and NET_W2/NET_T2
    if (placeA?.pins?.length === 2) {
      const p1 = placeA.pins.find(p => p.num === "1"), p2 = placeA.pins.find(p => p.num === "2");
      await eda.sch_PrimitiveWire.create([[p1.x, p1.y, p1.x - 40, p1.y]], "NET_W1");
      await eda.sch_PrimitiveWire.create([[p2.x, p2.y, p2.x + 40, p2.y]], "NET_T1");
    }
    if (placeB?.pins?.length === 2) {
      const p1 = placeB.pins.find(p => p.num === "1"), p2 = placeB.pins.find(p => p.num === "2");
      await eda.sch_PrimitiveWire.create([[p1.x, p1.y, p1.x - 40, p1.y]], "NET_W2");
      await eda.sch_PrimitiveWire.create([[p2.x, p2.y, p2.x + 40, p2.y]], "NET_T2");
    }
    await eda.sch_Document.save();
    await sleep(1500);

    // Import into PCB and inspect raw .epcb lines for both components!
    const pcbsA = await eda.dmt_Pcb.getAllPcbsInfo();
    await eda.dmt_EditorControl.openDocument(pcbsA[0].uuid);
    await sleep(2000);
    const importOkA = await eda.pcb_Document.importChanges(undefined, true);
    await sleep(2500);
    await eda.pcb_Document.save();
    await sleep(1000);

    const pcbCompsA = (await eda.pcb_PrimitiveComponent.getAll() || []).map(c => ({
      id: c.getState_PrimitiveId(),
      des: c.getState_Designator(),
      x: c.getState_X(), y: c.getState_Y(),
      bom: c.getState_AddIntoBom?.(),
    }));
    const pcbRawA = String(await eda.sys_FileManager.getDocumentSource() || "");
    const pcbFillLinesA = pcbRawA.split(/\r?\n/).filter(l => l.includes('"FILL"') || l.includes('isBridgingCopper'));
    const pcbPadLinesA = pcbRawA.split(/\r?\n/).filter(l => l.startsWith('{"type":"PAD"'));
    const pcbCompLinesA = pcbRawA.split(/\r?\n/).filter(l => l.startsWith('{"type":"COMPONENT"'));

    // Run live PCB DRC right now to see what FP-B (embedded bridge fill with empty networkList) triggers!
    const summarizeDrc = (drc) => {
      const out = [];
      for (const cat of (drc || [])) {
        for (const sub of (cat.list || [])) {
          for (const item of (sub.list || [])) {
            out.push({ cat: cat.name, sub: sub.name, rule: item.ruleName, obj1: item.obj1?.typeName + " " + (item.obj1?.suffix || ""), obj2: item.obj2 ? (item.obj2.typeName + " " + (item.obj2.suffix || "")) : "" });
          }
        }
      }
      return out;
    };
    const pcbDrcA = summarizeDrc(await eda.pcb_Drc.check(true, false, true));

    // Also test cross-project import into a brand-new Project B!
    let projBTest = null;
    if (devAFileB64) {
      const projB = await eda.dmt_Project.createProject(
        "Sandbox_ReducerPad_SpikeB_" + tag,
        "sandbox-reducerpad-spikeb-" + tag,
        undefined, undefined,
        "Phase 0 Spike B: Cross-Project Library Reuse",
        undefined, EDMT_ProjectFileFormat.EPRJ3
      );
      await eda.dmt_Project.openProject(projB);
      await sleep(3000);
      if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
      try {
        // Reconstruct File/Blob from base64
        const binStr = atob(devAFileB64);
        const bytes = new Uint8Array(binStr.length);
        for (let i = 0; i < binStr.length; i++) bytes[i] = binStr.charCodeAt(i);
        const fileObj = new File([bytes], devAFileMeta.name || "ADX_RED_150_020_A.elibz", { type: devAFileMeta.type || "application/octet-stream" });
        const impRes = await eda.sys_FileManager.importLibrary(fileObj, "project").catch(async (e1) => {
          return { err1: String(e1?.message || e1), try2: await eda.sys_FileManager.importLibrary(fileObj).catch(e2 => "ERR2:" + String(e2?.message || e2)) };
        });
        await sleep(1500);
        const foundInB = await eda.lib_Device.search("ADX_RED_150_020", "project", undefined, undefined, 10).catch(e => "ERR:" + e?.message);
        const foundByUuidB = await eda.lib_Device.get(devA.uuid, "project").catch(e => "ERR:" + e?.message);
        // Try placing in Project B schematic!
        const pagesB = await eda.dmt_Schematic.getAllSchematicPagesInfo();
        await eda.dmt_EditorControl.openDocument(pagesB[0].uuid);
        await sleep(1500);
        let placedInB = null;
        const targetUuid = (Array.isArray(foundInB) && foundInB[0]?.uuid) || devA.uuid;
        try {
          const cb = await eda.sch_PrimitiveComponent.create({ libraryUuid: "project", uuid: targetUuid }, 300, 400, undefined, 0, false, false, true);
          placedInB = { ok: true, pid: cb.getState_PrimitiveId(), des: cb.getState_Designator?.(), bom: cb.getState_AddIntoBom?.() };
        } catch (ep) {
          placedInB = { ok: false, err: String(ep?.message || ep) };
        }
        projBTest = { impRes, foundInB, foundByUuidB, placedInB };
      } catch (eb) {
        projBTest = { err: String(eb?.message || eb) };
      }
    }

    return {
      sigs,
      libUuidsInProj,
      sampleDevDetail,
      sym: { symUuid, rawSymDefaultLen: String(rawSymDefault || "").length, symUpdateRes, symDocAfterLen: String(symDocAfter || "").length, symHasPin: String(symDocAfter || "").includes("PIN") },
      fpA: { fpAUuid, fpAUpdateRes, len: String(fpADocAfter || "").length, hasPad: String(fpADocAfter || "").includes("PAD") },
      fpB: { fpBUuid, fpBUpdateRes, len: String(fpBDocAfter || "").length, hasFill: String(fpBDocAfter || "").includes("isBridgingCopper") },
      devA,
      devB,
      devAFileMeta,
      devAFileB64Len: devAFileB64 ? devAFileB64.length : 0,
      placeA,
      placeB,
      importOkA,
      pcbCompsA,
      pcbFillLinesA,
      pcbPadLinesA,
      pcbCompLinesA,
      pcbDrcA,
      projBTest,
    };
    