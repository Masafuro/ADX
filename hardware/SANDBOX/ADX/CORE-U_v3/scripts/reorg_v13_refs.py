#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""CORE-U v3 v1.3 Deterministic Reference Designator Reorganizer

Reads plan/v1_3_ref_map.json (74-component SSOT) and performs safe single-pass
token-boundary replacement across:
  1. Active scripts (generate_final_bom.py, generate_net_rules.py,
     generate_preplace_plan.py, inspect_pcb_footprints.mjs, render_ratsnest_views.py)
  2. All 14 2_pages/S01..S14/sheet.json (structured JSON fields + text notes)
     and 2_pages/S01..S14/README.md
  3. 1_architecture/architecture_contract.md & parent_pages_manifest.json
  4. 5_route/README.md, routing_instruction.md, routing_log.md

NEVER touches:
  - Any approval.md (PBP R10 human-only rule)
  - Any net names (protected by (?<![A-Za-z0-9_]) boundary, e.g. USB_POW_VBUS_U101)
  - S12_LED_DRV_Q501 / S14_LED_DRV_Q502 folder/page names (protected by _ prefix)
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
MAP_PATH = ROOT / "plan" / "v1_3_ref_map.json"


def build_replacer(old_to_new: dict[str, str]):
    # Sort longest first for safety; single-pass prevents any chaining
    keys = sorted(old_to_new.keys(), key=len, reverse=True)
    pat = re.compile(r"(?<![A-Za-z0-9_])(?:" + "|".join(re.escape(k) for k in keys) + r")(?![A-Za-z0-9_])")

    def sub_text(text: str) -> tuple[str, int]:
        count = 0

        def _rep(m):
            nonlocal count
            count += 1
            return old_to_new[m.group(0)]

        return pat.sub(_rep, text), count

    return sub_text


def replace_json_obj(obj, sub_text, protect_keys=frozenset({"net", "nets", "net_class"})):
    """Recursively replace designator tokens in sheet.json while NEVER touching net names or page names."""
    if isinstance(obj, str):
        new_s, _ = sub_text(obj)
        return new_s
    if isinstance(obj, list):
        return [replace_json_obj(x, sub_text, protect_keys) for x in obj]
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if k in protect_keys:
                out[k] = v
            elif k == "connections" and isinstance(v, dict):
                # Keys of connections are NET NAMES -> keep verbatim; values are pin endpoints -> replace!
                out[k] = {net_name: replace_json_obj(eps, sub_text, protect_keys) for net_name, eps in v.items()}
            elif k == "page" and isinstance(v, dict):
                # Keep page.name verbatim (preserves S12_LED_DRV_Q501 / S14_LED_DRV_Q502), update title/subtitle/etc.
                new_p = {}
                for pk, pv in v.items():
                    new_p[pk] = pv if pk == "name" else replace_json_obj(pv, sub_text, protect_keys)
                out[k] = new_p
            else:
                out[k] = replace_json_obj(v, sub_text, protect_keys)
        return out
    return obj


def main():
    ref_map = json.loads(MAP_PATH.read_text("utf-8"))
    old_to_new = ref_map["old_to_new"]
    assert len(old_to_new) == 74
    sub_text = build_replacer(old_to_new)

    # 1. Active scripts
    script_files = [
        ROOT / "scripts/generate_final_bom.py",
        ROOT / "scripts/generate_net_rules.py",
        ROOT / "scripts/generate_preplace_plan.py",
        ROOT / "scripts/inspect_pcb_footprints.mjs",
        ROOT / "scripts/render_ratsnest_views.py",
    ]
    print("=== Updating active scripts ===")
    for p in script_files:
        orig = p.read_text("utf-8")
        new_t, n = sub_text(orig)
        p.write_text(new_t, "utf-8")
        print(f"  {p.name:30s}: {n:4d} replacements")

    # 2. All 14 2_pages/S*/sheet.json + README.md
    print("=== Updating 14 pages (sheet.json + README.md) ===")
    total_comps = 0
    for sp in sorted((ROOT / "2_pages").glob("S*/sheet.json")):
        d = json.loads(sp.read_text("utf-8"))
        # Verify net keys unchanged before/after
        old_nets = set(d.get("connections", {}).keys())
        old_page_name = d["page"]["name"]
        d_new = replace_json_obj(d, sub_text)
        assert set(d_new.get("connections", {}).keys()) == old_nets, f"Net key mutated in {sp}!"
        assert d_new["page"]["name"] == old_page_name, f"Page name mutated in {sp}!"
        # Bump sheet pbp_meta note/version
        d_new.setdefault("pbp_meta", {})["ref_convention"] = "pbp_naming_convention_v1.0"
        d_new["pbp_meta"]["revision"] = "v1.3"
        sp.write_text(json.dumps(d_new, indent=2, ensure_ascii=False) + "\n", "utf-8")
        total_comps += len(d_new["components"])

        rm = sp.parent / "README.md"
        if rm.exists():
            rm_new, rn = sub_text(rm.read_text("utf-8"))
            rm.write_text(rm_new, "utf-8")
        else:
            rn = 0
        print(f"  {old_page_name:24s}: {len(d_new['components']):2d} comps | README {rn:3d} reps")
    assert total_comps == 74

    # 3. Phase 1 & Phase 5 & report docs
    doc_files = [
        ROOT / "1_architecture/architecture_contract.md",
        ROOT / "1_architecture/parent_pages_manifest.json",
        ROOT / "5_route/README.md",
        ROOT / "5_route/routing_instruction.md",
        ROOT / "5_route/routing_log.md",
        ROOT / "report/pcb_layout_and_assembly_guide.md",
    ]
    print("=== Updating architecture / routing / report docs ===")
    for p in doc_files:
        if not p.exists():
            continue
        orig = p.read_text("utf-8")
        new_t, n = sub_text(orig)
        p.write_text(new_t, "utf-8")
        print(f"  {str(p.relative_to(ROOT)):45s}: {n:4d} replacements")


if __name__ == "__main__":
    main()
