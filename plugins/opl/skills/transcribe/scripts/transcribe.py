#!/usr/bin/env python3
"""Local Whisper transcription, optional diarization and cross-checking.

Adapted from the user-supplied local-audio-transcription.zip.
"""

import argparse
import importlib.util
import json
import math
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
import venv
from pathlib import Path

SEGMENTATION = "https://huggingface.co/csukuangfj/sherpa-onnx-pyannote-segmentation-3-0/resolve/main/model.onnx"
EMBEDDING = "https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-recongition-models/3dspeaker_speech_eres2net_base_sv_zh-cn_3dspeaker_16k.onnx"


def log(message):
    print(message, flush=True, file=sys.stderr)


def get_args():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--language", default="auto", help="auto or ISO language code (e.g. en)")
    p.add_argument(
        "--model",
        choices=["tiny", "base", "small", "medium", "large-v3", "large-v3-turbo"],
        default="small",
    )
    p.add_argument(
        "--model-dir", type=Path, help="Use pre-downloaded primary CTranslate2 model directory"
    )
    p.add_argument("--cross-check", action="store_true", help="Run a second base/small pass")
    p.add_argument("--speakers", default="auto", help="auto, 0 (disabled), or known speaker count")
    p.add_argument("--device", default="cpu", choices=["cpu", "cuda"])
    p.add_argument("--compute-type", default=None)
    p.add_argument("--threads", type=int, default=max(1, min(8, os.cpu_count() or 4)))
    p.add_argument(
        "--cache",
        type=Path,
        default=Path(
            os.environ.get("LOCALAPPDATA")
            or os.environ.get("XDG_CACHE_HOME")
            or Path.home() / ".cache"
        )
        / "opl"
        / "transcribe",
    )
    p.add_argument("--offline", action="store_true", help="Do not install or download")
    p.add_argument("--no-bootstrap", action="store_true", help="Use current Python environment")
    return p.parse_args()


def available(module):
    return importlib.util.find_spec(module) is not None


def setup(args):
    if args.no_bootstrap:
        return
    env = args.cache / "venv"
    python = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if python.is_file() and Path(sys.executable).absolute() != python.absolute():
        raise SystemExit(
            subprocess.run(
                [str(python), str(Path(__file__).resolve()), *sys.argv[1:]], check=False
            ).returncode
        )

    missing_asr = not available("faster_whisper")
    missing_diarization = args.speakers != "0" and not available("sherpa_onnx")
    if not (missing_asr or missing_diarization) or args.offline:
        return
    if not python.exists():
        log("Creating isolated Python environment...")
        venv.EnvBuilder(with_pip=True).create(env)
        raise SystemExit(
            subprocess.run(
                [str(python), str(Path(__file__).resolve()), *sys.argv[1:]], check=False
            ).returncode
        )
    packages = (["faster-whisper>=1.2,<2"] if missing_asr else []) + (
        ["sherpa-onnx"] if missing_diarization else []
    )
    for package in packages:
        try:
            log("Installing " + package)
            subprocess.run([sys.executable, "-m", "pip", "install", package], check=True)
        except subprocess.CalledProcessError:
            if package.startswith("faster-whisper"):
                raise
            log("Optional speaker diarization installation failed; continuing.")
    # Re-launch to refresh site paths and loaded modules, and prevent installation loops.
    raise SystemExit(
        subprocess.run(
            [sys.executable, str(Path(__file__).resolve()), *sys.argv[1:], "--no-bootstrap"],
            check=False,
        ).returncode
    )


def download(url, target, offline):
    if target.is_file() and target.stat().st_size > 0:
        return target
    if offline:
        raise FileNotFoundError(f"Offline model file missing: {target}")
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_name(target.name + f".{os.getpid()}.part")
    for attempt in range(2):
        try:
            log(f"Downloading public model file {target.name}")
            req = urllib.request.Request(url, headers={"User-Agent": "opl-transcribe/1.0"})
            with urllib.request.urlopen(req, timeout=90) as response, temp.open("wb") as out:
                shutil.copyfileobj(response, out, 1024 * 1024)
            if temp.stat().st_size == 0:
                raise RuntimeError("Empty model download")
            temp.replace(target)
            return target
        except Exception:
            temp.unlink(missing_ok=True)
            if attempt:
                raise
            time.sleep(1)


