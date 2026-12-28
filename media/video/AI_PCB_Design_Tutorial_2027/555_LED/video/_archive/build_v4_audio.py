#!/usr/bin/env python3
"""Generate v4 audio (DEV + ECHO) directly via OmniVoice with raw QA, auto-retry,
fixed-gain + alimiter normalization, final QA gate, and subtle POST/WORK transition chimes.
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
BEATS_PATH = VIDEO_DIR / "v4_beats.json"
BUILD_DIR = VIDEO_DIR / "build_v4"
AUDIO_OUT = BUILD_DIR / "audio"
OMNIVOICE_URL = "http://192.168.68.5:8000"

VOICE_ZIPS = {
    "DEV": Path("/home/ubuntu/AgentWorkspace/Dev/github/ADX/memo/Omnivoice/DEV.omnicast-voice.zip"),
    "ECHO": Path("/home/ubuntu/AgentWorkspace/Dev/github/ADX/memo/Omnivoice/ECHO.omnicast-voice.zip"),
}
SCRATCH_ROOT = Path("/home/ubuntu/.gemini/antigravity/brain/ba98ec56-6079-4273-af62-37da4bccd209/scratch/v4_refs")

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


def make_silence_wav(out_wav: Path, dur: float) -> None:
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
        str(out_wav),
    ])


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


def make_send_tick_wav(out_wav: Path, gain: float = 0.055) -> None:
    """Short subtle 0.12s confirmation tick for POST TO GEMINI beats."""
    expr = f"{gain}*sin(2*PI*880*t)*exp(-38*t)*between(t,0,0.12)"
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi", "-t", "0.140",
        "-i", f"aevalsrc='{expr}':s=48000:c=stereo",
        str(out_wav),
    ])


def normalize_fixed_gain(raw_wav: Path, out_wav: Path, lead: float = 0.16, tail: float = 0.30, prepend_tick: bool = False) -> tuple[float, float, float]:
    trimmed = out_wav.with_suffix(".trim.wav")
    body = out_wav.with_suffix(".body.wav")
    tick = AUDIO_OUT / "_post_tick.wav"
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

        if prepend_tick:
            if not tick.exists():
                make_send_tick_wav(tick)
            subprocess.check_call([
                "ffmpeg", "-y", "-v", "error",
                "-i", str(tick), "-i", str(body),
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
    attempts = 0
    for attempt in range(1, MAX_RETRIES + 1):
        attempts = attempt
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
    return best_stats[0], best_stats[1], attempts


def main() -> None:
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

        if btype == "artifact":
            dur = float(beat["duration"])
            wav_path = AUDIO_OUT / f"{bid}.wav"
            make_silence_wav(wav_path, dur)
            actual = probe_duration(wav_path)
            timeline.append({**beat, "start": round(cursor, 3), "end": round(cursor + actual, 3), "duration": round(actual, 3), "wav": str(wav_path.relative_to(VIDEO_DIR))})
            cursor += actual
            print(f"[{bid:<12}] ARTIFACT ({actual:.2f}s)")
            continue

        if btype == "work":
            dur = float(beat["duration"])
            wav_path = AUDIO_OUT / f"{bid}.wav"
            make_chime_wav(wav_path, (440.0, 587.33), dur, gain=0.04)
            actual = probe_duration(wav_path)
            timeline.append({**beat, "start": round(cursor, 3), "end": round(cursor + actual, 3), "duration": round(actual, 3), "wav": str(wav_path.relative_to(VIDEO_DIR))})
            cursor += actual
            print(f"[{bid:<12}] WORK ({actual:.2f}s)")
            continue

        speaker = beat["speaker"]
        role = beat.get("role", "")
        ref_audio, prof = voices[speaker]
        raw_wav = AUDIO_OUT / f"{bid}_raw.wav"
        norm_wav = AUDIO_OUT / f"{bid}.wav"

        req = CloneSynthesisRequest(
            text=beat["text"],
            ref_audio_path=ref_audio,
            ref_text=prof.get("ref_text", ""),
            instruct=prof.get("default_instruct", ""),
            lang="English",
            speed=1.02 if speaker == "ECHO" else 0.98 if role == "think" else 1.0,
        )
        raw_mean, raw_max, tries = synthesize_with_qa(client, req, raw_wav)
        tail = 0.42 if role in ("think", "result", "error") else 0.28
        lead = 0.12 if role == "post" else 0.18
        gain_db, final_mean, final_max = normalize_fixed_gain(raw_wav, norm_wav, lead=lead, tail=tail, prepend_tick=(role == "post"))
        dur = probe_duration(norm_wav)

        ok_final = (FINAL_MEAN_RANGE[0] <= final_mean <= FINAL_MEAN_RANGE[1]) and (FINAL_MAX_RANGE[0] <= final_max <= FINAL_MAX_RANGE[1])
        if not ok_final:
            qa_warnings.append((bid, final_mean, final_max))
        print(f"[{bid:<12}] {speaker:<4}/{role:<7} {dur:5.2f}s | tries={tries} | raw={raw_mean:5.1f}/{raw_max:5.1f} | final={final_mean:5.1f}/{final_max:5.1f} [{'OK' if ok_final else 'WARN'}]")

        lbl = f"DEV · {role.upper()}" if speaker == "DEV" else "Gemini"
        offset = 0.14 if role == "post" else 0.0
        srt_entries.append((srt_idx, cursor + lead + offset, cursor + dur - tail, f"[{lbl}] {beat['text']}"))
        srt_idx += 1

        timeline.append({
            **beat,
            "start": round(cursor, 3),
            "end": round(cursor + dur, 3),
            "duration": round(dur, 3),
            "wav": str(norm_wav.relative_to(VIDEO_DIR)),
            "audio_qa": {"raw_mean_db": raw_mean, "raw_max_db": raw_max, "gain_db": round(gain_db, 2), "final_mean_db": final_mean, "final_max_db": final_max, "retries": tries, "ok": ok_final},
        })
        cursor += dur

    (BUILD_DIR / "timeline_v4.json").write_text(json.dumps({
        "omnivoice_url": OMNIVOICE_URL,
        "normalization": "fixed_gain_alimiter",
        "total_duration": round(cursor, 3),
        "qa_warnings": qa_warnings,
        "beats": timeline,
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    (BUILD_DIR / "subtitles_v4_en.srt").write_text(
        "\n".join(f"{i}\n{fmt_srt(a)} --> {fmt_srt(b)}\n{t}\n" for i, a, b, t in srt_entries),
        encoding="utf-8",
    )
    print(f"\nDONE! Total v4 duration: {cursor:.2f}s ({cursor/60:.2f} min), QA warnings: {len(qa_warnings)}")


if __name__ == "__main__":
    main()
