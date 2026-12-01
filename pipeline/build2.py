"""Literally Japanese #785 日進月歩 — interactive papercraft pop-up short (v2).
Pop-up reveal -> 'guess the meaning' timer -> 4 story scenes with focal-point camera pushes
and labels that track the objects -> meaning -> comment CTA.  Images: Google Flow. Audio: ElevenLabs."""
import subprocess
from PIL import Image, ImageDraw
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B                      # reuse fonts, cards, hanko and colours from v1

W, H, FPS = 1080, 1920, 30
import os
D = os.environ.get("POPUP_DIR", os.path.join(os.path.dirname(__file__), "..", "work")) + os.sep
SC = D + "sc" + os.sep
SX, SY = W / 768, H / 1376             # still (768x1376) -> output coords
END = 32.6

# ---- scenes: (file, start, focal point in still px, end zoom) ---------------------------------
SCENES = [
    (D + "reveal.mp4",              0.0,  None,        None),
    (D + "01_nisshin_last_v2.jpg",  7.6,  (384, 700),  1.05),
    (SC + "n2.jpg",                 9.2,  (384, 909),  1.22),   # workshop, push in on the handcart
    (SC + "s2b.jpg",               12.1,  (400, 760),  1.12),   # staircase of months
    (SC + "n3.jpg",                18.3,  (486, 678),  1.20),   # bullet train
    (SC + "s4b.jpg",               21.7,  (400, 600),  1.10),   # craftsman waving at the top
    (D + "01_nisshin_last_v2.jpg", 27.0,  (384, 760),  1.06),   # back to the diorama
]
XF = 0.4

# ---- audio: (file, start) ---------------------------------------------------------------------
VO = [("jp.mp3", 0.4), ("lit.mp3", 2.4), ("guess.mp3", 6.3), ("steps.mp3", 9.5),
      ("bullet.mp3", 18.6), ("mean.mp3", 21.9), ("jp.mp3", 27.2), ("cta.mp3", 29.3)]


def scene_of(t):
    for i in range(len(SCENES) - 1, -1, -1):
        if t >= SCENES[i][1]: return i


def tracked(Q, i):
    """ffmpeg x/y expressions for a still point Q while scene i zooms about its focal point."""
    f, ts, P, z1 = SCENES[i]
    te = SCENES[i + 1][1] + XF if i + 1 < len(SCENES) else END
    z = f"(1+({z1}-1)*(t-{ts})/{te - ts})"
    px, py, qx, qy = P[0] * SX, P[1] * SY, Q[0] * SX, Q[1] * SY
    return f"{px:.1f}+({qx - px:.1f})*{z}", f"{py:.1f}+({qy - py:.1f})*{z}"


def callout(path, text):
    """Washi tag on a thin ink line, ending in a vermilion ring at the anchor (bottom centre)."""
    f = B.font(B.SANS, 44, 2)
    tw = int(ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(text, font=f)) + 56
    w, h = max(tw + 20, 120), 230
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = w // 2
    d.line((cx, 92, cx, h - 22), fill=B.INK + (230,), width=4)
    d.ellipse((cx - 16, h - 36, cx + 16, h - 4), outline=B.VERM + (255,), width=6)
    d.ellipse((cx - 5, h - 25, cx + 5, h - 15), fill=B.VERM + (255,))
    x0 = cx - tw // 2
    d.rounded_rectangle((x0 + 4, 10, x0 + tw + 4, 96), 16, fill=(0, 0, 0, 90))
    d.rounded_rectangle((x0, 4, x0 + tw, 90), 16, fill=B.WASHI + (250,), outline=B.VERM + (255,), width=4)
    d.text((cx, 47), text, font=f, fill=B.INK, anchor="mm")
    im.save(path); return w, h


def guess_card(path):
    w, h = 900, 250
    im = B.card(w, h); d = ImageDraw.Draw(im)
    d.text((16 + w / 2, 16 + 78), "Can you guess the meaning?", font=B.font(B.SANS, 58, 2), fill=B.INK, anchor="mm")
    d.text((16 + w / 2, 16 + 150), "Pause and comment your guess", font=B.font(B.SANS_R, 40, 2), fill=B.VERM, anchor="mm")
    d.rounded_rectangle((16 + 80, 16 + 196, 16 + w - 80, 16 + 222), 13, fill=(222, 210, 190, 255))  # timer track
    im.save(path)


def cta_card(path):
    w, h = 940, 200
    im = B.card(w, h); d = ImageDraw.Draw(im)
    d.rounded_rectangle((16 + 40, 16 + 40, 16 + 150, 16 + 150), 24, fill=B.VERM)            # paper speech bubble
    d.polygon([(16 + 70, 16 + 145), (16 + 60, 16 + 178), (16 + 100, 16 + 148)], fill=B.VERM)
    for k in range(3): d.ellipse((16 + 66 + k * 27, 16 + 88, 16 + 82 + k * 27, 16 + 104), fill=B.WASHI)
    d.text((16 + 175, 16 + 72), "Comment below:", font=B.font(B.SANS_R, 40, 2), fill=B.VERM, anchor="lm")
    d.text((16 + 175, 16 + 132), "What did you improve this month?", font=B.font(B.SANS, 42, 2), fill=B.INK, anchor="lm")
    im.save(path)