def model_path(args, name):
    if name == args.model and args.model_dir:
        return args.model_dir
    # Faster-Whisper resolves model aliases to public HF repositories.
    from faster_whisper.utils import _MODELS

    alias = (
        name + ".en"
        if args.language == "en" and name in {"tiny", "base", "small", "medium"}
        else name
    )
    repo = _MODELS[alias]
    path = args.cache / "models" / alias
    for filename in ("config.json", "tokenizer.json", "model.bin"):
        download(
            f"https://huggingface.co/{repo}/resolve/main/{filename}", path / filename, args.offline
        )
    if not any((path / name).is_file() for name in ("vocabulary.txt", "vocabulary.json")):
        try:
            download(
                f"https://huggingface.co/{repo}/resolve/main/vocabulary.txt",
                path / "vocabulary.txt",
                args.offline,
            )
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            download(
                f"https://huggingface.co/{repo}/resolve/main/vocabulary.json",
                path / "vocabulary.json",
                args.offline,
            )
    return path


def decode(path):
    import numpy as np

    if shutil.which("ffmpeg"):
        result = subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-i",
                str(path),
                "-map",
                "0:a:0",
                "-f",
                "s16le",
                "-ac",
                "1",
                "-ar",
                "16000",
                "-",
            ],
            capture_output=True,
            check=False,
        )
        if result.returncode:
            message = result.stderr.decode("utf-8", errors="replace").strip()
            if "matches no streams" in message:
                raise ValueError("No audio stream found")
            raise ValueError(message)
        return np.frombuffer(result.stdout, dtype="<i2").astype(np.float32) / 32768
    import av

    chunks = []
    with av.open(str(path), mode="r") as container:
        if not container.streams.audio:
            raise ValueError("No audio stream found")
        stream = container.streams.audio[0]
        resampler = av.AudioResampler(format="s16", layout="mono", rate=16000)
        for frame in container.decode(stream):
            chunks.extend(f.to_ndarray().reshape(-1) for f in resampler.resample(frame))
        chunks.extend(f.to_ndarray().reshape(-1) for f in resampler.resample(None))
    if not chunks:
        raise ValueError("No audio decoded")
    return np.concatenate(chunks).astype(np.float32) / 32768


def recognize(args, audio, name):
    from faster_whisper import WhisperModel

    location = model_path(args, name)
    compute = args.compute_type or ("int8" if args.device == "cpu" else "float16")
    log(f"Transcribing with {name} ({args.device}, {compute})")
    model = WhisperModel(
        str(location),
        device=args.device,
        compute_type=compute,
        cpu_threads=args.threads,
        local_files_only=True,
    )
    stream, info = model.transcribe(
        audio,
        language=None if args.language == "auto" else args.language,
        beam_size=5,
        word_timestamps=True,
        condition_on_previous_text=False,
    )
    segments = []
    progress = args.out / (name + ".jsonl")
    with progress.open("w", encoding="utf-8") as out:
        for seg in stream:
            row = {
                "start": seg.start,
                "end": seg.end,
                "text": seg.text,
                "avg_logprob": seg.avg_logprob,
                "no_speech_prob": seg.no_speech_prob,
                "words": [
                    {"start": w.start, "end": w.end, "word": w.word, "probability": w.probability}
                    for w in (seg.words or [])
                ],
            }
            segments.append(row)
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
            out.flush()
            log(f"{name}: {seg.end:.1f}/{len(audio) / 16000:.1f}s")
    del model
    return {
        "model": name,
        "language": info.language,
        "language_probability": info.language_probability,
        "segments": segments,
    }


