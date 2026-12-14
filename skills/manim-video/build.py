#!/usr/bin/env python3
"""manim-video pipeline: forced alignment -> karaoke ASS -> burn+mux -> QA sheets.

Usage:
  python3 build.py <silent_manim.mp4> <narracion.wav> <guion.json> <out.mp4> <workdir>

- Alignment: faster-whisper (small, word_timestamps) in ~/workspace/.venv-transcribe
  on the FINAL narration audio. Never estimate caption times from scene durations.
- Karaoke: chunk = max 6 words / pause >0.4s / sentence end; one ASS event per
  word, active word terracotta, rest ink, inside the caption pill band
  (y 1384-1576 of 1080x1920; Alignment 2, MarginV 380, margins 90).
- QA: contact sheet 3 frames/scene + sync sheet at 9 word boundaries, with the
  expected active word written to qa-sync.json. Inspect both before delivering.
"""
import json, re, subprocess, sys
from pathlib import Path

TERRA_ASS = "&H002F5FB4&"   # #B45F2F in ASS BGR
INK_ASS = "&H001E242B&"     # #2B241E

ALIGN_SNIPPET = r"""
import json, sys
import numpy as np
from faster_whisper import WhisperModel
# decode ourselves: this venv's PyAV rejects faster-whisper's decode_audio kwargs
audio = np.fromfile(sys.argv[1], dtype=np.float32)
model = WhisperModel("small", device="cpu", compute_type="int8")
segments, _ = model.transcribe(audio, language="es", word_timestamps=True)
words = [{"text": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)}
         for s in segments for w in (s.words or [])]
json.dump(words, open(sys.argv[2], "w"), ensure_ascii=False)
print(f"aligned words={len(words)}")
"""

