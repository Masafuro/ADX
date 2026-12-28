#!/usr/bin/env python3
"""Generate the single DEV voice clip for the v12 Gist disclaimer card via OmniVoice."""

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

OUT_DIR = Path(__file__).resolve().parent
OMNIVOICE_URL = "http://192.168.68.5:8000"
VOICE_ZIP = Path("/home/ubuntu/AgentWorkspace/Dev/github/ADX/memo/Omnivoice/DEV.omnicast-voice.zip")
SCRATCH_REF = Path("/home/ubuntu/.gemini/antigravity/brain/ba98ec56-6079-4273-af62-37da4bccd209/scratch/v9_ref")

TEXT = (
    "This video shows excerpts and my field notes. "
    "The full verbatim prompt and response transcript is linked on GitHub Gist in the description."
)
RAW_MIN_MEAN_DB = -30.0
RAW_MIN_MAX_DB = -14.0
TARGET_MEAN_DB = -19.5
MAX_RETRIES = 3


def extract_voice() -> tuple[Path, dict]:
    if not (SCRATCH_REF / "profile.json").exists():
        SCRATCH_REF.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(VOICE_ZIP, "r") as zf:
            zf.extractall(SCRATCH_REF)
    prof = json.loads((SCRATCH_REF / "profile.json").read_text(encoding="utf-8"))
    return SCRATCH_REF / prof.get("ref_audio", "ref_audio.wav"), prof


def measure_volume(path: Path) -> tuple[float, float]:
    res = subprocess.run(
        ["ffmpeg", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"],
        stderr=subprocess.PIPE, stdout=subprocess.DEVNULL, text=True, check=False,
    )
    m = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", res.stderr)
    mx = re.search(r"max_volume:\s*([-\d.]+)\s*dB", res.stderr)
    return float(m.group(1)), float(mx.group(1))


def probe_duration(path: Path) -> float:
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        text=True,
    ).strip())


def normalize_fixed_gain(raw_wav: Path, out_wav: Path, lead: float = 0.16, tail: float = 0.45) -> tuple[float, float, float]:
    trimmed = out_wav.with_suffix(".trim.wav")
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
            str(out_wav),
        ])
        fm, fmx = measure_volume(out_wav)
        return gain_db, fm, fmx
    finally:
        trimmed.unlink(missing_ok=True)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ref_audio, prof = extract_voice()
    client = GradioOmniVoiceClient(OMNIVOICE_URL)

    raw = OUT_DIR / "gist_intro_raw.wav"
    norm = OUT_DIR / "gist_intro.wav"
    req = CloneSynthesisRequest(
        text=TEXT, ref_audio_path=ref_audio, ref_text=prof.get("ref_text", ""),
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
        print(f"[QA RETRY {attempt}/{MAX_RETRIES}] gist_intro raw={m:.1f}/{mx:.1f} dB")
    best_tmp.replace(raw)

    gain_db, fm, fmx = normalize_fixed_gain(raw, norm)
    dur = probe_duration(norm)
    ok = (-23.5 <= fm <= -16.0) and (-8.0 <= fmx <= -0.5)
    meta = {
        "text_en": TEXT,
        "text_ja": "この動画ではやりとりの抜粋と現場メモを紹介します。プロンプトと応答の全文は、概要欄の GitHub Gist に置いてあります。",
        "duration": round(dur, 3),
        "raw_mean_db": best_stats[0],
        "raw_max_db": best_stats[1],
        "gain_db": round(gain_db, 2),
        "final_mean_db": fm,
        "final_max_db": fmx,
        "retries": tries,
        "ok": ok,
    }
    (OUT_DIR / "gist_intro_meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[gist_intro] dur={dur:.3f}s | tries={tries} | raw={best_stats[0]:.1f}/{best_stats[1]:.1f} | final={fm:.1f}/{fmx:.1f} [{'OK' if ok else 'WARN'}]")
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
