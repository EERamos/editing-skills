#!/usr/bin/env python3
"""minimal-graphics: JSON spec -> vertical 1080x1920 MP4.
Steps rise one by one, a dot hops up them, an orbit draws around the dot
at the top, one quiet line of text (a second line swaps in at the end).
Clean-room implementation: PIL + ffmpeg only, no network, no downloads.
Usage: python3 render.py spec.json [output.mp4]
Variants: "cream" (Eduardo terracotta/cream, default) or "bw" (black/white).
"""
import json, math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FS = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

def font(p, s): return ImageFont.truetype(p, s)
def ease(t): return 1 - (1 - t) ** 3
def clamp01(x): return min(max(x, 0), 1)
def wrap(draw, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def render(spec, out):
    dur = float(spec.get("duration", 6))
    n = int(spec.get("steps", 7))
    variant = spec.get("variant", "cream")
    if variant == "bw":
        bg, ink, accent, dot = (12, 12, 12), (245, 245, 245), (245, 245, 245), (255, 255, 255)
        muted = (170, 170, 170)
    else:
        bg, ink, accent, dot = (250, 243, 231), (43, 36, 30), (180, 95, 47), (31, 122, 114)
        muted = (110, 96, 82)
    line1 = spec.get("text", ""); line2 = spec.get("text_end", "")
    labels = spec.get("step_labels", [])
    brand = spec.get("brand", "| Eduardo Ramos, CFA")
    disclaimer = spec.get("disclaimer", "")
    # staircase geometry: bottom-left to top-right
    x0, y0 = 150, 1520
    dx, dy = 760 / n, 820 / n
    tops = [(x0 + dx * (i + 1), y0 - dy * (i + 1)) for i in range(n)]

    frames = int(dur * FPS)
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", out],
        stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    for fi in range(frames):
        t = fi / max(frames - 1, 1)
        img = Image.new("RGB", (W, H), bg)
        d = ImageDraw.Draw(img, "RGBA")
        if variant == "cream":
            for x in range(0, W, 90):
                for y in (0, H - 45):
                    if ((x // 90) + (y // 45)) % 2 == 0:
                        d.rectangle([x, y, x + 90, y + 45], fill=(226, 205, 180))
        d.text((W - 70, 90), brand, font=font(FR, 34), fill=muted, anchor="ra")
        # quiet text: line1 fades in, swaps to line2 near the end
        show2 = line2 and t > 0.82
        txt = line2 if show2 else line1
        a = clamp01(t / 0.10) if not show2 else clamp01((t - 0.82) / 0.08)
        ty = 260
        for line in wrap(d, txt, font(FS, 72), 860):
            d.text((110, ty), line, font=font(FS, 72), fill=ink + (int(255 * a),))
            ty += 86
        # steps rise during 5%-60%, staggered
        for i in range(n):
            p = ease(clamp01((t - 0.05 - 0.55 * i / n) / 0.18))
            if p <= 0: continue
            sx, sy = x0 + dx * i, y0 - dy * i
            ex, ey = tops[i]
            # vertical riser then horizontal tread, drawn by progress
            rise = min(p * 2, 1); tread = clamp01(p * 2 - 1)
            d.line([sx, sy, sx, sy + (ey - sy) * rise], fill=ink, width=7)
            if tread > 0:
                d.line([sx, ey, sx + (ex - sx) * tread, ey], fill=ink, width=7)
            if labels and i < len(labels) and p >= 1:
                d.text((ex, ey + 22), str(labels[i]), font=font(FR, 34),
                       fill=muted, anchor="ma")
        # dot hops step to step during 15%-75% (parabolic hops)
        hp = clamp01((t - 0.15) / 0.60)
        seg = hp * n
        i = min(int(seg), n - 1); local = seg - i
        start = (x0, y0) if i == 0 else tops[i - 1]
        end = tops[i]
        if hp >= 1:
            cx, cy = tops[-1]
        else:
            cx = start[0] + (end[0] - start[0]) * local
            cy = start[1] + (end[1] - start[1]) * local - math.sin(local * math.pi) * 90
        r = 30
        d.ellipse([cx - r, cy - r - 34, cx + r, cy + r - 34], fill=dot,
                  outline=bg, width=6)
        # orbit draws around dot at top during 78%-95%
        op = clamp01((t - 0.78) / 0.17)
        if op > 0:
            cx, cy = tops[-1][0], tops[-1][1] - 34
            for k in range(int(160 * op)):
                ang = k / 160 * 2 * math.pi - math.pi / 2
                px = cx + math.cos(ang) * 120
                py = cy + math.sin(ang) * 52
                d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=accent)
            # small satellite at orbit tip
            ang = op * 2 * math.pi - math.pi / 2
            px = cx + math.cos(ang) * 120; py = cy + math.sin(ang) * 52
            d.ellipse([px - 16, py - 16, px + 16, py + 16], fill=accent,
                      outline=bg, width=4)
        if disclaimer:
            fy = H - 170
            for line in wrap(d, disclaimer, font(FR, 34), 860):
                d.text((110, fy), line, font=font(FR, 34), fill=muted); fy += 44
        proc.stdin.write(img.tobytes())
    proc.stdin.close(); proc.wait()
    if proc.returncode != 0:
        raise SystemExit(f"ffmpeg failed rc={proc.returncode}")
    print(f"OK {out} {dur}s {W}x{H}@{FPS} variant={variant}")

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1]))
    render(spec, sys.argv[2] if len(sys.argv) > 2 else "minimal.mp4")