def run(cmd):
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    B.title_png(D + "o_title.png"); B.line_png(D + "o_lit.png", "Literally", B.ROW["literal"])
    B.line_png(D + "o_mean.png", "It means", B.ROW["meaning"]); B.brand_png(D + "o_brand.png")
    guess_card(D + "o_guess.png"); cta_card(D + "o_cta.png")
    labels = {}
    for k, txt in [("day1", "Day 1"), ("m1", "Month 1"), ("m2", "Month 2"), ("m3", "Month 3"),
                   ("now", "Month 12!"), ("hand", "Handcart"), ("you", "Every day, a bit better")]:
        labels[k] = callout(D + f"c_{k}.png", txt)

    # overlay plan: (png, x-expr, y-expr, t0, t1); callouts are anchored by their bottom-centre ring
    def at(key, Q, scene, t0, t1):
        w, h = labels[key]; xe, ye = tracked(Q, scene)
        return (f"c_{key}.png", f"({xe})-{w // 2}", f"({ye})-{h - 20}", t0, t1)
    OV = [("o_title.png", "(W-w)/2", "60", 0.3, 6.1),
          ("o_lit.png", "(W-w)/2", "1580", 2.5, 6.3),
          ("o_guess.png", "(W-w)/2", "1540", 6.4, 9.5),
          at("day1", (384, 909), 2, 9.7, 12.2),
          at("hand", (400, 1220), 3, 12.6, 18.4),
          at("m1", (240, 880), 3, 15.3, 18.4),
          at("m2", (350, 756), 3, 16.2, 18.4),
          at("m3", (550, 580), 3, 17.2, 18.4),
          at("now", (486, 678), 4, 19.2, 21.8),
          ("o_mean.png", "(W-w)/2", "1580", 22.1, 26.9),
          at("you", (400, 600), 5, 24.4, 26.9),
          ("o_title.png", "(W-w)/2", "60", 27.1, END),
          ("o_cta.png", "(W-w)/2", "1530", 29.2, END),
          ("o_brand.png", "0", "1760", 27.1, END)]

    # ---- inputs ----
    inp, fc = [], []
    starts = [s[1] for s in SCENES]
    for i, (f, ts, P, z1) in enumerate(SCENES):
        dur = (starts[i + 1] - ts + XF) if i + 1 < len(SCENES) else END - ts
        if f.endswith(".mp4"):
            inp += ["-i", f]
            fc.append(f"[{i}:v]scale={W}:{H}:flags=lanczos,fps={FPS},trim=0:{dur},setpts=PTS-STARTPTS,format=yuv420p,setsar=1[s{i}]")
        else:
            n = int(round(dur * FPS))
            inp += ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur}", "-i", f]
            px, py = P[0] * SX * 2, P[1] * SY * 2
            fc.append(f"[{i}:v]scale={W*2}:{H*2}:flags=lanczos,zoompan=z='1+({z1}-1)*on/{n}':"
                      f"x='{px:.1f}*(1-1/zoom)':y='{py:.1f}*(1-1/zoom)':d=1:s={W}x{H}:fps={FPS},"
                      f"trim=0:{dur},setpts=PTS-STARTPTS,format=yuv420p,setsar=1[s{i}]")
    last = "s0"
    for i in range(1, len(SCENES)):
        fc.append(f"[{last}][s{i}]xfade=transition=fade:duration={XF}:offset={starts[i]}[x{i}]"); last = f"x{i}"
    # guess timer: a vermilion bar filling the card's track over the pause
    base = len(SCENES)
    for j, (png, x, y, t0, t1) in enumerate(OV):
        inp += ["-loop", "1", "-i", D + png]
        fc.append(f"[{base+j}:v]format=rgba,fade=t=in:st={t0}:d=0.22:alpha=1,fade=t=out:st={t1-0.22}:d=0.22:alpha=1[o{j}]")
        fc.append(f"[{last}][o{j}]overlay=x='{x}':y='{y}':enable='between(t,{t0},{t1})':eval=frame[v{j}]"); last = f"v{j}"
    fc.append(f"color=c=0xCD3E28:s=740x26:r={FPS}:d={END},format=rgba,"
              f"geq=r=205:g=62:b=40:a='if(lt(X,(T-6.4)/3.1*W),255,0)'[bar]")
    fc.append(f"[{last}][bar]overlay=x=(1080-900)/2+16+80:y=1540+16+196:enable='between(t,6.5,9.3)'[gb]")
    last = "gb"
    fc.append(f"[{last}]trim=0:{END},setpts=PTS-STARTPTS[vout]")

    a0 = base + len(OV)
    for k, (f, at_) in enumerate(VO):
        inp += ["-i", D + f]; ms = int(at_ * 1000)
        fc.append(f"[{a0+k}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={ms}|{ms}[a{k}]")
    fc.append("".join(f"[a{k}]" for k in range(len(VO))) + f"amix=inputs={len(VO)}:normalize=0,volume=1.6,asplit=2[vo1][vo2]")
    inp += ["-i", D + "mus.mp3"]; mi = a0 + len(VO)
    fc.append(f"[{mi}:a]aformat=sample_rates=48000:channel_layouts=stereo,atempo={30.02/END:.4f},volume=0.42,"
              f"afade=t=in:d=0.6,afade=t=out:st={END-1.8}:d=1.8[m]")
    fc.append(f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.45,atrim=0:8[rs]")
    fc.append("[m][vo1]sidechaincompress=threshold=0.03:ratio=6:release=400[md]")
    fc.append(f"[md][vo2][rs]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,atrim=0:{END}[aout]")

    out = D + "LJ785_Nisshin_geppo_popup_v2.mp4"
    run(["ffmpeg", "-y", "-v", "error", *inp, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]",
         "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(FPS),
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", str(END), out])
    print(out)
