#!/usr/bin/env python3
"""animation-graph: JSON spec -> vertical 1080x1920 MP4.
Line(s) draw themselves with a dot at the tip; a big counter counts up
with the main series. Clean-room implementation: PIL + ffmpeg only,
no network, no downloads, no third-party code.
Usage: python3 render.py spec.json [output.mp4]
"""
import json, math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
CREAM = (250, 243, 231); INK = (43, 36, 30)
TERRA = (180, 95, 47); TEAL = (31, 122, 114); GOLD = (201, 152, 46)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FS = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

def font(path, size): return ImageFont.truetype(path, size)
def hexcol(s, default):
    if not s: return default
    s = s.lstrip("#"); return tuple(int(s[i:i+2], 16) for i in (0, 2, 4))
def ease(t): return 1 - (1 - t) ** 3
def wrap(draw, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def interp(points, frac):
    """points: list of y-values evenly spaced in x. Return partial polyline + tip value."""
    n = len(points)
    pos = frac * (n - 1)
    i = min(int(pos), n - 2); local = pos - i
    tip = points[i] + (points[i+1] - points[i]) * local
    return points[:i+1] + [tip], tip

def render(spec, out):
    dur = float(spec.get("duration", 6))
    series = spec["series"]
    log = bool(spec.get("log_scale", False))
    title = spec.get("title", ""); subtitle = spec.get("subtitle", "")
    disclaimer = spec.get("disclaimer", "Análisis, no recomendación de inversión")
    brand = spec.get("brand", "| Eduardo Ramos, CFA")
    unit = spec.get("unit", "×"); decimals = int(spec.get("decimals", 2))
    palette = [TERRA, TEAL, GOLD]
    for i, s in enumerate(series):
        s["_color"] = hexcol(s.get("color"), palette[i % len(palette)])
        s["_pts"] = [float(v) for v in s["points"]]
    allv = [v for s in series for v in s["_pts"]]
    lo, hi = min(allv), max(allv)
    if log:
        lo, hi = math.log10(max(lo, 1e-9)), math.log10(hi)
    pad = (hi - lo) * 0.08 or 1
    lo -= pad; hi += pad
    def ymap(v):
        t = (math.log10(max(v, 1e-9)) if log else v)
        return 1480 - (t - lo) / (hi - lo) * 760
    X0, X1 = 110, 970
    def xmap(frac): return X0 + frac * (X1 - X0)

    frames = int(dur * FPS)
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", out],
        stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    for fi in range(frames):
        t = fi / max(frames - 1, 1)
        # timeline: 0-8% intro, 8-78% draw, 78-100% hold/end card labels
        draw_frac = ease(min(max((t - 0.08) / 0.70, 0), 1))
        img = Image.new("RGB", (W, H), CREAM)
        d = ImageDraw.Draw(img, "RGBA")
        # checker border hint (Eduardo identity)
        for x in range(0, W, 90):
            for y in (0, H - 45):
                if ((x // 90) + (y // 45)) % 2 == 0:
                    d.rectangle([x, y, x + 90, y + 45], fill=(226, 205, 180))
        d.text((W - 70, 90), brand, font=font(FR, 34), fill=INK, anchor="ra")
        # title
        ty = 190
        for line in wrap(d, title, font(FS, 74), 880):
            d.text((100, ty), line, font=font(FS, 74), fill=INK); ty += 88
        if subtitle:
            for line in wrap(d, subtitle, font(FR, 40), 880):
                d.text((100, ty + 6), line, font=font(FR, 40), fill=(110, 96, 82)); ty += 50
        # counter (main series tip)
        main = series[0]
        _, tip = interp(main["_pts"], draw_frac)
        d.text((100, 520), f"{tip:,.{decimals}f}{unit}", font=font(FB, 150), fill=main["_color"])
        d.text((104, 690), main.get("name", ""), font=font(FR, 42), fill=INK)
        # axes + gridlines
        for gy in range(720, 1500, 190):
            d.line([X0, gy, X1, gy], fill=(220, 208, 190), width=2)
        d.line([X0, 720, X0, 1480], fill=(180, 165, 145), width=3)
        d.line([X0, 1480, X1, 1480], fill=(180, 165, 145), width=3)
        # series lines (draw secondary first, main last)
        for s in reversed(series):
            pts, stip = interp(s["_pts"], draw_frac)
            n = len(s["_pts"])
            xy = [(xmap(i / (n - 1)), ymap(v)) for i, v in enumerate(pts[:-1])]
            xy.append((xmap(draw_frac), ymap(stip)))
            if len(xy) > 1:
                d.line(xy, fill=s["_color"], width=10 if s is main else 7, joint="curve")
            ex, ey = xy[-1]
            d.ellipse([ex - 16, ey - 16, ex + 16, ey + 16], fill=s["_color"],
                      outline=CREAM, width=5)
        if t > 0.80:  # end labels: right-aligned legend stack, staggered
            a = min((t - 0.80) / 0.12, 1)
            ordered = sorted(series, key=lambda s: ymap(s["_pts"][-1]))
            last_y = -999
            for s in ordered:
                ly = max(ymap(s["_pts"][-1]) - 26, last_y + 54)
                last_y = ly
                lab = f"{s.get('name','')}  {s['_pts'][-1]:,.{decimals}f}{unit}"
                tw = d.textlength(lab, font=font(FB, 40))
                d.rounded_rectangle([X1 - 20 - tw, ly - 6, X1 - 2, ly + 50], 12,
                                    fill=CREAM + (int(225 * a),))
                d.text((X1 - 8, ly), lab, font=font(FB, 40), anchor="ra",
                       fill=s["_color"] + (int(255 * a),))
        # x labels
        xl = spec.get("x_labels", [])
        if len(xl) >= 2:
            d.text((X0, 1510), str(xl[0]), font=font(FR, 36), fill=(110, 96, 82))
            d.text((X1, 1510), str(xl[-1]), font=font(FR, 36), fill=(110, 96, 82), anchor="ra")
        # footer
        d.text((100, H - 170), spec.get("source", ""), font=font(FR, 34), fill=(110, 96, 82))
        d.text((100, H - 120), disclaimer, font=font(FR, 34), fill=(140, 60, 40))
        proc.stdin.write(img.tobytes())
    proc.stdin.close(); proc.wait()
    if proc.returncode != 0:
        raise SystemExit(f"ffmpeg failed rc={proc.returncode}")
    print(f"OK {out} {dur}s {W}x{H}@{FPS}")

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1]))
    render(spec, sys.argv[2] if len(sys.argv) > 2 else "graph.mp4")
