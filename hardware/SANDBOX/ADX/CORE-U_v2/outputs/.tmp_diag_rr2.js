
      const sleep = ms => new Promise(r => setTimeout(r, ms));
      if (true) {
        await eda.dmt_Project.openProject("bc94762350596314cfe00ef9b0a3cef8a140f1ee51b30ecfd6caca9567687365");
        await sleep(3500);
        await eda.dmt_EditorControl.openDocument("11d03759edce0686");
        await sleep(3000);
      }
      const regs = (await eda.pcb_PrimitiveRegion.getAll()) || [];
      const rrs = (await eda.pcb_Drc.getRegionRules()) || [];
      return {
        regs: regs.map(r => ({ id: r.getState_PrimitiveId(), name: r.getState_RegionName?.(), layer: r.getState_Layer?.(), ruleType: r.getState_RuleType?.() })),
        rrs
      };
    