def diarize(args, audio):
    if args.speakers == "0":
        return [], None
    try:
        import sherpa_onnx as s

        folder = args.cache / "diarization"
        seg = download(SEGMENTATION, folder / "segmentation.onnx", args.offline)
        emb = download(EMBEDDING, folder / "embedding.onnx", args.offline)
        threads = min(args.threads, 4)
        cfg = s.OfflineSpeakerDiarizationConfig(
            segmentation=s.OfflineSpeakerSegmentationModelConfig(
                pyannote=s.OfflineSpeakerSegmentationPyannoteModelConfig(model=str(seg)),
                num_threads=threads,
            ),
            embedding=s.SpeakerEmbeddingExtractorConfig(model=str(emb), num_threads=threads),
            clustering=s.FastClusteringConfig(
                num_clusters=-1 if args.speakers == "auto" else int(args.speakers)
            ),
            min_duration_on=0.25,
            min_duration_off=0.4,
        )
        if not cfg.validate():
            raise ValueError("Invalid diarization configuration")
        log("Separating speakers locally (may take several minutes)...")
        result = s.OfflineSpeakerDiarization(cfg).process(audio)
        return [
            {"start": x.start, "end": x.end, "speaker": x.speaker}
            for x in result.sort_by_start_time()
        ], None
    except Exception as error:  # noqa: BLE001 - Preserve the transcript if optional models fail.
        log(f"Speaker diarization unavailable: {error}")
        return [], str(error)


def speaker_for(start, end, intervals):
    scores = {}
    for span in intervals:
        overlap = max(0, min(end, span["end"]) - max(start, span["start"]))
        if overlap:
            scores[span["speaker"]] = scores.get(span["speaker"], 0) + overlap
    ranks = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    if not ranks or (len(ranks) > 1 and ranks[1][1] > 0.65 * ranks[0][1]):
        return None
    return ranks[0][0] + 1


def word_text(word):
    text = word["word"]
    probability = word.get("probability")
    if probability is not None and probability < 0.5 and text.strip():
        lead = " " if text.startswith(" ") else ""
        return lead + "[" + text.strip() + "?]"
    return text


def has_timing(word):
    start, end = word.get("start"), word.get("end")
    if not all(isinstance(t, (int, float)) and math.isfinite(t) for t in (start, end)):
        return False
    return 0 <= start <= end


def annotated_words(segments, intervals):
    for seg in segments:
        words = seg.get("words") or []
        fallback = not words or not all(map(has_timing, words))
        if fallback:
            log(
                f"Missing or invalid word timing at {timestamp(seg['start'])}. "
                "Using one segment-level cue. Check speaker changes and alignment."
            )
            text = seg["text"]
            if words and "".join(w["word"] for w in words).strip() == text.strip():
                text = "".join(map(word_text, words))
            words = [{"start": seg["start"], "end": seg["end"], "word": text}]
        for w in words:
            start, end = w["start"], w["end"]
            speaker = speaker_for(start, end, intervals) if intervals else None
            yield {
                "start": start,
                "end": end,
                "speaker": speaker,
                "text": word_text(w),
                "fallback": fallback,
            }


def turns(words):
    rows = []
    for word in words:
        if (
            rows
            and rows[-1]["speaker"] == word["speaker"]
            and word["start"] - rows[-1]["end"] < 1
            and word["end"] - rows[-1]["start"] < 30
        ):
            rows[-1]["end"] = word["end"]
            rows[-1]["text"] += word["text"]
        else:
            rows.append({key: word[key] for key in ("start", "end", "speaker", "text")})
    return rows


def timestamp(t, srt=False):
    ms = round(max(0, t) * 1000)
    sec, milli = divmod(ms, 1000)
    hour, rem = divmod(sec, 3600)
    minute, sec = divmod(rem, 60)
    if srt:
        return f"{hour:02}:{minute:02}:{sec:02},{milli:03}"
    return f"{hour:02}:{minute:02}:{sec:02}" if hour else f"{minute:02}:{sec:02}"


def labeled_text(row, intervals):
    if row["speaker"]:
        return f"Speaker {row['speaker']}: {row['text'].strip()}"
    if intervals:
        return f"Speaker unclear: {row['text'].strip()}"
    return row["text"].strip()


LINE_LIMIT = 42
MAX_DURATION = 6
MAX_RATE = 20


def wrap_caption(text):
    text = " ".join(text.split())
    if len(text) <= LINE_LIMIT:
        return text
    breaks = [i for i, char in enumerate(text) if char == " "]
    if not breaks:
        return text
    split = min(breaks, key=lambda i: abs(len(text) - 2 * i - 1))
    return text[:split] + "\n" + text[split + 1:]


