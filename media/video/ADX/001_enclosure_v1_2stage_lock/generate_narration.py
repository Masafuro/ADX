#!/usr/bin/env python3
"""Generate DEV narration WAVs for ADX Short 001 via OmniVoice + automated QA."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
OMNIVOICE_URL = "http://192.168.68.5:8000"
OMNICAST_SRC = Path("/home/ubuntu/AgentWorkspace/Dev/github/OmniCast/src")
VOICE_ZIP = REPO_ROOT / "media" / "voice" / "DEV.omnicast-voice.zip"
OUT_DIR = HERE / "audio"

SR = 48000
TARGET_MEAN_DB = -19.5
RAW_MIN_MEAN_DB = -30.0
RAW_MIN_MAX_DB = -14.0
FINAL_MIN_MEAN_DB = -23.5
FINAL_MAX_MEAN_DB = -16.0
FINAL_MIN_PEAK_DB = -8.0
FINAL_MAX_PEAK_DB = -0.5
MAX_RETRIES = 3
SPEED = 1.0

LINES = [
    ("L1", "This is ADX, still in development."),
    ("L2", "No screws needed. It uses the same M three holes for a two-stage snap lock."),
    ("L3a", "Stage one catches the rear M three hole."),
    ("L3b", "So the board stands on its own."),
    ("L4a", "Push once more."),
    ("L4b", "Stage two locks into the front M three hole."),
    ("L5", "Next up, widening the bottom notch and tuning the I D C cable length."),
]


def measure_volume(path: Path) -> tuple[float, float]:
    proc = subprocess.run(
        ["ffmpeg", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
        check=True,
    )
    m_mean = re.search(r"mean_volume:\s*(-?[0-9.]+)\s*dB", proc.stderr)
    m_max = re.search(r"max_volume:\s*(-?[0-9.]+)\s*dB", proc.stderr)
    if not m_mean or not m_max:
        raise RuntimeError(f"volumedetect parse failed for {path}")
    return float(m_mean.group(1)), float(m_max.group(1))


def probe_duration(path: Path) -> float:
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        text=True,
    ).strip())


def normalize_fixed_gain(raw_wav: Path, out_wav: Path, lead: float = 0.04, tail: float = 0.08) -> tuple[float, float]:
    trimmed = out_wav.with_suffix(".trim.wav")
    try:
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error", "-i", str(raw_wav),
            "-af", (
                "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.04,"
                "areverse,"
                "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.06,"
                "areverse,"
                f"aformat=sample_rates={SR}:channel_layouts=stereo"
            ),
            str(trimmed),
        ])
        am, amx = measure_volume(trimmed)
        gain_db = max(-6.0, min(14.0, TARGET_MEAN_DB - am))
        if amx + gain_db > -1.0:
            gain_db = -1.0 - amx
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error", "-i", str(trimmed),
            "-af", (
                f"volume={gain_db:.2f}dB,"
                "alimiter=limit=-1.5dB:attack=5:release=50:level=disabled,"
                f"adelay={int(lead * 1000)}|{int(lead * 1000)},"
                f"apad=pad_dur={tail:.3f},"
                f"aformat=sample_rates={SR}:channel_layouts=stereo"
            ),
            "-c:a", "pcm_s16le",
            str(out_wav),
        ])
        return measure_volume(out_wav)
    finally:
        trimmed.unlink(missing_ok=True)


def main() -> None:
    if str(OMNICAST_SRC) not in sys.path:
        sys.path.insert(0, str(OMNICAST_SRC))
    from omnicast.omnivoice import CloneSynthesisRequest, GradioOmniVoiceClient

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="adx_short_voice_") as td:
        ref_dir = Path(td)
        with zipfile.ZipFile(VOICE_ZIP, "r") as zf:
            zf.extractall(ref_dir)
        prof = json.loads((ref_dir / "profile.json").read_text(encoding="utf-8"))
        ref_audio = ref_dir / prof.get("ref_audio", "ref_audio.wav")

        client = GradioOmniVoiceClient(OMNIVOICE_URL)
        manifest = {}

        for lid, text in LINES:
            raw = OUT_DIR / f"{lid}_raw.wav"
            norm = OUT_DIR / f"{lid}.wav"
            if "--force" not in sys.argv and norm.exists() and raw.exists():
                fm, fmx = measure_volume(norm)
                dur = probe_duration(norm)
                print(f"[{lid}] CACHED dur={dur:.2f}s norm={fm:.1f}/{fmx:.1f} dB")
                manifest[lid] = {"text": text, "duration": round(dur, 4), "mean_db": fm, "peak_db": fmx}
                continue

            req = CloneSynthesisRequest(
                text=text,
                ref_audio_path=ref_audio,
                ref_text=prof.get("ref_text", ""),
                instruct=prof.get("default_instruct", ""),
                lang="English",
                speed=SPEED,
            )
            best_m = -999.0
            rm, rmx = -99.0, -99.0
            best_tmp = raw.with_suffix(".best.wav")
            tries = 0
            for attempt in range(1, MAX_RETRIES + 1):
                tries = attempt
                tmp = raw.with_suffix(f".t{attempt}.wav")
                client.synthesize_clone(req, tmp)
                m, mx = measure_volume(tmp)
                dur_raw = probe_duration(tmp)
                rate = dur_raw / max(1, len(text))
                if m > best_m:
                    best_m = m
                    rm, rmx = m, mx
                    tmp.replace(best_tmp)
                else:
                    tmp.unlink(missing_ok=True)
                if m >= RAW_MIN_MEAN_DB and mx >= RAW_MIN_MAX_DB and 0.03 <= rate <= 0.16:
                    break
                print(f"  [RETRY {attempt}] {lid} raw={m:.1f}/{mx:.1f} dB rate={rate:.3f}s/ch", flush=True)
            best_tmp.replace(raw)
            fm, fmx = normalize_fixed_gain(raw, norm)
            dur = probe_duration(norm)
            ok = (FINAL_MIN_MEAN_DB <= fm <= FINAL_MAX_MEAN_DB) and (FINAL_MIN_PEAK_DB <= fmx <= FINAL_MAX_PEAK_DB)
            print(f"[{lid}] tries={tries} dur={dur:.2f}s raw={rm:.1f}/{rmx:.1f} norm={fm:.1f}/{fmx:.1f} [{'OK' if ok else 'NG'}]", flush=True)
            if not ok:
                raise RuntimeError(f"QA failed for {lid}: norm={fm:.1f}/{fmx:.1f} dB")
            manifest[lid] = {"text": text, "duration": round(dur, 4), "mean_db": fm, "peak_db": fmx}

        (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print("Saved manifest:", OUT_DIR / "manifest.json")


if __name__ == "__main__":
    main()
