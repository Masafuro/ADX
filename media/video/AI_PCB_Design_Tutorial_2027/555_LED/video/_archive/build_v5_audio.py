#!/usr/bin/env python3
"""Generate 4-voice audio (MINA + HANK + DEV + ECHO) via OmniVoice with raw QA, auto-retry,
short-clip-safe fixed-gain normalization, and final QA gate.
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
BEATS_PATH = VIDEO_DIR / "v5_beats.json"
BUILD_DIR = VIDEO_DIR / "build_v5"
AUDIO_OUT = BUILD_DIR / "audio"
OMNIVOICE_URL = "http://192.168.68.5:8000"

VOICE_DIR = Path("/home/ubuntu/AgentWorkspace/Dev/github/ADX/memo/Omnivoice")
VOICE_ZIPS = {
    "MINA": VOICE_DIR / "MINA.omnicast-voice.zip",
    "HANK": VOICE_DIR / "HANK.omnicast-voice.zip",
    "DEV": VOICE_DIR / "DEV.omnicast-voice.zip",
    "ECHO": VOICE_DIR / "ECHO.omnicast-voice.zip",
}
SPEED_OVERRIDES = {"MINA": 0.96, "HANK": 0.98, "DEV": 1.0, "ECHO": 1.02}
SCRATCH_ROOT = Path("/home/ubuntu/.gemini/antigravity/brain/ba98ec56-6079-4273-af62-37da4bccd209/scratch/v5_refs")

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
    return dest / prof.get("ref_audio", "ref_audio.wav"), prof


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
    if not m or not mx:
        raise RuntimeError(f"volumedetect failed for {path}")
    return float(m.group(1)), float(mx.group(1))


def fmt_srt(seconds: float) -> str:
    ms = int(round(max(0.0, seconds) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def make_tick(out_wav: Path, freq: float = 780.0, gain: float = 0.05) -> None:
    expr = f"{gain}*sin(2*PI*{freq}*t)*exp(-34*t)*between(t,0,0.12)"
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi", "-t", "0.140",
        "-i", f"aevalsrc='{expr}':s=48000:c=stereo",
        str(out_wav),
    ])


def normalize_fixed_gain(raw_wav: Path, out_wav: Path, lead: float = 0.14, tail: float = 0.28, prefix_wav: Path | None = None) -> tuple[float, float, float]:
    trimmed = out_wav.with_suffix(".trim.wav")
    body = out_wav.with_suffix(".body.wav")
    try:
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error", "-i", str(raw_wav),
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
        gain_db = max(-6.0, min(14.0, TARGET_MEAN_DB - active_mean))
        if active_max + gain_db > 1.5:
            gain_db = 1.5 - active_max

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
        final_mean, final_max = measure_volume(body)
        if prefix_wav is not None:
            subprocess.check_call([
                "ffmpeg", "-y", "-v", "error",
                "-i", str(prefix_wav), "-i", str(body),
                "-filter_complex", "[0:a][1:a]concat=n=2:v=0:a=1[aout]",
                "-map", "[aout]", str(out_wav),
            ])
        else:
            body.replace(out_wav)
        return gain_db, final_mean, final_max
    finally:
        trimmed.unlink(missing_ok=True)
        body.unlink(missing_ok=True)


def synthesize_with_qa(client: GradioOmniVoiceClient, req: CloneSynthesisRequest, raw_wav: Path) -> tuple[float, float, int]:
    best_score = -999.0
    best_tmp = raw_wav.with_suffix(".best.wav")
    best_stats = (-99.0, -99.0)
    tries = 0
    for attempt in range(1, MAX_RETRIES + 1):
        tries = attempt
        tmp = raw_wav.with_suffix(f".try{attempt}.wav")
        client.synthesize_clone(req, tmp)
        m, mx = measure_volume(tmp)
        if m > best_score:
            best_score = m
            best_stats = (m, mx)
            tmp.replace(best_tmp)
        else:
            tmp.unlink(missing_ok=True)
        if m >= RAW_MIN_MEAN_DB and mx >= RAW_MIN_MAX_DB:
            break
        print(f"    [QA RETRY {attempt}/{MAX_RETRIES}] raw quiet ({m:.1f}/{mx:.1f} dB)")
    if best_tmp.exists():
        best_tmp.replace(raw_wav)
    return best_stats[0], best_stats[1], tries


def main() -> None:
    AUDIO_OUT.mkdir(parents=True, exist_ok=True)
    beats = json.loads(BEATS_PATH.read_text(encoding="utf-8"))
    voices = {spk: extract_voice(spk) for spk in VOICE_ZIPS}
    for spk, (_, prof) in voices.items():
        print(f"Voice [{spk:<4}]: profile_lang={prof.get('lang'):<8} -> forcing English (speed={SPEED_OVERRIDES[spk]})")

    client = GradioOmniVoiceClient(OMNIVOICE_URL)
    tick_move = AUDIO_OUT / "_tick_move.wav"
    tick_err = AUDIO_OUT / "_tick_err.wav"
    make_tick(tick_move, 880.0, 0.05)
    make_tick(tick_err, 320.0, 0.06)

    timeline = []
    srt_entries = []
    srt_idx = 1
    cursor = 0.0
    qa_warnings = []

    for beat in beats:
        bid = beat["id"]
        if beat["mode"] == "splash":
            dur = float(beat["duration"])
            timeline.append({**beat, "start": round(cursor, 3), "end": round(cursor + dur, 3), "duration": dur, "wav": None})
            cursor += dur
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
            speed=SPEED_OVERRIDES[speaker],
        )
        raw_mean, raw_max, tries = synthesize_with_qa(client, req, raw_wav)
        prefix = tick_err if beat["mode"] == "move_err" else (tick_move if beat["mode"] == "move_dev" else None)
        tail = 0.34 if beat["mode"] in ("booth", "board_img") else 0.25
        gain_db, final_mean, final_max = normalize_fixed_gain(raw_wav, norm_wav, lead=0.14, tail=tail, prefix_wav=prefix)
        dur = probe_duration(norm_wav)

        ok = (FINAL_MEAN_RANGE[0] <= final_mean <= FINAL_MEAN_RANGE[1]) and (FINAL_MAX_RANGE[0] <= final_max <= FINAL_MAX_RANGE[1])
        if not ok:
            qa_warnings.append((bid, final_mean, final_max))
        print(f"[{bid:<9}] {speaker:<4} {beat['mode']:<9} {dur:5.2f}s | tries={tries} | raw={raw_mean:5.1f}/{raw_max:5.1f} | final={final_mean:5.1f}/{final_max:5.1f} [{'OK' if ok else 'WARN'}]")

        name_lbl = "Gemini" if speaker == "ECHO" else speaker
        offset = 0.14 if prefix is not None else 0.0
        srt_entries.append((srt_idx, cursor + 0.14 + offset, cursor + dur - tail, f"[{name_lbl}] {beat['text']}"))
        srt_idx += 1

        timeline.append({
            **beat,
            "start": round(cursor, 3),
            "end": round(cursor + dur, 3),
            "duration": round(dur, 3),
            "wav": str(norm_wav.relative_to(VIDEO_DIR)),
            "audio_qa": {"raw_mean_db": raw_mean, "raw_max_db": raw_max, "gain_db": round(gain_db, 2), "final_mean_db": final_mean, "final_max_db": final_max, "retries": tries, "ok": ok},
        })
        cursor += dur

    (BUILD_DIR / "timeline_v5.json").write_text(json.dumps({
        "omnivoice_url": OMNIVOICE_URL,
        "voices": list(VOICE_ZIPS.keys()),
        "total_duration": round(cursor, 3),
        "qa_warnings": qa_warnings,
        "beats": timeline,
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    (BUILD_DIR / "subtitles_v5_en.srt").write_text(
        "\n".join(f"{i}\n{fmt_srt(a)} --> {fmt_srt(b)}\n{t}\n" for i, a, b, t in srt_entries),
        encoding="utf-8",
    )
    print(f"\nDONE! Total v5 duration: {cursor:.2f}s ({cursor/60:.2f} min), QA warnings: {len(qa_warnings)}")


if __name__ == "__main__":
    main()
