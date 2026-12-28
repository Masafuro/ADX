#!/usr/bin/env python3
"""Build a podcast MP3 from an `episodes/*.md` script via OmniVoice + automated QA.

Usage:
  /home/ubuntu/AgentWorkspace/Dev/github/OmniCast/.venv/bin/python \
      podcast/scripts/build_episode_audio.py \
      podcast/contents/episodes/ep15_enig_cost_and_soul.md
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
OMNIVOICE_URL = "http://192.168.68.5:8000"
OMNICAST_SRC = Path("/home/ubuntu/AgentWorkspace/Dev/github/OmniCast/src")
DEFAULT_VOICE_ZIP = REPO_ROOT / "media" / "voice" / "DEV.omnicast-voice.zip"
DEFAULT_OUT_DIR = REPO_ROOT / "media" / "podcast" / "contents" / "mp3"

SR = 48000
MP3_BITRATE = "192k"
TARGET_MEAN_DB = -19.5
RAW_MIN_MEAN_DB = -30.0
RAW_MIN_MAX_DB = -14.0
FINAL_MIN_MEAN_DB = -23.5
FINAL_MAX_MEAN_DB = -16.0
FINAL_MIN_PEAK_DB = -8.0
FINAL_MAX_PEAK_DB = -0.5
MAX_RETRIES = 3
DEFAULT_GAP_S = 0.25
TAIL_SILENCE_S = 0.8


def parse_episode(script_path: Path) -> tuple[str, list[dict]]:
    """Return (episode_title, list of {'id', 'text', 'pause_before'})."""
    text = script_path.read_text(encoding="utf-8")
    title = script_path.stem
    for line in text.splitlines():
        if line.startswith("# ") and not line.startswith("# Off the Breadboard"):
            title = line[2:].strip()
            break

    items: list[dict] = []
    pending_pause = 0.0
    idx = 0
    for raw_line in text.splitlines():
        line = raw_line.strip()
        m_pause = re.match(r"^#\s*\[PAUSE\s+([0-9]+(?:\.[0-9]+)?)s\]", line, re.IGNORECASE)
        if m_pause:
            pending_pause += float(m_pause.group(1))
            continue
        if line.startswith("@DEV:"):
            spoken = line[len("@DEV:") :].strip()
            if not spoken:
                continue
            idx += 1
            items.append({
                "id": f"seg_{idx:02d}",
                "text": spoken,
                "pause_before": pending_pause,
            })
            pending_pause = 0.0

    if not items:
        raise ValueError(f"No @DEV: lines found in {script_path}")
    return title, items


def measure_volume(wav_or_mp3: Path) -> tuple[float, float]:
    proc = subprocess.run(
        ["ffmpeg", "-i", str(wav_or_mp3), "-af", "volumedetect", "-f", "null", "-"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
        check=True,
    )
    m_mean = re.search(r"mean_volume:\s*(-?[0-9.]+)\s*dB", proc.stderr)
    m_max = re.search(r"max_volume:\s*(-?[0-9.]+)\s*dB", proc.stderr)
    if not m_mean or not m_max:
        raise RuntimeError(f"Could not parse volumedetect output for {wav_or_mp3}")
    return float(m_mean.group(1)), float(m_max.group(1))


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def extract_voice(voice_zip: Path, dest_dir: Path) -> tuple[Path, dict]:
    dest_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(voice_zip, "r") as zf:
        zf.extractall(dest_dir)
    prof = json.loads((dest_dir / "profile.json").read_text(encoding="utf-8"))
    return dest_dir / prof.get("ref_audio", "ref_audio.wav"), prof


def make_silence(out_wav: Path, duration_s: float) -> None:
    subprocess.check_call([
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi",
        "-i", f"anullsrc=channel_layout=stereo:sample_rate={SR}",
        "-t", f"{duration_s:.3f}",
        "-c:a", "pcm_s16le",
        str(out_wav),
    ])


def normalize_fixed_gain(raw_wav: Path, out_wav: Path, lead: float = 0.08, tail: float = 0.16) -> tuple[float, float, float]:
    trimmed = out_wav.with_suffix(".trim.wav")
    try:
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error", "-i", str(raw_wav),
            "-af", (
                "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,"
                "areverse,"
                "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.09,"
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
        fm, fmx = measure_volume(out_wav)
        return gain_db, fm, fmx
    finally:
        trimmed.unlink(missing_ok=True)


def build_mp3(
    script_path: Path,
    out_mp3: Path,
    voice_zip: Path,
    omnivoice_url: str,
    speed: float,
    work_dir: Path | None,
) -> None:
    if str(OMNICAST_SRC) not in sys.path:
        sys.path.insert(0, str(OMNICAST_SRC))
    from omnicast.omnivoice import CloneSynthesisRequest, GradioOmniVoiceClient

    title, items = parse_episode(script_path)
    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    print(f"Episode : {title}")
    print(f"Segments: {len(items)} (@DEV blocks)")
    print(f"Words   : {sum(len(i['text'].split()) for i in items)}")
    print(f"Output  : {out_mp3}", flush=True)

    temp_ctx = tempfile.TemporaryDirectory(prefix="adx_podcast_") if work_dir is None else None
    base_dir = Path(temp_ctx.name) if temp_ctx is not None else work_dir
    assert base_dir is not None
    base_dir.mkdir(parents=True, exist_ok=True)

    ref_dir = base_dir / "voice_ref"
    segs_dir = base_dir / "segs"
    segs_dir.mkdir(parents=True, exist_ok=True)

    try:
        ref_audio, prof = extract_voice(voice_zip, ref_dir)
        client = GradioOmniVoiceClient(omnivoice_url)

        concat_entries: list[Path] = []
        lead_sil = segs_dir / "lead_silence.wav"
        make_silence(lead_sil, 0.35)
        concat_entries.append(lead_sil)

        qa_rows: list[dict] = []
        for idx, item in enumerate(items):
            sid = item["id"]
            if idx > 0:
                gap_s = item["pause_before"] if item["pause_before"] > 0 else DEFAULT_GAP_S
                gap_wav = segs_dir / f"{sid}_gap.wav"
                make_silence(gap_wav, gap_s)
                concat_entries.append(gap_wav)

            raw = segs_dir / f"{sid}_raw.wav"
            norm = segs_dir / f"{sid}.wav"

            if norm.exists() and raw.exists():
                rm, rmx = measure_volume(raw)
                fm, fmx = measure_volume(norm)
                dur = probe_duration(norm)
                tries = 0
                cache_tag = "CACHED "
            else:
                req = CloneSynthesisRequest(
                    text=item["text"],
                    ref_audio_path=ref_audio,
                    ref_text=prof.get("ref_text", ""),
                    instruct=prof.get("default_instruct", ""),
                    lang="English",
                    speed=speed,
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
                    rate = dur_raw / max(1, len(item["text"]))
                    if m > best_m:
                        best_m = m
                        rm, rmx = m, mx
                        tmp.replace(best_tmp)
                    else:
                        tmp.unlink(missing_ok=True)
                    if m >= RAW_MIN_MEAN_DB and mx >= RAW_MIN_MAX_DB and 0.03 <= rate <= 0.14:
                        break
                    print(
                        f"  [QA RETRY {attempt}/{MAX_RETRIES}] {sid} raw={m:.1f}/{mx:.1f} dB rate={rate:.3f}s/ch",
                        flush=True,
                    )
                best_tmp.replace(raw)
                _, fm, fmx = normalize_fixed_gain(raw, norm)
                dur = probe_duration(norm)
                cache_tag = ""

            ok = (FINAL_MIN_MEAN_DB <= fm <= FINAL_MAX_MEAN_DB) and (FINAL_MIN_PEAK_DB <= fmx <= FINAL_MAX_PEAK_DB)
            print(
                f"[{sid}] {cache_tag}dur={dur:5.2f}s | tries={tries} | "
                f"raw={rm:5.1f}/{rmx:5.1f} | norm={fm:5.1f}/{fmx:5.1f} [{'OK' if ok else 'NG'}]",
                flush=True,
            )
            qa_rows.append({
                "id": sid,
                "duration": round(dur, 3),
                "tries": tries,
                "raw_mean_db": rm,
                "raw_max_db": rmx,
                "norm_mean_db": fm,
                "norm_max_db": fmx,
                "ok": ok,
            })
            if not ok:
                raise RuntimeError(f"QA gate failed on {sid}: mean={fm:.1f} dB, max={fmx:.1f} dB")
            concat_entries.append(norm)

        tail_sil = segs_dir / "tail_silence.wav"
        make_silence(tail_sil, TAIL_SILENCE_S)
        concat_entries.append(tail_sil)

        list_file = base_dir / "concat.txt"
        list_file.write_text(
            "\n".join(f"file '{p.as_posix()}'" for p in concat_entries) + "\n",
            encoding="utf-8",
        )
        merged_wav = base_dir / "merged.wav"
        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error",
            "-f", "concat", "-safe", "0", "-i", str(list_file),
            "-c", "copy",
            str(merged_wav),
        ])

        subprocess.check_call([
            "ffmpeg", "-y", "-v", "error",
            "-i", str(merged_wav),
            "-codec:a", "libmp3lame",
            "-b:a", MP3_BITRATE,
            "-ar", str(SR),
            "-ac", "2",
            "-metadata", f"title={title}",
            "-metadata", "artist=Off the Breadboard",
            "-metadata", "album=Off the Breadboard",
            str(out_mp3),
        ])

        total_dur = probe_duration(out_mp3)
        mm, mmx = measure_volume(out_mp3)
        size_mb = out_mp3.stat().st_size / (1024 * 1024)
        print("-" * 60)
        print(f"DONE: {out_mp3}")
        print(f"Duration: {int(total_dur // 60)}:{total_dur % 60:05.2f} ({total_dur:.2f}s) | Size: {size_mb:.2f} MB")
        print(f"MP3 Level: mean={mm:.1f} dB | max={mmx:.1f} dB")
        if work_dir is not None:
            (base_dir / "tts_qa.json").write_text(
                json.dumps(qa_rows, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
    finally:
        shutil.rmtree(ref_dir, ignore_errors=True)
        if temp_ctx is not None:
            temp_ctx.cleanup()


def main() -> None:
    parser = argparse.ArgumentParser(description="Synthesize a podcast MP3 from an episode script.")
    parser.add_argument("script", type=Path, help="Path to episodes/epXX_*.md")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR, help="Output directory for MP3")
    parser.add_argument("--out", type=Path, default=None, help="Explicit output MP3 path")
    parser.add_argument("--voice-zip", type=Path, default=DEFAULT_VOICE_ZIP, help="OmniVoice voice zip")
    parser.add_argument("--url", default=OMNIVOICE_URL, help="OmniVoice Gradio URL")
    parser.add_argument("--speed", type=float, default=0.97, help="Speech speed multiplier")
    parser.add_argument("--work-dir", type=Path, default=None, help="Optional cache/work dir to keep raw WAVs")
    args = parser.parse_args()

    out_mp3 = args.out if args.out is not None else args.out_dir / f"{args.script.stem}.mp3"
    build_mp3(
        script_path=args.script.resolve(),
        out_mp3=out_mp3.resolve(),
        voice_zip=args.voice_zip.resolve(),
        omnivoice_url=args.url,
        speed=args.speed,
        work_dir=args.work_dir.resolve() if args.work_dir is not None else None,
    )


if __name__ == "__main__":
    main()
