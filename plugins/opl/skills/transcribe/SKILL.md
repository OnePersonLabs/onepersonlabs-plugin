---
name: transcribe
description: Transcribe speech locally from audio files and video files, including uploaded recordings, voice memos, meetings, interviews, podcasts and lectures. Use for speech-to-text, what was said in a recording, timestamped dialogue, speaker labels, captions or subtitles from spoken audio. Supports MP3, WAV, M4A, FLAC, OGG, MP4, MOV, MKV and WebM.
---

# Transcribe

Use the bundled `scripts/transcribe.py` to run Faster-Whisper locally. Keep the
recording on the machine. The first run can download Python packages and public
model weights. For an offline request, use `--offline` from the first run.

## Run

1. Resolve the uploaded or local file path. Use the existing workspace copy
   when available. Choose a fresh output directory for each recording.
2. Run the script with Python 3.12. Resolve the script path relative to this
   skill. Pass the audio or video file directly. The script decodes the first
   audio stream with FFmpeg or PyAV to mono 16 kHz audio.
3. Use `--language en` for known English speech. Leave the default `auto`
   for language detection. Use `--speakers auto` for conversations, a known
   count such as `--speakers 2`, or `--speakers 0` for a single speaker.
4. Use `--cross-check` for unclear speech or important verbatim transcripts.
   Compare the primary result with a second pass using the base model, or
   the small model when the primary model is base.
5. For long recordings, report progress from the script and keep the job
   running until the full transcript is ready.

```bash
python /path/to/transcribe/scripts/transcribe.py "voice memo.m4a" --out "memo output" --speakers 0
python /path/to/transcribe/scripts/transcribe.py "interview.mp4" --out "interview output" --language en --speakers 2 --cross-check
```

Use `uv run --python 3.12 python` in place of `python` if the default interpreter
is incompatible. The script creates a private environment when needed and
reuses it with the cached weights. Use `--help` for options. If offline resources
are missing, identify what is missing and use a suitable local installation
if available. Keep transcription local unless the user explicitly requests
an external provider.

The default is CPU INT8. Use `--device cuda --compute-type float16` with
compatible CTranslate2 GPU libraries. Retry on CPU if GPU initialization fails.

## Review and deliver

- Check `transcript.json` for segments, word timestamps, probabilities, speaker
  intervals, errors and the optional second pass. Review the draft in
  `transcript.md` and the captions in `transcript.srt`.
- For subtitles, check the SRT cues against the recording. The script groups
  timed words into shorter cues at speaker changes, pauses and length limits.
  If word timing is missing or invalid, it uses one cue for the whole segment.
  Report this limitation and check for speaker changes within that segment.
- Review warnings on standard error. The script flags cues outside 1–6 seconds,
  above 20 characters per second or over 42 characters per line. It also flags
  overlaps and positive gaps under 100 ms between separate cues. Use the delivery
  requirements if they differ. Check that viewers can read each cue in time,
  especially during fast speech. Preserve the spoken text and use measured
  timing for any corrections.
- Treat word probabilities as hints. Correct clear recognition errors and
  mark uncertain words as `[word?]` and unrecoverable speech as `[inaudible]`.
  Preserve fillers, false starts and repetitions for verbatim requests.
- Use numbered speaker labels. Local diarization estimates turns. Use names
  only when the context supports them and flag inferred identities. Report
  missing speaker labels, overlapping speech, gaps and approximate timestamps.
- Merge adjacent passages by the same speaker where useful. Deliver the full
  transcript or requested files. If the video has no audio, report that directly.
