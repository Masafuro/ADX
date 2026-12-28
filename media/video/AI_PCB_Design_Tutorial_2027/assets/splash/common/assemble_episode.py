#!/usr/bin/env python3
"""Reusable lossless episode assembler for AI PCB Design Tutorial 2027.

Reads a JSON manifest listing chunks in playback order, verifies bit-exact
stream compatibility for `-c copy` concat, writes:
  - <output_name>_en.mp4  (lossless concat +faststart)
  - <output_name>_en.srt  (offset-merged English subtitles)
  - <output_name>_ja.srt  (offset-merged Japanese subtitles)
  - chapters_en.txt / chapters_ja.txt
  - concat.txt / assemble_report.json

Usage:
  python3 assemble_episode.py --manifest episode_manifest.json [--check-only]
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

EXPECTED_V = {
    "codec_name": "h264",
    "profile": "High",
    "width": 1920,
    "height": 1080,
    "pix_fmt": "yuv420p",
    "r_frame_rate": "30/1",
    "time_base": "1/15360",
}
EXPECTED_A = {
    "codec_name": "aac",
    "profile": "LC",
    "sample_rate": "48000",
    "channels": 2,
}


def resolve_path(base: Path, raw: str | None) -> Path | None:
    if not raw:
        return None
    p = Path(raw)
    return p if p.is_absolute() else (base / p).resolve()


def probe_chunk(path: Path) -> tuple[float, dict, dict]:
    raw = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-print_format", "json",
            "-show_entries",
            "format=duration:stream=codec_type,codec_name,profile,width,height,pix_fmt,r_frame_rate,time_base,sample_rate,channels",
            str(path),
        ],
        text=True,
    )
    info = json.loads(raw)
    dur = float(info["format"]["duration"])
    v_stream = next((s for s in info["streams"] if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in info["streams"] if s.get("codec_type") == "audio"), None)
    if v_stream is None or a_stream is None:
        raise RuntimeError(f"Missing video or audio stream in {path}")
    return dur, v_stream, a_stream


def check_spec(path: Path, v: dict, a: dict) -> list[str]:
    issues = []
    for k, exp in EXPECTED_V.items():
        if v.get(k) != exp:
            issues.append(f"{path.name} video {k}={v.get(k)!r} (expected {exp!r})")
    for k, exp in EXPECTED_A.items():
        if a.get(k) != exp:
            issues.append(f"{path.name} audio {k}={a.get(k)!r} (expected {exp!r})")
    return issues


def measure_volume(path: Path) -> tuple[float, float]:
    res = subprocess.run(
        ["ffmpeg", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"],
        stderr=subprocess.PIPE, stdout=subprocess.DEVNULL, text=True, check=False,
    )
    m = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", res.stderr)
    mx = re.search(r"max_volume:\s*([-\d.]+)\s*dB", res.stderr)
    return float(m.group(1)), float(mx.group(1))


def parse_ts(s: str) -> float:
    h, m, rest = s.split(":")
    sec, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000.0


def fmt_ts(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def fmt_ch(sec: float) -> str:
    s = int(sec)
    m, s = divmod(s, 60)
    return f"{m:02d}:{s:02d}"


def parse_srt(path: Path) -> list[tuple[float, float, str]]:
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        return []
    cues: list[tuple[float, float, str]] = []
    for block in re.split(r"\n\s*\n", text):
        lines = block.splitlines()
        if len(lines) < 3 or "-->" not in lines[1]:
            continue
        t0, t1 = [x.strip() for x in lines[1].split("-->")]
        cues.append((parse_ts(t0), parse_ts(t1), "\n".join(lines[2:])))
    return cues


def write_srt(path: Path, cues: list[tuple[float, float, str]]) -> None:
    blocks = [f"{i}\n{fmt_ts(t0)} --> {fmt_ts(t1)}\n{txt}\n" for i, (t0, t1, txt) in enumerate(cues, 1)]
    path.write_text("\n".join(blocks), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description="Lossless `-c copy` episode assembler")
    ap.add_argument("--manifest", required=True, help="Path to episode manifest JSON")
    ap.add_argument("--check-only", action="store_true", help="Validate chunks and print timeline without writing MP4")
    args = ap.parse_args()

    manifest_path = Path(args.manifest).resolve()
    base = manifest_path.parent
    cfg = json.loads(manifest_path.read_text(encoding="utf-8"))

    out_dir = resolve_path(base, cfg["out_dir"])
    assert out_dir is not None
    output_name: str = cfg["output_name"]
    parts = cfg["parts"]
    if not parts:
        raise RuntimeError("Manifest has no parts")

    resolved = []
    spec_issues: list[str] = []
    offset = 0.0
    ch_en: list[str] = []
    ch_ja: list[str] = []
    en_cues: list[tuple[float, float, str]] = []
    ja_cues: list[tuple[float, float, str]] = []

    print(f"=== Checking {len(parts)} chunks ===")
    for idx, p in enumerate(parts, 1):
        mp4 = resolve_path(base, p["mp4"])
        assert mp4 is not None
        if not mp4.exists():
            raise FileNotFoundError(f"Chunk not found: {mp4}")
        dur, v, a = probe_chunk(mp4)
        issues = check_spec(mp4, v, a)
        spec_issues.extend(issues)
        en_srt = resolve_path(base, p.get("en_srt"))
        ja_srt = resolve_path(base, p.get("ja_srt"))
        print(f"  [{idx:02d}] {fmt_ch(offset)}  offset={offset:7.3f}s  dur={dur:7.3f}s  {p['label_en']}  [{'OK' if not issues else 'MISMATCH'}]")
        ch_en.append(f"{fmt_ch(offset)} {p['label_en']}")
        ch_ja.append(f"{fmt_ch(offset)} {p['label_ja']}")
        if en_srt and en_srt.exists():
            for t0, t1, txt in parse_srt(en_srt):
                en_cues.append((t0 + offset, t1 + offset, txt))
        if ja_srt and ja_srt.exists():
            for t0, t1, txt in parse_srt(ja_srt):
                ja_cues.append((t0 + offset, t1 + offset, txt))
        resolved.append({"label_en": p["label_en"], "mp4": str(mp4), "offset_sec": round(offset, 3), "duration_sec": round(dur, 3)})
        offset += dur

    if spec_issues:
        print("\nERROR: Stream spec mismatch — refusing `-c copy` concat:", file=sys.stderr)
        for iss in spec_issues:
            print(f"  - {iss}", file=sys.stderr)
        sys.exit(1)

    print(f"\nALL SPECS OK | EST_TOTAL={offset:.3f}s ({offset/60:.2f} min) | EN_CUES={len(en_cues)} | JA_CUES={len(ja_cues)}")
    print("\n--- chapters_en.txt ---")
    print("\n".join(ch_en))
    print("\n--- chapters_ja.txt ---")
    print("\n".join(ch_ja))

    if args.check_only:
        print("\n(--check-only: no files written)")
        return

    out_dir.mkdir(parents=True, exist_ok=True)
    concat_file = out_dir / "concat.txt"
    concat_file.write_text("\n".join(f"file '{r['mp4']}'" for r in resolved) + "\n", encoding="utf-8")

    out_mp4 = out_dir / f"{output_name}_en.mp4"
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_file),
        "-c", "copy", "-movflags", "+faststart",
        str(out_mp4),
    ])

    write_srt(out_dir / f"{output_name}_en.srt", en_cues)
    write_srt(out_dir / f"{output_name}_ja.srt", ja_cues)
    (out_dir / "chapters_en.txt").write_text("\n".join(ch_en) + "\n", encoding="utf-8")
    (out_dir / "chapters_ja.txt").write_text("\n".join(ch_ja) + "\n", encoding="utf-8")

    actual_dur, _, _ = probe_chunk(out_mp4)
    mm, mmx = measure_volume(out_mp4)
    report = {
        "output_mp4": str(out_mp4),
        "duration_sec": round(actual_dur, 3),
        "size_bytes": out_mp4.stat().st_size,
        "mean_db": mm,
        "max_db": mmx,
        "en_cues": len(en_cues),
        "ja_cues": len(ja_cues),
        "parts": resolved,
    }
    (out_dir / "assemble_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nDONE! {out_mp4} ({actual_dur:.3f}s, {out_mp4.stat().st_size/1024/1024:.2f} MB) | mean={mm:.1f} dB, max={mmx:.1f} dB")


if __name__ == "__main__":
    main()
