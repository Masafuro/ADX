#!/usr/bin/env python3
"""Generate DEV + ECHO two-voice English dialogue audio directly via OmniVoice (/_clone_fn)
with raw-output loudness QA, auto-retry, short-clip-safe fixed-gain normalization, and final QA gate.
"""

from __future__ import annotations

import argparse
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
BEATS_PATH = VIDEO_DIR / "v2_beats.json"
BUILD_DIR = VIDEO_DIR / "build_v2"
AUDIO_OUT = BUILD_DIR / "audio"
OMNIVOICE_URL = "http://192.168.68.5:8000"

VOICE_ZIPS = {
    "DEV": Path("/home/ubuntu/AgentWorkspace/Dev/github/ADX/memo/Omnivoice/DEV.omnicast-voice.zip"),
    "ECHO": Path("/home/ubuntu/AgentWorkspace/Dev/github/ADX/memo/Omnivoice/ECHO.omnicast-voice.zip"),
}
SCRATCH_ROOT = Path("/home/ubuntu/.gemini/antigravity/brain/ba98ec56-6079-4273-af62-37da4bccd209/scratch/v2_refs")

# QA thresholds (per production_manual.md §2)
RAW_MIN_MEAN_DB = -30.0
RAW_MIN_MAX_DB = -14.0
TARGET_MEAN_DB = -19.5
MAX_RETRIES = 3

FINAL_MEAN_RANGE = (-23.5, -16.0)
FINAL_MAX_RANGE = (-8.0, -0.5)


def extract_voice(speaker: str) -> tuple[Path, dict]:
    dest = SCRATCH_ROOT / speaker
    dest.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(VOICE_ZIPS[speaker], "r") as zf:
        zf.extractall(dest)
    prof = json.loads((dest / "profile.json").read_text(encoding="utf-8"))
    ref_audio = dest / prof.get("ref_audio", "ref_audio.wav")
    if not ref_audio.exists():
        raise FileNotFoundError(ref_audio)
    return ref_audio, prof


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def measure_volume(path: Path) -> tuple[float, float]:
    res = subprocess.run(
        ["ffmpeg", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"],
        stderr=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        text=True,
        check=False,
    )
    mean_m = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", res.stderr)
    max_m = re.search(r"max_volume:\s*([-\d.]+)\s*dB", res.stderr)
    if not mean_m or not max_m:
        raise RuntimeError(f"Failed to measure volume for {path}")
    return float(mean_m.group(1)), float(max_m.group(1))


def fmt_srt(seconds: float) -> str:
    ms = int(round(max(0.0, seconds) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def normalize_fixed_gain(raw_wav: Path, out_wav: Path, lead: float = 0.14, tail: float = 0.24) -> tuple[float, float, float]:
    """Short-clip-safe normalization: trim silence -> measure active mean_volume -> fixed gain + alimiter.
    Avoids single-pass ffmpeg loudnorm's -17 dB drop bug on clips shorter than 3.0 s.
    """
    trimmed = out_wav.with_suffix(".trim.wav")
    try:
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error",
            "-i", str(raw_wav),
            "-af", (
                "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,"
                "areverse,"
                "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,"
                "areverse,"
                "aformat=sample_rates=48000:channel_layouts=stereo"
            ),
            str(trimmed),
        ])
        active_mean, active_max = measure_volume(trimmed)
        # Apply fixed gain toward TARGET_MEAN_DB while capping boost sensibly so noise floor stays clean
        gain_db = max(-6.0, min(14.0, TARGET_MEAN_DB - active_mean))
        # Also ensure peak won't crush too hard into limiter (soft safety ceiling ~ +10 dB over -1.5 dB headroom)
        if active_max + gain_db > 1.5:
            gain_db = 1.5 - active_max

        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error",
            "-i", str(trimmed),
            "-af", (
                f"volume={gain_db:.2f}dB,"
                "alimiter=limit=-1.5dB:attack=5:release=50:level=disabled,"
                f"adelay={int(lead*1000)}|{int(lead*1000)},"
                f"apad=pad_dur={tail:.3f},"
                "aformat=sample_rates=48000:channel_layouts=stereo"
            ),
            str(out_wav),
        ])
        final_mean, final_max = measure_volume(out_wav)
        return gain_db, final_mean, final_max
    finally:
        trimmed.unlink(missing_ok=True)


def make_chime_wav(out_wav: Path, freqs: tuple[float, float], dur: float, gain: float = 0.04) -> None:
    f1, f2 = freqs
    expr = (
        f"({gain}*sin(2*PI*{f1}*t)*exp(-14*t)*between(t,0,0.28))"
        f"+({gain}*sin(2*PI*{f2}*(t-0.09))*exp(-12*(t-0.09))*between(t,0.09,0.45))"
    )
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi", "-t", f"{dur:.3f}",
        "-i", f"aevalsrc='{expr}':s=48000:c=stereo",
        str(out_wav),
    ])


