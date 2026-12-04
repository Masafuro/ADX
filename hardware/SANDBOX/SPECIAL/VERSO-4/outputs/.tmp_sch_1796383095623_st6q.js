const INPUT = {"pageUuid":"c85ff8968af6bd2e","pageName":"S24_RLY_CH2_GEN","placedByRef":{"K2401":{"ref":"K2401","lcsc_id":"C2153173","reducer_device":null,"add_into_bom":true,"pid":"84fa0097bd34a908","x":540,"y":480,"actualRot":0,"pins":{"1":{"primitiveId":"84fa0097bd34a908-e31","number":"1","name":"1","x":530,"y":450},"2":{"primitiveId":"84fa0097bd34a908-e27","number":"2","name":"2","x":540,"y":450},"3":{"primitiveId":"84fa0097bd34a908-e23","number":"3","name":"3","x":550,"y":450},"4":{"primitiveId":"84fa0097bd34a908-e19","number":"4","name":"4","x":560,"y":450},"5":{"primitiveId":"84fa0097bd34a908-e15","number":"5","name":"5","x":560,"y":510},"6":{"primitiveId":"84fa0097bd34a908-e11","number":"6","name":"6","x":550,"y":510},"7":{"primitiveId":"84fa0097bd34a908-e7","number":"7","name":"7","x":540,"y":510},"8":{"primitiveId":"84fa0097bd34a908-e3","number":"8","name":"8","x":530,"y":510}}},"J2401":{"ref":"J2401","lcsc_id":"C81276","reducer_device":null,"add_into_bom":true,"pid":"8296769f2e4b6c29","x":240,"y":480,"actualRot":180,"pins":{"1":{"primitiveId":"8296769f2e4b6c29-e4","number":"1","name":"1","x":255,"y":480}}}},"netFlags":[],"netPorts":[{"id":"P_RLY3_P","dir":"IN","net":"RLY3_COIL_P","x":240,"y":415,"rot":0},{"id":"P_RLY3_N","dir":"IN","net":"RLY3_COIL_N","x":240,"y":545,"rot":0},{"id":"P_CH2_RAW","dir":"OUT","net":"CH2_INPUT_RAW","x":800,"y":605,"rot":0},{"id":"P_AWG_OUT","dir":"IN","net":"AWG_OUT_NODE","x":800,"y":480,"rot":180}],"wiresSpec":[{"net":"RLY3_COIL_P","path":["PORT:P_RLY3_P",[530,415]]},{"net":"RLY3_COIL_P","path":[[530,415],"K2401.1"]},{"net":"RLY3_COIL_N","path":["PORT:P_RLY3_N",[530,545]]},{"net":"RLY3_COIL_N","path":["K2401.8",[530,545]]},{"net":"CH2_GEN_BANANA","path":["J2401.1",[480,480]]},{"net":"CH2_GEN_BANANA","path":[[480,385],[480,480]]},{"net":"CH2_GEN_BANANA","path":[[480,385],[550,385]]},{"net":"CH2_GEN_BANANA","path":[[550,385],"K2401.3"]},{"net":"CH2_GEN_BANANA","path":[[480,480],[480,580]]},{"net":"CH2_GEN_BANANA","path":[[480,580],[550,580]]},{"net":"CH2_GEN_BANANA","path":["K2401.6",[550,580]]},{"net":"CH2_INPUT_RAW","path":["K2401.7",[540,605]]},{"net":"CH2_INPUT_RAW","path":[[540,605],[700,605]]},{"net":"CH2_INPUT_RAW","path":[[700,605],"PORT:P_CH2_RAW"]},{"net":"CH2_INPUT_RAW","path":[[540,355],"K2401.2"]},{"net":"CH2_INPUT_RAW","path":[[540,355],[700,355]]},{"net":"CH2_INPUT_RAW","path":[[700,355],[700,605]]},{"net":"AWG_OUT_NODE","path":["K2401.5",[560,540]]},{"net":"AWG_OUT_NODE","path":[[560,540],[640,540]]},{"net":"AWG_OUT_NODE","path":[[640,480],[640,540]]},{"net":"AWG_OUT_NODE","path":[[640,480],"PORT:P_AWG_OUT"]},{"net":"AWG_OUT_NODE","path":[[560,420],"K2401.4"]},{"net":"AWG_OUT_NODE","path":[[560,420],[640,420]]},{"net":"AWG_OUT_NODE","path":[[640,420],[640,480]]}],"notes":[{"x":110,"y":768,"text":"S24_RLY_CH2_GEN [#26 Tier B] — VERSO-4 (ANDON G2 / 3M Parent)","size":14,"color":"#113388","bold":true},{"x":110,"y":745,"text":"C2153173 DPDT (2 poles parallel) | J2401 [CH2/GEN] -> NC(RESET)=CH2 High-Z Input (FAIL-SAFE!) | NO(SET)=AWG_OUT_NODE","size":9,"color":"#2255AA","bold":true},{"x":150,"y":280,"text":"FAIL-SAFE: Power-off / boot RESET state connects J3 [CH2/GEN] strictly to CH2 High-Z Input (NC), isolating AWG amp from +-60V.","size":9,"color":"#AA1111","bold":true}],"netsWithFlagOrPort":["RLY3_COIL_P","RLY3_COIL_N","CH2_INPUT_RAW","AWG_OUT_NODE"],"intentionalNc":[]};

      const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
      const snap = (v) => Math.round(v * 100) / 100;
      const { pageUuid, placedByRef, netFlags, netPorts, wiresSpec, notes, netsWithFlagOrPort, intentionalNc } = INPUT;

      await eda.dmt_EditorControl.openDocument(pageUuid);
      await sleep(1000);

      const flagPts = {};
      for (const f of netFlags) {
        const obj = await eda.sch_PrimitiveComponent.createNetFlag(f.type, f.net, f.x, f.y, f.rot || 0, false);
        const pid = obj.getState_PrimitiveId();
        const pins = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(pid)) || [];
        const pt = pins[0]
          ? { x: snap(pins[0].x ?? pins[0].getState_X?.()), y: snap(pins[0].y ?? pins[0].getState_Y?.()) }
          : { x: f.x, y: f.y };
        flagPts[f.id] = pt;
      }

      const portPts = {};
      for (const p of netPorts) {
        const obj = await eda.sch_PrimitiveComponent.createNetPort(p.dir, p.net, p.x, p.y, p.rot || 0, false);
        const pid = obj.getState_PrimitiveId();
        const pins = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(pid)) || [];
        const pt = pins[0]
          ? { x: snap(pins[0].x ?? pins[0].getState_X?.()), y: snap(pins[0].y ?? pins[0].getState_Y?.()) }
          : { x: p.x, y: p.y };
        portPts[p.id] = pt;
      }

      function resolvePt(ep) {
        if (Array.isArray(ep)) return { x: snap(ep[0]), y: snap(ep[1]) };
        if (ep.startsWith("FLAG:")) {
          const pt = flagPts[ep.slice(5)];
          if (!pt) throw new Error("Missing flag endpoint: " + ep);
          return pt;
        }
        if (ep.startsWith("PORT:")) {
          const pt = portPts[ep.slice(5)];
          if (!pt) throw new Error("Missing port endpoint: " + ep);
          return pt;
        }
        const dot = ep.indexOf(".");
        const ref = ep.slice(0, dot);
        const pnum = ep.slice(dot + 1);
        const pt = placedByRef[ref]?.pins?.[pnum];
        if (!pt) throw new Error("Missing pin endpoint: " + ep);
        return { x: pt.x, y: pt.y };
      }

      const namedIntraNetsAssigned = new Set();
      const flagOrPortSet = new Set(netsWithFlagOrPort);
      let wireCount = 0;
      const wireErrs = [];

      for (const w of wiresSpec) {
        const flat = [];
        for (const ep of w.path) {
          const pt = resolvePt(ep);
          if (flat.length >= 2 && flat[flat.length - 2] === pt.x && flat[flat.length - 1] === pt.y) continue;
          flat.push(pt.x, pt.y);
        }
        if (flat.length < 4) continue;
        try {
          let assignNet = undefined;
          if (w.net && !flagOrPortSet.has(w.net) && !namedIntraNetsAssigned.has(w.net)) {
            assignNet = w.net;
            namedIntraNetsAssigned.add(w.net);
          }
          if (assignNet !== undefined) {
            await eda.sch_PrimitiveWire.create([flat], assignNet);
          } else {
            await eda.sch_PrimitiveWire.create([flat]);
          }
          wireCount++;
        } catch (e) {
          wireErrs.push({ net: w.net, path: w.path, err: String(e?.message || e) });
        }
      }

      let noteCount = 0;
      for (const n of (notes || [])) {
        await eda.sch_PrimitiveText.create(
          n.x, n.y, n.text, 0, n.color || "#2255AA", null, n.size || 8, Boolean(n.bold), false
        );
        noteCount++;
      }

      // PBP Standard Styling Pass (Pattern-2 Native Attributes + Uniform fontSize=8 + Reducer Pad clean labels)
      const UNIFORM_FS = 8;
      const LINE_STEP = 10;
      const allCompsNow = (await eda.sch_PrimitiveComponent.getAll()) || [];
      const sheetIds = new Set();
      const compTypeByPid = {};
      const compInfoByPid = {};
      for (const c of allCompsNow) {
        const pid = c.getState_PrimitiveId();
        const typ = String(c.getState_ComponentType?.() || "").toLowerCase();
        if (typ === "sheet") {
          sheetIds.add(pid);
          continue;
        }
        compTypeByPid[pid] = typ;
        compInfoByPid[pid] = {
          ref: c.getState_Designator?.() || "",
          x: snap(c.getState_X?.() ?? 0),
          y: snap(c.getState_Y?.() ?? 0),
          rot: c.getState_Rotation?.() ?? 0,
        };
      }
      const allWiresNow = (await eda.sch_PrimitiveWire.getAll()) || [];
      const wireIdSet = new Set(allWiresNow.map((w) => w.getState_PrimitiveId()));
      const allAttrsNow = (await eda.sch_PrimitiveAttribute.getAll?.()) || [];
      const attrsByParent = {};
      for (const a of allAttrsNow) {
        const ppid = a.getState_ParentPrimitiveId?.();
        if (!ppid || sheetIds.has(ppid)) continue;
        if (!attrsByParent[ppid]) attrsByParent[ppid] = [];
        attrsByParent[ppid].push(a);
      }

      function findAttr(list, keysLower) {
        for (const kl of keysLower) {
          const hit = list.find((a) => String(a.getState_Key?.() || "").toLowerCase() === kl);
          if (hit && String(hit.getState_Value?.() || "").trim() !== "") return hit;
        }
        return null;
      }

      let styledAttrCount = 0;
      const leftAlign = 2;
      for (const [ppid, list] of Object.entries(attrsByParent)) {
        const typ = compTypeByPid[ppid];
        if (typ === "part") {
          const info = compInfoByPid[ppid];
          const placed = placedByRef[info.ref];
          const isReducer = Boolean(placed?.reducer_device);
          const pinCount = placed ? Object.keys(placed.pins || {}).length : 2;
          const isParent = !isReducer && pinCount >= 3;

          const aDes = findAttr(list, ["designator"]);
          const aName = findAttr(list, ["name"]);
          const aVal = findAttr(list, ["value"]);
          const aTol = isParent ? null : findAttr(list, ["tolerance"]);
          const aVolt = findAttr(list, [
            "voltage rating", "voltage-supply(max)", "voltage - supply", "single supply",
            "drain to source voltage", "reverse stand-off voltage (vrwm)", "zener voltage(nom)", "voltage - dc reverse(vr)",
          ]);
          const aTemp = findAttr(list, [
            "operating temperature", "operating junction temperature range", "temperature coefficient",
          ]);
          const aLcsc = findAttr(list, ["supplier part"]);
          const aClass = findAttr(list, ["jlcpcb part class"]);

          if (isReducer) {
            // Hide noisy attributes, show only Designator + Name cleanly above (rot=0) or right (rot=90)
            for (const a of list) {
              await eda.sch_PrimitiveAttribute.modify(a.getState_PrimitiveId(), {
                keyVisible: false,
                valueVisible: false,
              });
            }
            const isVert = (info.rot % 180) !== 0;
            const baseX = isVert ? (info.x + 12) : (info.x - 14);
            const baseY = isVert ? (info.y + 8) : (info.y + 22);
            const stack = [aDes, aName || aVal].filter(Boolean);
            for (let idx = 0; idx < stack.length; idx++) {
              await eda.sch_PrimitiveAttribute.modify(stack[idx].getState_PrimitiveId(), {
                x: snap(baseX),
                y: snap(baseY - idx * LINE_STEP),
                rotation: 0,
                fontSize: UNIFORM_FS,
                alignMode: leftAlign,
                keyVisible: false,
                valueVisible: true,
              });
              styledAttrCount++;
            }
          } else if (isParent) {
            if (aDes) {
              await eda.sch_PrimitiveAttribute.modify(aDes.getState_PrimitiveId(), {
                fontSize: UNIFORM_FS,
                keyVisible: false,
                valueVisible: true,
              });
              styledAttrCount++;
            }
            const baseX = aName?.getState_X?.() ?? (info.x - 70);
            const baseY = aName?.getState_Y?.() ?? (info.y - 40);
            const stack = [aName, aVolt, aTemp, aLcsc, aClass].filter(Boolean);
            for (let idx = 0; idx < stack.length; idx++) {
              await eda.sch_PrimitiveAttribute.modify(stack[idx].getState_PrimitiveId(), {
                x: snap(baseX),
                y: snap(baseY - idx * LINE_STEP),
                rotation: 0,
                fontSize: UNIFORM_FS,
                alignMode: leftAlign,
                keyVisible: false,
                valueVisible: true,
              });
              styledAttrCount++;
            }
          } else {
            const baseX = info.x + 13;
            const baseY = info.y + 27;
            const isResistor = /^R/i.test(info.ref);
            const stack = [aDes, aName, isResistor ? aTol : null, aVolt, aTemp, aLcsc, aClass].filter(Boolean);
            for (let idx = 0; idx < stack.length; idx++) {
              await eda.sch_PrimitiveAttribute.modify(stack[idx].getState_PrimitiveId(), {
                x: snap(baseX),
                y: snap(baseY - idx * LINE_STEP),
                rotation: 0,
                fontSize: UNIFORM_FS,
                alignMode: leftAlign,
                keyVisible: false,
                valueVisible: true,
              });
              styledAttrCount++;
            }
          }
        } else if (typ === "netflag" || typ === "netport") {
          for (const a of list) {
            if (a.getState_ValueVisible?.()) {
              await eda.sch_PrimitiveAttribute.modify(a.getState_PrimitiveId(), { fontSize: UNIFORM_FS });
              styledAttrCount++;
            }
          }
        } else if (wireIdSet.has(ppid)) {
          for (const a of list) {
            if (a.getState_ValueVisible?.() && String(a.getState_Value?.() || "").trim() !== "") {
              await eda.sch_PrimitiveAttribute.modify(a.getState_PrimitiveId(), { fontSize: UNIFORM_FS });
              styledAttrCount++;
            }
          }
        }
      }

      // Apply native EasyEDA N.C. X flags with real measured (x, y)
      const ncApplied = [];
      for (const nc of (intentionalNc || [])) {
        const pinInfo = placedByRef[nc.ref]?.pins?.[String(nc.pin)];
        if (pinInfo?.primitiveId) {
          try {
            const ret = await eda.sch_PrimitivePin.modify(pinInfo.primitiveId, {
              x: pinInfo.x,
              y: pinInfo.y,
              noConnected: true,
            });
            ncApplied.push({ ref: nc.ref, pin: nc.pin, ok: Boolean(ret), noConn: ret?.getState_NoConnected?.() });
          } catch (e) {
            ncApplied.push({ ref: nc.ref, pin: nc.pin, ok: false, err: String(e?.message || e) });
          }
        } else {
          ncApplied.push({ ref: nc.ref, pin: nc.pin, ok: false, err: "missing pin primitiveId" });
        }
      }

      try { await eda.dmt_EditorControl.zoomToAllPrimitives(); } catch {}
      await eda.sch_Document.save();
      await sleep(1500);
      return { wireCount, wireErrs, noteCount, styledAttrCount, ncApplied };
      