def caption_groups(words, intervals):
    cue = None
    for word in words:
        if not word["text"].strip():
            if cue:
                cue = {**cue, "text": cue["text"] + word["text"]}
            continue
        if cue:
            gap = word["start"] - cue["end"]
            combined = {
                **cue,
                "end": max(cue["end"], word["end"]),
                "text": cue["text"] + word["text"],
            }
            lines = wrap_caption(labeled_text(combined, intervals)).splitlines()
            ending = cue["text"].rstrip().removesuffix("?]")
            sentence_end = ending.endswith((".", "!", "?"))
            if (
                not cue["fallback"]
                and not word["fallback"]
                and cue["speaker"] == word["speaker"]
                and gap < 0.6
                and combined["end"] - cue["start"] <= MAX_DURATION
                and max(map(len, lines)) <= LINE_LIMIT
                and not (sentence_end and cue["end"] - cue["start"] >= 1)
            ):
                cue = combined
                continue
            yield cue
        cue = word
    if cue:
        yield cue


def subtitles(words, intervals):
    blocks = []
    previous_end = None
    for index, cue in enumerate(caption_groups(words, intervals), 1):
        start = round(cue["start"] * 1000)
        end = round(cue["end"] * 1000)
        duration = (end - start) / 1000
        content = wrap_caption(labeled_text(cue, intervals))
        issues = []
        if duration < 1 or duration > MAX_DURATION:
            issues.append(f"duration {duration:g}s")
        if duration > 0 and len(content) / duration > MAX_RATE:
            issues.append(f"reading speed {len(content) / duration:.1f} characters/s")
        if max(map(len, content.splitlines())) > LINE_LIMIT:
            issues.append(f"line exceeds {LINE_LIMIT} characters")
        if previous_end is not None:
            gap = start - previous_end
            if gap < 0:
                issues.append(f"overlap {abs(gap)}ms")
            elif 0 < gap < 100:
                issues.append(f"short gap {gap}ms")
        if issues:
            log(f"SRT cue {index} needs review: {', '.join(issues)}")
        previous_end = max(previous_end or 0, end)
        blocks.append(
            f"{index}\n{timestamp(cue['start'], True)} --> {timestamp(cue['end'], True)}\n{content}\n"
        )
    return "\n".join(blocks)


def main():
    args = get_args()
    if not args.input.is_file():
        raise SystemExit(f"Missing input: {args.input}")
    if args.speakers != "auto" and (not args.speakers.isdigit() or int(args.speakers) < 0):
        raise SystemExit("--speakers must be auto or a nonnegative integer")
    args.cache.mkdir(parents=True, exist_ok=True)
    args.out.mkdir(parents=True, exist_ok=True)
    setup(args)
    if not available("faster_whisper"):
        raise SystemExit(
            "Faster-Whisper is unavailable. Set up the environment before using --offline or --no-bootstrap."
        )
    try:
        audio = decode(args.input)
    except ValueError as error:
        raise SystemExit(f"Could not decode audio from {args.input}: {error}") from None
    if len(audio) == 0:
        raise SystemExit("No audio decoded")
    primary = recognize(args, audio, args.model)
    cross = None
    cross_error = None
    if args.cross_check:
        try:
            cross = recognize(args, audio, "base" if args.model != "base" else "small")
        except Exception as error:  # noqa: BLE001 - Preserve the primary pass if the second fails.
            cross_error = str(error)
            log(f"Cross-check unavailable: {error}")
    intervals, diarization_error = diarize(args, audio)
    words = list(annotated_words(primary["segments"], intervals))
    rows = turns(words)
    data = {
        "duration_seconds": len(audio) / 16000,
        "source": args.input.name,
        "primary": primary,
        "cross_check": cross,
        "cross_check_error": cross_error,
        "speaker_intervals": intervals,
        "diarization_error": diarization_error,
        "turns": rows,
    }
    (args.out / "transcript.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    note = "Automatic draft. Low-confidence tokens marked [?]; names and uncertain speech require review."
    if diarization_error:
        note += " Speaker diarization unavailable."
    md = [f"# {args.input.name}", f"Duration: {timestamp(len(audio) / 16000)}", note, ""]
    for row in rows:
        md.append(f"**[{timestamp(row['start'])}]** {labeled_text(row, intervals)}\n")
    (args.out / "transcript.md").write_text("\n".join(md), encoding="utf-8")
    (args.out / "transcript.srt").write_text(subtitles(words, intervals), encoding="utf-8")
    log(f"Completed: {args.out / 'transcript.json'}")


if __name__ == "__main__":
    main()