def synthesize_with_qa(client: GradioOmniVoiceClient, req: CloneSynthesisRequest, raw_wav: Path, reuse_ok_raw: bool) -> tuple[float, float, int]:
    """Generate raw WAV and auto-retry up to MAX_RETRIES if OmniVoice produces quiet/bad audio."""
    if reuse_ok_raw and raw_wav.exists():
        m, mx = measure_volume(raw_wav)
        if m >= RAW_MIN_MEAN_DB and mx >= RAW_MIN_MAX_DB:
            return m, mx, 0
        print(f"    Existing raw failed QA (mean={m:.1f}, max={mx:.1f}) -> regenerating")

    best_score = -999.0
    best_tmp = raw_wav.with_suffix(".best.wav")
    best_stats = (-99.0, -99.0)
    attempts = 0

    for attempt in range(1, MAX_RETRIES + 1):
        attempts = attempt
        tmp = raw_wav.with_suffix(f".try{attempt}.wav")
        client.synthesize_clone(req, tmp)
        m, mx = measure_volume(tmp)
        score = m
        if score > best_score:
            best_score = score
            best_stats = (m, mx)
            tmp.replace(best_tmp)
        else:
            tmp.unlink(missing_ok=True)

        if m >= RAW_MIN_MEAN_DB and mx >= RAW_MIN_MAX_DB:
            break
        print(f"    [QA RETRY {attempt}/{MAX_RETRIES}] raw quiet (mean={m:.1f} dB, max={mx:.1f} dB)")

    if best_tmp.exists():
        best_tmp.replace(raw_wav)
    return best_stats[0], best_stats[1], attempts


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reuse-ok-raw", action="store_true", help="Reuse existing *_raw.wav files that pass raw QA")
    args = parser.parse_args()

    AUDIO_OUT.mkdir(parents=True, exist_ok=True)
    beats = json.loads(BEATS_PATH.read_text(encoding="utf-8"))
    voices = {spk: extract_voice(spk) for spk in VOICE_ZIPS}
    client = GradioOmniVoiceClient(OMNIVOICE_URL)

    timeline = []
    srt_entries = []
    srt_idx = 1
    cursor = 0.0
    qa_warnings = []

    for beat in beats:
        bid = beat["id"]
        btype = beat["type"]

        if btype == "splash":
            dur = float(beat["duration"])
            timeline.append({**beat, "start": round(cursor, 3), "end": round(cursor + dur, 3), "duration": dur, "wav": None})
            cursor += dur
            continue

        if btype == "work":
            dur = float(beat["duration"])
            wav_path = AUDIO_OUT / f"{bid}.wav"
            make_chime_wav(wav_path, (440.0, 587.33), dur, gain=0.04)
            actual = probe_duration(wav_path)
            timeline.append({
                **beat,
                "start": round(cursor, 3),
                "end": round(cursor + actual, 3),
                "duration": round(actual, 3),
                "wav": str(wav_path.relative_to(VIDEO_DIR)),
            })
            cursor += actual
            print(f"[{bid}] WORK beat ({actual:.2f}s)")
            continue

        speaker = beat["speaker"]
        ref_audio, prof = voices[speaker]
        raw_wav = AUDIO_OUT / f"{bid}_raw.wav"
        norm_wav = AUDIO_OUT / f"{bid}.wav"

        req = CloneSynthesisRequest(
            text=beat["text"],
            ref_audio_path=ref_audio,
            ref_text=prof.get("ref_text", ""),
            instruct=prof.get("default_instruct", ""),
            lang="English",
            speed=1.02 if speaker == "ECHO" else 1.0,
        )
        raw_mean, raw_max, tries = synthesize_with_qa(client, req, raw_wav, args.reuse_ok_raw)
        tail = 0.35 if beat.get("loop_step") in (4, 6) else 0.20
        gain_db, final_mean, final_max = normalize_fixed_gain(raw_wav, norm_wav, lead=0.14, tail=tail)
        dur = probe_duration(norm_wav)

        ok_final = (FINAL_MEAN_RANGE[0] <= final_mean <= FINAL_MEAN_RANGE[1]) and (FINAL_MAX_RANGE[0] <= final_max <= FINAL_MAX_RANGE[1])
        tag = "OK" if ok_final else "QA_WARN"
        if not ok_final:
            qa_warnings.append((bid, final_mean, final_max))
        print(
            f"[{bid:<10}] {speaker:<4} {dur:5.2f}s | tries={tries} | "
            f"raw={raw_mean:5.1f}/{raw_max:5.1f} dB | gain={gain_db:+5.1f} dB | "
            f"final={final_mean:5.1f}/{final_max:5.1f} dB [{tag}]"
        )

        lbl = "DEV" if speaker == "DEV" else "Gemini"
        srt_entries.append((srt_idx, cursor + 0.14, cursor + dur - tail, f"[{lbl}] {beat['text']}"))
        srt_idx += 1

        timeline.append({
            **beat,
            "start": round(cursor, 3),
            "end": round(cursor + dur, 3),
            "duration": round(dur, 3),
            "wav": str(norm_wav.relative_to(VIDEO_DIR)),
            "audio_qa": {
                "raw_mean_db": raw_mean,
                "raw_max_db": raw_max,
                "gain_db": round(gain_db, 2),
                "final_mean_db": final_mean,
                "final_max_db": final_max,
                "retries": tries,
                "ok": ok_final,
            },
        })
        cursor += dur

    dur_path = BUILD_DIR / "timeline_v2.json"
    dur_path.write_text(json.dumps({
        "omnivoice_url": OMNIVOICE_URL,
        "voices": {k: v[1]["id"] for k, v in voices.items()},
        "normalization": "fixed_gain_alimiter",
        "target_mean_db": TARGET_MEAN_DB,
        "total_duration": round(cursor, 3),
        "qa_warnings": qa_warnings,
        "beats": timeline,
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    srt_path = BUILD_DIR / "subtitles_v2_en.srt"
    srt_path.write_text(
        "\n".join(f"{i}\n{fmt_srt(a)} --> {fmt_srt(b)}\n{t}\n" for i, a, b, t in srt_entries),
        encoding="utf-8",
    )
    print(f"\nDONE! Total v2 duration: {cursor:.2f}s ({cursor/60:.2f} min), QA warnings: {len(qa_warnings)}")
    if qa_warnings:
        for bid, fm, fmx in qa_warnings:
            print(f"  WARN {bid}: final_mean={fm:.1f} dB, final_max={fmx:.1f} dB")


if __name__ == "__main__":
    main()
