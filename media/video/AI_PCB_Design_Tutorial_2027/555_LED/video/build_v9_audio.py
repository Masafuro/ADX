#!/usr/bin/env python3
"""Generate v9 Field Note Essay audio (single grounded DEV voice) directly via OmniVoice
with raw QA, auto-retry, short-clip-safe fixed-gain normalization, and subtle NOTE chime.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

OMNICAST_SRC = Path("/home/ubuntu/AgentWorkspace/Dev/github/OmniCast/src")
if str(OMNICAST_SRC) not in sys.path:
    sys.path.insert(0, str(OMNICAST_SRC))

from omnicast.omnivoice import CloneSynthesisRequest, GradioOmniVoiceClient

VIDEO_DIR = Path(__file__).resolve().parent
BEATS_PATH = VIDEO_DIR / "v9_beats.json"
BUILD_DIR = VIDEO_DIR / "build_v9"
AUDIO_OUT = BUILD_DIR / "audio"
OMNIVOICE_URL = "http://192.168.68.5:8000"
VOICE_ZIP = Path("/home/ubuntu/AgentWorkspace/Dev/github/ADX/memo/Omnivoice/DEV.omnicast-voice.zip")
SCRATCH_REF = Path("/home/ubuntu/.gemini/antigravity/brain/ba98ec56-6079-4273-af62-37da4bccd209/scratch/v9_ref")

RAW_MIN_MEAN_DB = -30.0
RAW_MIN_MAX_DB = -14.0
TARGET_MEAN_DB = -19.5
MAX_RETRIES = 3


def extract_voice() -> tuple[Path, dict]:
    SCRATCH_REF.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(VOICE_ZIP, "r") as zf:
        zf.extractall(SCRATCH_REF)
    prof = json.loads((SCRATCH_REF / "profile.json").read_text(encoding="utf-8"))
    return SCRATCH_REF / prof.get("ref_audio", "ref_audio.wav"), prof


def probe_duration(path: Path) -> float:
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        text=True,
    ).strip())


def measure_volume(path: Path) -> tuple[float, float]:
    res = subprocess.run(
        ["ffmpeg", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"],
        stderr=subprocess.PIPE, stdout=subprocess.DEVNULL, text=True, check=False,
    )
    m = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", res.stderr)
    mx = re.search(r"max_volume:\s*([-\d.]+)\s*dB", res.stderr)
    return float(m.group(1)), float(mx.group(1))


def fmt_srt(s: float) -> str:
    ms = int(round(max(0.0, s) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    sec, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"


def make_note_chime(out_wav: Path, gain: float = 0.042) -> None:
    expr = f"{gain}*sin(2*PI*523.25*t)*exp(-16*t)*between(t,0,0.28)"
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-t", "0.320",
        "-i", f"aevalsrc='{expr}':s=48000:c=stereo", str(out_wav),
    ])


def normalize_fixed_gain(raw_wav: Path, out_wav: Path, lead: float = 0.18, tail: float = 0.45, prefix_wav: Path | None = None) -> tuple[float, float, float]:
    trimmed = out_wav.with_suffix(".trim.wav")
    body = out_wav.with_suffix(".body.wav")
    try:
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error", "-i", str(raw_wav),
            "-af", (
                "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,"
                "areverse,"
                "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.09,"
                "areverse,"
                "aformat=sample_rates=48000:channel_layouts=stereo"
            ),
            str(trimmed),
        ])
        am, amx = measure_volume(trimmed)
        gain_db = max(-6.0, min(14.0, TARGET_MEAN_DB - am))
        if amx + gain_db > 1.5:
            gain_db = 1.5 - amx
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error", "-i", str(trimmed),
            "-af", (
                f"volume={gain_db:.2f}dB,"
                "alimiter=limit=-1.5dB:attack=5:release=50:level=disabled,"
                f"adelay={int(lead*1000)}|{int(lead*1000)},"
                f"apad=pad_dur={tail:.3f},"
                "aformat=sample_rates=48000:channel_layouts=stereo"
            ),
            str(body),
        ])
        fm, fmx = measure_volume(body)
        if prefix_wav is not None:
            subprocess.check_call([
                "ffmpeg", "-y", "-v", "error", "-i", str(prefix_wav), "-i", str(body),
                "-filter_complex", "[0:a][1:a]concat=n=2:v=0:a=1[aout]", "-map", "[aout]", str(out_wav),
            ])
        else:
            body.replace(out_wav)
        return gain_db, fm, fmx
    finally:
        trimmed.unlink(missing_ok=True)
        body.unlink(missing_ok=True)


def main() -> None:
    AUDIO_OUT.mkdir(parents=True, exist_ok=True)
    beats = json.loads(BEATS_PATH.read_text(encoding="utf-8"))
    ref_audio, prof = extract_voice()
    client = GradioOmniVoiceClient(OMNIVOICE_URL)

    note_chime = AUDIO_OUT / "_note_chime.wav"
    make_note_chime(note_chime)

    timeline = []
    srt_entries = []
    srt_idx = 1
    cursor = 0.0
    qa_warnings = []

    for b in beats:
        bid = b["id"]
        if b["plate"] == "splash":
            dur = float(b["duration"])
            timeline.append({**b, "start": round(cursor, 3), "end": round(cursor + dur, 3), "duration": dur, "wav": None})
            cursor += dur
            continue

        raw = AUDIO_OUT / f"{bid}_raw.wav"
        norm = AUDIO_OUT / f"{bid}.wav"
        req = CloneSynthesisRequest(
            text=b["text"], ref_audio_path=ref_audio, ref_text=prof.get("ref_text", ""),
            instruct=prof.get("default_instruct", ""), lang="English", speed=0.96,
        )
        best_m, best_tmp, best_stats, tries = -999.0, raw.with_suffix(".best.wav"), (-99.0, -99.0), 0
        for attempt in range(1, MAX_RETRIES + 1):
            tries = attempt
            tmp = raw.with_suffix(f".t{attempt}.wav")
            client.synthesize_clone(req, tmp)
            m, mx = measure_volume(tmp)
            if m > best_m:
                best_m, best_stats = m, (m, mx)
                tmp.replace(best_tmp)
            else:
                tmp.unlink(missing_ok=True)
            if m >= RAW_MIN_MEAN_DB and mx >= RAW_MIN_MAX_DB:
                break
            print(f"    [QA RETRY {attempt}/{MAX_RETRIES}] {bid} raw={m:.1f}/{mx:.1f} dB")
        best_tmp.replace(raw)

        is_note = b["plate"] in ("note", "note_final")
        tail = 0.65 if is_note else 0.40
        prefix = note_chime if is_note else None
        gain_db, fm, fmx = normalize_fixed_gain(raw, norm, lead=0.16, tail=tail, prefix_wav=prefix)
        dur = probe_duration(norm)
        ok = (-23.5 <= fm <= -16.0) and (-8.0 <= fmx <= -0.5)
        if not ok:
            qa_warnings.append((bid, fm, fmx))
        print(f"[{bid:<10}] {b['plate']:<14} {dur:5.2f}s | tries={tries} | raw={best_stats[0]:5.1f}/{best_stats[1]:5.1f} | final={fm:5.1f}/{fmx:5.1f} [{'OK' if ok else 'WARN'}]")

        off = 0.32 if prefix is not None else 0.0
        srt_entries.append((srt_idx, cursor + 0.16 + off, cursor + dur - tail, b["text"]))
        srt_idx += 1

        timeline.append({
            **b, "start": round(cursor, 3), "end": round(cursor + dur, 3), "duration": round(dur, 3),
            "wav": str(norm.relative_to(VIDEO_DIR)),
            "audio_qa": {"raw_mean_db": best_stats[0], "raw_max_db": best_stats[1], "final_mean_db": fm, "final_max_db": fmx, "retries": tries, "ok": ok},
        })
        cursor += dur

    (BUILD_DIR / "timeline_v9.json").write_text(json.dumps({
        "voice": "DEV", "omnivoice_url": OMNIVOICE_URL, "total_duration": round(cursor, 3),
        "qa_warnings": qa_warnings, "beats": timeline,
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    (BUILD_DIR / "subtitles_v9_en.srt").write_text(
        "\n".join(f"{i}\n{fmt_srt(a)} --> {fmt_srt(b)}\n{t}\n" for i, a, b, t in srt_entries),
        encoding="utf-8",
    )
    print(f"\nDONE! Total v9 duration: {cursor:.2f}s ({cursor/60:.2f} min), QA warnings: {len(qa_warnings)}")


if __name__ == "__main__":
    main()
