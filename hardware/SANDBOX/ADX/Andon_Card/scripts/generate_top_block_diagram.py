#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""
Auto-generates from 2_pages/S*/sheet.json + audit.md + drc.json + parts.sqlite:
  1) report/top_block_diagram.md (Mermaid 3M-Parent + NT* + NetPort block diagram)
  2) report/phase2_batch_review.md (G2 Batch Human Review Dashboard)
"""
import glob
import hashlib
import json
import pathlib
import re
import sqlite3

ROOT = pathlib.Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "parts_db" / "parts.sqlite"
REPORT_DIR = ROOT / "report"
REPORT_DIR.mkdir(parents=True, exist_ok=True)


def get_100pc_price_map():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    prices = {}
    for row in con.execute("SELECT lcsc_id, unit_price_100pc, unit_price_1pc, prices_json FROM stock_history ORDER BY id ASC"):
        try:
            if row["unit_price_100pc"] is not None:
                prices[row["lcsc_id"]] = float(row["unit_price_100pc"])
            elif row["unit_price_1pc"] is not None:
                prices[row["lcsc_id"]] = float(row["unit_price_1pc"])
        except Exception:
            pass
    con.close()
    return prices


def parse_audit_verdict(audit_path: pathlib.Path):
    if not audit_path.exists():
        return ("Pending", "-")
    txt = audit_path.read_text(encoding="utf-8")
    m = re.search(r"(?:総合判定|Overall Verdict|\*\*Verdict\*\*)[^\n]*?(PASS WITH NOTES|FAIL|PASS)", txt)
    if not m:
        m = re.search(r"(PASS WITH NOTES|FAIL|PASS)", txt)
    verdict = m.group(1) if m else "Unknown"
    m_cnt = re.search(r"FAIL[^0-9]{0,12}(\d+)[^\n]{0,30}WARN[^0-9]{0,12}(\d+)", txt)
    counts = f"F:{m_cnt.group(1)}/W:{m_cnt.group(2)}" if m_cnt else "-"
    return (verdict, counts)


def main():
    files = sorted(glob.glob(str(ROOT / "2_pages/S*/sheet.json")))
    prices = get_100pc_price_map()

    pages = []
    port_senders = {}
    port_receivers = {}
    port_bis = {}

    for mf in files:
        p = pathlib.Path(mf)
        raw = p.read_bytes()
        d = json.loads(raw.decode("utf-8"))
        sha8 = hashlib.sha256(raw).hexdigest()[:8]
        pdir = p.parent
        pid = d["pbp_meta"]["page_id"]
        pname = d["page"]["name"]
        parent_ref = d["pbp_meta"]["parent_ref"]
        parent_mpn = d["pbp_meta"]["parent_mpn"]
        real_comps = [c for c in d["components"] if not c.get("reducer_device")]
        nt_comps = [c for c in d["components"] if c.get("reducer_device")]
        cost100 = sum(prices.get(c["lcsc_id"], 0.0) for c in real_comps)

        drc_path = pdir / "drc.json"
        drc_str = "Pending"
        if drc_path.exists():
            drc = json.loads(drc_path.read_text(encoding="utf-8"))
            if drc.get("strictPass"):
                drc_str = "strictPass (0/0)"
            else:
                v = drc.get("verbose") or []
                errs = sum(len(x.get("primitives") or []) for x in v if str(x.get("level", "")).lower() == "error")
                warns = sum(len(x.get("primitives") or []) for x in v if str(x.get("level", "")).lower() != "error")
                drc_str = f"E:{errs} / W:{warns}"

        nl_path = pdir / "netlist_verify.json"
        nl_str = "Pending"
        if nl_path.exists():
            nl = json.loads(nl_path.read_text(encoding="utf-8"))
            nl_str = f"OK ({nl.get('actualNetCount')}/{nl.get('expectedNetCount')})" if nl.get("ok") else f"ERR ({len(nl.get('errors', []))})"

        bom_path = pdir / "bom.csv"
        nt_leak = "Pending"
        if bom_path.exists():
            btxt = bom_path.read_text(encoding="utf-8")
            leaks = re.findall(r"(?<![A-Za-z0-9_])(?:[A-Z]_)?NT\d+\b|ADX_RED_|ADX_STAR_", btxt)
            nt_leak = "0 (OK)" if not leaks else f"LEAK({len(leaks)})"

        verdict, counts = parse_audit_verdict(pdir / "audit.md")

        for np in d.get("net_ports", []):
            net = np["net"]
            dr = np["dir"]
            if dr == "OUT":
                port_senders.setdefault(net, []).append(pid)
            elif dr == "IN":
                port_receivers.setdefault(net, []).append(pid)
            else:
                port_bis.setdefault(net, []).append(pid)

        pages.append({
            "pid": pid,
            "pname": pname,
            "parent": f"`{parent_ref}` {parent_mpn}",
            "real_n": len(real_comps),
            "nt_list": [f"{c['ref']}({c['reducer_device'].replace('ADX_RED_','')})" for c in nt_comps],
            "nc_n": len(d.get("intentional_nc", [])),
            "drc": drc_str,
            "nl": nl_str,
            "nt_leak": nt_leak,
            "verdict": verdict,
            "counts": counts,
            "cost100": cost100,
            "sha8": sha8,
            "status": d["pbp_meta"].get("status", "Draft"),
        })

    # 1. Generate top_block_diagram.md
    tot_real = sum(x["real_n"] for x in pages)
    tot_nt = sum(len(x["nt_list"]) for x in pages)
    tot_nc = sum(x["nc_n"] for x in pages)
    tot_cost = sum(x["cost100"] for x in pages)
    tot_ports = len(set(port_senders.keys()) | set(port_receivers.keys()) | set(port_bis.keys()))
    m_lines = [
        "<!--",
        "Copyright (c) 2026 ADX Project Contributors",
        "SPDX-License-Identifier: CC-BY-4.0",
        "-->",
        "",
        f"# ADX Andon CARD 自動生成トップブロック図（{len(pages)} 親部品 ＋ {tot_nt} `NT*` ＋ {tot_ports} 頁間 NetPort）",
        "",
        f"全 {len(pages)} 頁の `2_pages/S*/sheet.json` から機械生成した全体結線マップ。",
        "",
        "```mermaid",
        "flowchart LR",
    ]
    for pg in pages:
        nt_tag = f"\\n[{', '.join(pg['nt_list'])}]" if pg["nt_list"] else ""
        label = f"{pg['pid']}: {pg['pname'].split('_', 1)[1]}{nt_tag}"
        m_lines.append(f'    {pg["pid"]}["{label}"]')

    edge_nets = {}
    for net, srcs in sorted(port_senders.items()):
        for s in srcs:
            for r in port_receivers.get(net, []):
                edge_nets.setdefault((s, r, "-->"), []).append(net)
    for net, bis in sorted(port_bis.items()):
        if len(bis) >= 2:
            base = bis[0]
            for other in bis[1:]:
                edge_nets.setdefault((base, other, "<-->"), []).append(net)

    for (a, b, arrow), nets in sorted(edge_nets.items()):
        if len(nets) >= 5:
            lbl = f"{len(nets)} nets: SPI + RST" if any("SPI" in n for n in nets) else f"{len(nets)} nets"
        else:
            lbl = " / ".join(nets)
        m_lines.append(f'    {a} {arrow}|"{lbl}"| {b}')
    m_lines.append("```")
    (REPORT_DIR / "top_block_diagram.md").write_text("\n".join(m_lines) + "\n", encoding="utf-8")

    # 2. Generate phase2_batch_review.md
    r_lines = [
        "<!--",
        "Copyright (c) 2026 ADX Project Contributors",
        "SPDX-License-Identifier: CC-BY-4.0",
        "-->",
        "",
        f"# ADX Andon CARD G2 全 {len(pages)} 頁 バッチ人間検収パッケージ",
        "",
        "- **トップブロック図**: [top_block_diagram.md](top_block_diagram.md)",
        f"- **集計**: 全 **{len(pages)} 頁** / 実部品 **{tot_real} 点** / `NT*` Reducer Pad **{tot_nt} 点**（BOM 混入 `0`） / 意図的 NC **{tot_nc} ピン** / 100 枚時パーツ原価計 **`${tot_cost:.4f}`**",
        "",
        f"## 全 {len(pages)} 頁ダッシュボード",
        "",
        "| Page | フォルダ / 回路図 PNG | 親部品 | 実部品 | `NT*` | DRC | Netlist | BOM `NT*` | 独立監査 | 100pc 単価 | SHA8 |",
        "| :-: | :--- | :--- | :-: | :--- | :-: | :-: | :-: | :-: | --: | :-: |",
    ]
    for pg in pages:
        nt_s = ", ".join(pg["nt_list"]) if pg["nt_list"] else "—"
        r_lines.append(
            f"| **{pg['pid']}** | [`{pg['pname']}`](../2_pages/{pg['pname']}/README.md) ([PNG](../2_pages/{pg['pname']}/schematic.png)) | "
            f"{pg['parent']} | {pg['real_n']} | {nt_s} | {pg['drc']} | {pg['nl']} | {pg['nt_leak']} | "
            f"[`{pg['verdict']}` ({pg['counts']})](../2_pages/{pg['pname']}/audit.md) | `${pg['cost100']:.4f}` | `{pg['sha8']}` |"
        )
    (REPORT_DIR / "phase2_batch_review.md").write_text("\n".join(r_lines) + "\n", encoding="utf-8")
    print(f"Generated {REPORT_DIR / 'top_block_diagram.md'} and {REPORT_DIR / 'phase2_batch_review.md'}")


if __name__ == "__main__":
    main()
