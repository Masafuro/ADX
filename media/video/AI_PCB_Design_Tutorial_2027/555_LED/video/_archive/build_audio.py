#!/usr/bin/env python3
"""Generate DEV English narration WAVs directly via OmniVoice Gradio API (/_clone_fn)."""

from __future__ import annotations

import json
import subprocess
import sys
import zipfile
from pathlib import Path

# Reuse OmniCast's proven GradioOmniVoiceClient
OMNICAST_SRC = Path("/home/ubuntu/AgentWorkspace/Dev/github/OmniCast/src")
if str(OMNICAST_SRC) not in sys.path:
    sys.path.insert(0, str(OMNICAST_SRC))

from omnicast.omnivoice import CloneSynthesisRequest, GradioOmniVoiceClient

VIDEO_DIR = Path(__file__).resolve().parent
SEGMENTS_PATH = VIDEO_DIR / "script_segments.json"
VOICE_ZIP = Path("/home/ubuntu/AgentWorkspace/Dev/github/ADX/memo/Omnivoice/DEV.omnicast-voice.zip")
OMNIVOICE_URL = "http://192.168.68.5:8000"

# Keep extracted reference voice outside the repo (scratch dir)
SCRATCH_REF_DIR = Path("/home/ubuntu/.gemini/antigravity/brain/ba98ec56-6079-4273-af62-37da4bccd209/scratch/dev_ref")
AUDIO_OUT = VIDEO_DIR / "build" / "audio"


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def fmt_srt_time(seconds: float) -> str:
    ms = int(round(max(0.0, seconds) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def split_caption_lines(text: str) -> list[str]:
    """Split a scene monologue into natural sentence-level subtitle cues."""
    import re
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", text.strip()) if p.strip()]
    return parts if parts else [text.strip()]


def extract_voice_profile() -> tuple[Path, dict]:
    SCRATCH_REF_DIR.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(VOICE_ZIP, "r") as zf:
        zf.extractall(SCRATCH_REF_DIR)
    profile = json.loads((SCRATCH_REF_DIR / "profile.json").read_text(encoding="utf-8"))
    ref_audio = SCRATCH_REF_DIR / profile.get("ref_audio", "ref_audio.wav")
    if not ref_audio.exists():
        raise FileNotFoundError(f"Missing ref_audio: {ref_audio}")
    return ref_audio, profile


def normalize_wav(raw_wav: Path, norm_wav: Path) -> None:
    """Trim leading/trailing dead silence slightly and normalize to 48kHz stereo -16 LUFS."""
    subprocess.check_call(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(raw_wav),
            "-af", (
                "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.06,"
                "areverse,"
                "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.10,"
                "areverse,"
                "loudnorm=I=-16:TP=-1.5:LRA=11,"
                "aformat=sample_rates=48000:channel_layouts=stereo"
            ),
            str(norm_wav),
        ]
    )


def main() -> None:
    AUDIO_OUT.mkdir(parents=True, exist_ok=True)
    segments = json.loads(SEGMENTS_PATH.read_text(encoding="utf-8"))
    ref_audio, profile = extract_voice_profile()
    print(f"Using voice profile: id={profile['id']} lang={profile['lang']} speed={profile.get('default_speed', 1.0)}")
    print(f"Connecting directly to OmniVoice: {OMNIVOICE_URL}")

    client = GradioOmniVoiceClient(OMNIVOICE_URL)

    # Generate sentence-by-sentence OR scene-by-scene:
    # Generating per-sentence makes subtitles frame-accurate AND avoids long-utterance drift in TTS!
    results = []
    srt_entries = []
    srt_idx = 1
    timeline_cursor = 0.0

    for seg in segments:
        sid = seg["id"]
        text = seg.get("text", "").strip()
        if not text:
            dur = float(seg["duration"])
            results.append({
                "id": sid,
                "duration": dur,
                "speech_duration": 0.0,
                "pause_before": 0.0,
                "pause_after": 0.0,
                "wav": None,
                "cues": [],
                "start": timeline_cursor,
                "end": timeline_cursor + dur,
            })
            timeline_cursor += dur
            continue

        pause_before = float(seg.get("pause_before", 0.25))
        pause_after = float(seg.get("pause_after", 0.55))
        inter_sentence_gap = 0.28

        sentences = split_caption_lines(text)
        cue_records = []
        sent_wavs = []
        local_t = pause_before

        print(f"\n[{sid}] {seg['title']} ({len(sentences)} sentences)")
        for i, sent in enumerate(sentences, start=1):
            raw_path = AUDIO_OUT / f"{sid}_{i:02d}_raw.wav"
            norm_path = AUDIO_OUT / f"{sid}_{i:02d}.wav"
            print(f"  -> Synthesizing {sid}_{i:02d}: {sent[:70]}{'...' if len(sent) > 70 else ''}")
            req = CloneSynthesisRequest(
                text=sent,
                ref_audio_path=ref_audio,
                ref_text=profile.get("ref_text", ""),
                instruct=profile.get("default_instruct", ""),
                lang=profile.get("lang", "English"),
                speed=float(profile.get("default_speed", 1.0)),
            )
            client.synthesize_clone(req, raw_path)
            normalize_wav(raw_path, norm_path)
            sdur = probe_duration(norm_path)
            print(f"     OK ({sdur:.2f}s)")

            cue_start = timeline_cursor + local_t
            cue_end = cue_start + sdur
            cue_records.append({
                "index": srt_idx,
                "text": sent,
                "local_start": round(local_t, 3),
                "local_end": round(local_t + sdur, 3),
                "abs_start": round(cue_start, 3),
                "abs_end": round(cue_end, 3),
                "duration": round(sdur, 3),
                "wav": str(norm_path.relative_to(VIDEO_DIR)),
            })
            srt_entries.append((srt_idx, cue_start, cue_end, sent))
            srt_idx += 1

            sent_wavs.append((norm_path, sdur))
            local_t += sdur + (inter_sentence_gap if i < len(sentences) else 0.0)

        # Assemble scene audio with pause_before, inter_sentence_gap, pause_after
        scene_wav = AUDIO_OUT / f"{sid}.wav"
        total_scene_dur = local_t + pause_after
        inputs = []
        filter_parts = []
        # Create silence buffers on the fly with anullsrc
        idx = 0
        mix_labels = []

        def add_silence(dur_s: float):
            nonlocal idx
            if dur_s <= 0.001:
                return
            inputs.extend(["-f", "lavfi", "-t", f"{dur_s:.3f}", "-i", "anullsrc=r=48000:cl=stereo"])
            mix_labels.append(f"[{idx}:a]")
            idx += 1

        add_silence(pause_before)
        for j, (wp, _) in enumerate(sent_wavs):
            inputs.extend(["-i", str(wp)])
            mix_labels.append(f"[{idx}:a]")
            idx += 1
            if j < len(sent_wavs) - 1:
                add_silence(inter_sentence_gap)
        add_silence(pause_after)

        concat_filter = "".join(mix_labels) + f"concat=n={len(mix_labels)}:v=0:a=1[aout]"
        subprocess.check_call(
            ["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", concat_filter, "-map", "[aout]", str(scene_wav)]
        )
        exact_dur = probe_duration(scene_wav)
        print(f"  => Scene {sid} total: {exact_dur:.2f}s -> {scene_wav.name}")

        results.append({
            "id": sid,
            "duration": round(exact_dur, 3),
            "speech_duration": round(sum(d for _, d in sent_wavs), 3),
            "pause_before": pause_before,
            "pause_after": pause_after,
            "wav": str(scene_wav.relative_to(VIDEO_DIR)),
            "cues": cue_records,
            "start": round(timeline_cursor, 3),
            "end": round(timeline_cursor + exact_dur, 3),
        })
        timeline_cursor += exact_dur

    dur_path = VIDEO_DIR / "build" / "durations.json"
    dur_path.write_text(json.dumps({
        "voice_id": profile["id"],
        "omnivoice_url": OMNIVOICE_URL,
        "total_duration": round(timeline_cursor, 3),
        "segments": results,
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    srt_path = VIDEO_DIR / "build" / "subtitles_en.srt"
    srt_lines = []
    for idx_num, st, en, txt in srt_entries:
        srt_lines.append(f"{idx_num}\n{fmt_srt_time(st)} --> {fmt_srt_time(en)}\n{txt}\n")
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

    print(f"\nDONE! Total video duration: {timeline_cursor:.2f}s ({timeline_cursor/60:.2f} min)")
    print(f"  durations.json : {dur_path}")
    print(f"  subtitles_en.srt: {srt_path}")


if __name__ == "__main__":
    main()