def ts(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"

def main():
    silent, audio, guion_p, out, work = map(Path, sys.argv[1:6])
    work.mkdir(parents=True, exist_ok=True)
    guion = json.loads(guion_p.read_text(encoding="utf-8"))
    script_words = [w for e in guion["escenas"] for w in e["texto"].split()]

    # 1) forced alignment on final audio
    pcm = work / "narracion-16k.f32"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(audio),
                    "-ac", "1", "-ar", "16000", "-f", "f32le", str(pcm)], check=True)
    aligned_p = work / "aligned-words.json"
    if aligned_p.exists():  # delete aligned-words.json to re-align new audio
        print("reusing", aligned_p)
    else:
        subprocess.run([str(Path.home() / "workspace/.venv-transcribe/bin/python"),
                        "-c", ALIGN_SNIPPET, str(pcm), str(aligned_p)], check=True)
    aligned = json.loads(aligned_p.read_text())
    # token corrections before burning (digits split by whisper, brand word)
    fixed, i = [], 0
    while i < len(aligned):
        w = dict(aligned[i])
        if w["text"] == "cause": w["text"] = "cauce"
        m = re.match(r"^\.(\d+)(%\.,|%[.,]|%|,|\.)?$", aligned[i + 1]["text"]) if i + 1 < len(aligned) else None
        if m and w["text"].replace(",", "").isdigit():
            # 3 digits after a non-zero integer = thousands ("2 .431" -> 2,431); "0 .125" stays 0.125
            sep = "," if (len(m.group(1)) == 3 and "%" not in (m.group(2) or "")
                          and w["text"].lstrip("0") != "") else "."
            w["text"] = w["text"] + sep + m.group(1) + (m.group(2) or "")
            w["end"] = aligned[i + 1]["end"]; i += 1
        elif i + 1 < len(aligned) and aligned[i + 1]["text"] == "%":
            w["text"] += "%"; w["end"] = aligned[i + 1]["end"]; i += 1
        fixed.append(w); i += 1
    if fixed: fixed[0]["text"] = fixed[0]["text"].capitalize()
    aligned = fixed
    if len(aligned) == len(script_words):
        words = [{**a, "text": s} for a, s in zip(aligned, script_words)]
        mapping = f"1:1 ({len(words)} words, script text on whisper timestamps)"
    else:
        words = aligned
        mapping = (f"script={len(script_words)} spelled-number words vs "
                   f"{len(aligned)} caption tokens (digits merged/corrected); "
                   "caption text = corrected whisper, timestamps = forced alignment")
    # clamp scene-boundary words: whisper stretches the first word of a scene
    # back over the inter-scene pause; speech cannot start before its scene.
    timing_p = work.parent / "voz/timing.json"
    if timing_p.exists():
        timing = json.loads(timing_p.read_text())
        pos = 0
        for scene in timing["scenes"]:
            first = scene["text"].split()[0].strip(".,").lower()
            while pos < len(words) and not (
                    words[pos]["text"].strip(".,").lower() == first
                    and abs(words[pos]["start"] - scene["start"]) < 1.0):
                pos += 1
            if pos < len(words):
                words[pos]["start"] = max(words[pos]["start"], scene["start"] + 0.03)
                pos += 1
    print("alignment:", mapping)
    (work / "words.json").write_text(json.dumps(
        {"mapping": mapping, "words": words}, ensure_ascii=False, indent=1))

    # 2) chunks + per-word karaoke ASS
    chunks, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        if (len(cur) >= 6 or w["text"].endswith((".", "?", "!"))
                or nxt is None or nxt["start"] - w["end"] > 0.4):
            chunks.append(cur); cur = []
    events = []
    flat = [w for c in chunks for w in c]
    for chunk in chunks:
        for j, w in enumerate(chunk):
            gi = flat.index(w)
            end = flat[gi + 1]["start"] if gi + 1 < len(flat) else w["end"] + 0.25
            parts = []
            for k, cw in enumerate(chunk):
                color = TERRA_ASS if k == j else INK_ASS
                parts.append("{\\c" + color + "}" + cw["text"])
            events.append(f"Dialogue: 0,{ts(w['start'])},{ts(max(end, w['start'] + 0.05))},"
                          "Cinetico,,0,0,0,," + " ".join(parts))
    ass = ("[Script Info]\nTitle: manim-video captions\nScriptType: v4.00+\n"
           "PlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n[V4+ Styles]\n"
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
           "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, "
           "ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, "
           "MarginL, MarginR, MarginV, Encoding\n"
           f"Style: Cinetico,DejaVu Sans,54,{INK_ASS},{INK_ASS},&H00E7F3FA&,"
           "&H00000000,-1,0,0,0,100,100,0,0,1,6,0,2,90,90,380,1\n\n[Events]\n"
           "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, "
           "Effect, Text\n" + "\n".join(events) + "\n")
    (work / "captions.ass").write_text(ass, encoding="utf-8")

    # 3) burn captions + mux narration (pad audio to video length)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(silent), "-i", str(audio),
                    "-filter_complex",
                    f"[0:v]ass={work / 'captions.ass'}[v];[1:a]apad[a]",
                    "-map", "[v]", "-map", "[a]", "-shortest",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30",
                    "-c:a", "aac", "-b:a", "160k", str(out)], check=True)
    print("OK", out)

    # 4) QA sheets: 3 frames/scene + 9 sync word boundaries
    timing = json.loads((work.parent / "voz/timing.json").read_text()) \
        if (work.parent / "voz/timing.json").exists() else None
    qa = work / "qa"; qa.mkdir(exist_ok=True)
    def frame(t, name):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", str(out),
                        "-frames:v", "1", "-vf", "scale=270:480", str(qa / name)],
                       check=True)
    if timing:
        names = []
        for s in timing["scenes"]:
            for k, t in enumerate([s["start"] + 0.6,
                                   s["start"] + s["duration"] / 2,
                                   s["start"] + s["duration"] - 0.3]):
                n = f"scene-{s['id']}-{k}.png"; frame(t, n); names.append(n)
        try:
            from PIL import Image
            cols = 6; rows = (len(names) + cols - 1) // cols
            sheet = Image.new("RGB", (cols * 276, rows * 486), "white")
            for i, n in enumerate(names):
                sheet.paste(Image.open(qa / n), ((i % cols) * 276 + 3, (i // cols) * 486 + 3))
            sheet.save(qa / "contact-sheet.png")
        except ImportError:
            pass
    picks = [words[int(i * (len(words) - 1) / 8)] for i in range(9)]
    sync = []
    for i, w in enumerate(picks):
        frame(w["start"] + 0.05, f"sync-{i}.png")
        sync.append({"t": round(w["start"] + 0.05, 2), "expected_active": w["text"],
                     "frame": f"sync-{i}.png"})
    try:
        from PIL import Image
        sheet = Image.new("RGB", (3 * 276, 3 * 486), "white")
        for i in range(9):
            sheet.paste(Image.open(qa / f"sync-{i}.png"),
                        ((i % 3) * 276 + 3, (i // 3) * 486 + 3))
        sheet.save(qa / "sync-sheet.png")
    except ImportError:
        pass
    (qa / "qa-sync.json").write_text(json.dumps(
        {"alignment": mapping, "sync_checks": sync}, ensure_ascii=False, indent=1))
    print("QA sheets in", qa)

if __name__ == "__main__":
    main()
