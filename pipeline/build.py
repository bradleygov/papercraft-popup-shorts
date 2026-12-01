"""Assemble the Literally Japanese papercraft pop-up short.
reveal.mp4 (Flow frames-to-video) -> hold on finished still with slow push-in,
Japanese-style captions (washi cards + vermilion hanko seal), ElevenLabs VO + music."""
import subprocess, json, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
import os
D = os.environ.get("POPUP_DIR", os.path.join(os.path.dirname(__file__), "..", "work")) + os.sep
JP_B = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"     # brush-like serif for kanji
SANS = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
SANS_R = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
INK, WASHI, VERM = (28, 24, 22), (246, 238, 222), (205, 62, 40)

ROW = dict(id=785, kana="日進月歩", reading="にっしんげっぽ", romaji="Nisshin geppo",
           literal="Daily advance, monthly steps", meaning="Rapid, continual progress")
# VO placement (s) — durations measured from the ElevenLabs takes
VO = [("jp.mp3", 0.5), ("lit.mp3", 2.5), ("mean.mp3", 6.7), ("jp.mp3", 12.3)]
REVEAL_END, DUR = 8.0, 15.6


def font(p, s, idx=0):
    return ImageFont.truetype(p, s, index=idx)


def card(w, h, r=26):
    """Washi-paper card: cream with soft shadow and a thin vermilion inner rule."""
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((24, 28, w + 20, h + 24), r, fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((16, 16, w + 16, h + 16), r, fill=WASHI + (242,))
    d.rounded_rectangle((28, 28, w + 4, h + 4), r - 8, outline=VERM + (200,), width=3)
    return im


def hanko(text, s=112):
    """Square red seal with white characters (2x2 grid for 4-kanji idioms)."""
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, s - 1, s - 1), 12, fill=VERM + (255,))
    d.rounded_rectangle((7, 7, s - 8, s - 8), 8, outline=WASHI + (255,), width=3)
    f = font(JP_B, int(s * 0.36), 2)
    for i, ch in enumerate(text[:4]):          # read right column top-down first, like a real seal
        cx = s * (0.70 if i < 2 else 0.30); cy = s * (0.30 if i % 2 == 0 else 0.70)
        d.text((cx, cy), ch, font=f, fill=WASHI, anchor="mm")
    return im


def title_png(path):
    w, h = 900, 330
    im = card(w, h); d = ImageDraw.Draw(im)
    d.text((16 + w / 2, 16 + 120), ROW["kana"], font=font(JP_B, 150, 2), fill=INK, anchor="mm")
    d.text((16 + w / 2, 16 + 238), ROW["reading"] + "  ·  " + ROW["romaji"], font=font(SANS, 46, 2), fill=VERM, anchor="mm")
    im.save(path)


def line_png(path, tag, text):
    f = font(SANS, 64, 2); ft = font(SANS, 40, 2)
    tw = ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(text, font=f)
    w = int(min(980, max(620, tw + 90))); h = 190
    im = card(w, h); d = ImageDraw.Draw(im)
    # vermilion tab with the label, like a paper bookmark
    tl = d.textlength(tag, font=ft)
    d.rounded_rectangle((44, -2 + 16, 44 + tl + 44, 16 + 56), 12, fill=VERM)
    d.text((44 + 22, 16 + 27), tag, font=ft, fill=WASHI, anchor="lm")
    d.text((16 + w / 2, 16 + 122), text, font=f, fill=INK, anchor="mm")
    im.save(path)


def brand_png(path):
    im = Image.new("RGBA", (W, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    s = hanko(ROW["kana"], 120); im.alpha_composite(s, (W - 120 - 60, 10))
    d.text((60, 70), f"Literally Japanese #{ROW['id']}", font=font(SANS, 44, 2), fill=WASHI, anchor="lm",
           stroke_width=3, stroke_fill=(0, 0, 0))
    im.save(path)


def run(cmd):
    print(" ".join(cmd)[:200]); subprocess.run(cmd, check=True)


if __name__ == "__main__":
    title_png(D + "o_title.png")
    line_png(D + "o_lit.png", "Literally", ROW["literal"])
    line_png(D + "o_mean.png", "It means", ROW["meaning"])
    brand_png(D + "o_brand.png")

    # overlays: (png, x, y, t0, t1)
    ov = [("o_title.png", "(W-w)/2", 60, 0.3, 6.2),
          ("o_lit.png", "(W-w)/2", 1580, 2.6, 6.5),
          ("o_mean.png", "(W-w)/2", 1580, 6.8, 12.1),
          ("o_title.png", "(W-w)/2", 60, 12.2, DUR),
          ("o_brand.png", 0, 1750, 12.2, DUR)]
    hold = DUR - REVEAL_END + 0.5
    nfr = int(hold * 30)
    inputs = ["-i", D + "reveal.mp4", "-loop", "1", "-t", f"{hold}", "-i", D + "01_nisshin_last_v2.jpg"]
    for p, *_ in ov: inputs += ["-loop", "1", "-i", D + p]
    for f, _ in VO: inputs += ["-i", D + f]
    inputs += ["-i", D + "mus.mp3"]
    nov = len(ov); vo0 = 2 + nov; mus = vo0 + len(VO)

    fc = [f"[0:v]scale={W}:{H}:flags=lanczos,fps=30,trim=0:{REVEAL_END},setpts=PTS-STARTPTS,format=yuv420p[rv]",
          # slow push-in on the finished still (zoompan needs the frame count written out)
          f"[1:v]scale={W*2}:{H*2}:flags=lanczos,zoompan=z='1+0.06*on/{nfr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
          f":d={nfr}:s={W}x{H}:fps=30,format=yuv420p[hd]",
          f"[rv][hd]xfade=transition=fade:duration=0.5:offset={REVEAL_END-0.5}[bg]"]
    last = "bg"
    for i, (p, x, y, t0, t1) in enumerate(ov):
        fc.append(f"[{2+i}:v]format=rgba,fade=t=in:st={t0}:d=0.25:alpha=1,fade=t=out:st={t1-0.25}:d=0.25:alpha=1[o{i}]")
        fc.append(f"[{last}][o{i}]overlay=x={x}:y={y}:enable='between(t,{t0},{t1})':shortest=0[v{i}]")
        last = f"v{i}"
    fc.append(f"[{last}]trim=0:{DUR},setpts=PTS-STARTPTS[vout]")
    mix = []
    for j, (_, at) in enumerate(VO):
        ms = int(at * 1000)
        fc.append(f"[{vo0+j}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={ms}|{ms}[a{j}]"); mix.append(f"[a{j}]")
    fc.append(f"{''.join(mix)}amix=inputs={len(VO)}:normalize=0,volume=1.6,asplit=2[vo1][vo2]")
    fc.append(f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.45,atrim=0:{REVEAL_END}[rs]")
    fc.append(f"[{mus}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.42,atrim=0:{DUR},"
              f"afade=t=in:d=0.6,afade=t=out:st={DUR-1.6}:d=1.6[m]")
    fc.append("[m][vo1]sidechaincompress=threshold=0.03:ratio=6:release=400[md]")
    fc.append(f"[md][vo2][rs]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,atrim=0:{DUR}[aout]")
    out = D + "LJ785_Nisshin_geppo_popup.mp4"
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]",
         "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-r", "30",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", str(DUR), out])
    print(out)
