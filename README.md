# Papercraft Pop-Up Shorts

Turn a phrase into a 30-second vertical short where a **paper pop-up book unfolds** into a handmade diorama, then walks the viewer through the story in illustrated scenes.

Built for the *Literally Japanese* series: each short teaches one Japanese idiom, first its literal word-by-word meaning and then what it really means.

<p align="center">
  <img src="samples/785-nisshin-geppo/preview.gif" width="240" alt="Pop-up book unfolding into a papercraft Mount Fuji diorama">
</p>

**Sample:** [`samples/785-nisshin-geppo/nisshin-geppo-popup.mp4`](samples/785-nisshin-geppo/nisshin-geppo-popup.mp4). 日進月歩 *Nisshin geppo*, which literally means "daily advance, monthly steps" and in practice means *rapid, continual progress*.

![Storyboard: flat page → finished diorama → workshop → staircase of months → bullet train → finale](samples/785-nisshin-geppo/storyboard.jpg)

---

## How a short is structured (32.6 s)

| Time | Beat | On screen |
|---|---|---|
| 0–6 s | **Hook + phrase** | Flat page folds up into the diorama. Title card 日進月歩 · にっしんげっぽ · Nisshin geppo, then a *Literally* card |
| 6–9.5 s | **Interactive pause** | "Can you guess the meaning?" card with a filling timer bar |
| 9–12 s | **Scene 1** | Craftsman building a handcart. The camera pushes in on the cart, with a **Day 1** label |
| 12–18 s | **Scene 2** | Staircase of months. Labels **Handcart → Month 1 → 2 → 3** pop up in time with the voiceover and track the objects as the camera moves |
| 18–22 s | **Scene 3** | Bullet train racing past Fuji, labelled **Month 12!** |
| 22–27 s | **Meaning** | "It means: Rapid, continual progress" while the craftsman waves from the top |
| 27–32.6 s | **CTA** | Back to the diorama, with a comment prompt and a hanko seal |

## Pipeline

```
 phrase row ─▶ 1. PROMPTS ─▶ 2. IMAGES (Google Flow) ─▶ 3. REVEAL (Google Flow) ─▶ 4. AUDIO (ElevenLabs) ─▶ 5. EDIT (ffmpeg + Pillow)
              finished,     finished frame              Frames-to-Video          voice lines + music        camera pushes, tracked
              flat, scenes  flat = edit of finished     flat ▶ finished, 8 s     ducked under the voice     labels, cards, -14 LUFS
```

1. **Prompts.** One shared style block plus one prompt each for the finished diorama, the flat "before" frame and the story scenes. The full set for the sample is in [`prompts/785-nisshin-geppo.json`](prompts/785-nisshin-geppo.json).
2. **Images (Google Flow, Nano Banana 2.1).**
   - Generate the **finished** frame first.
   - Make the **flat** frame by *editing* the finished one (attach it as Image 1), so the camera, sky and book match exactly. This is what stops the reveal from morphing.
   - Generate the story scenes with the finished frame, or the first character shot, as a reference so the character stays on model.
3. **Reveal (Google Flow, Video › Frames).** Omni 1.2 Flash, 9:16, 8 s, Start = flat, End = finished. The motion prompt names the order in which the layers rise.
4. **Audio (ElevenLabs).** `eleven_v4` voices: one Japanese voice for the reading (written in **hiragana** so it can't be misread) and one English voice for the narration. Plus a 30 s `eleven_music_v2_5` koto/shakuhachi bed.
5. **Edit:** [`pipeline/build2.py`](pipeline/build2.py).
   - **Camera:** each still gets a `zoompan` push about a focal point, and the scenes cross-fade.
   - **Labels:** callout positions are worked out from the same zoom, so each label stays pinned to its object.
   - **Cards:** washi-paper caption cards and the 4-kanji hanko seal are drawn with Pillow ([`pipeline/build.py`](pipeline/build.py)).
   - **Audio:** the music is side-chain ducked under the voice, then the mix is normalised to −14 LUFS.

## Run it

Requirements: Python 3.10+, `ffmpeg` (with `zoompan`, `xfade`, `sidechaincompress`, `loudnorm`), `pip install pillow`, and the Noto Sans/Serif CJK fonts (`fonts-noto-cjk`).

```
work/
  reveal.mp4                  # Flow frames-to-video output
  01_nisshin_last_v2.jpg      # finished frame (768x1376)
  sc/n2.jpg  sc/s2b.jpg  sc/n3.jpg  sc/s4b.jpg   # workshop, staircase, bullet train, finale
  jp.mp3 lit.mp3 guess.mp3 steps.mp3 bullet.mp3 mean.mp3 cta.mp3 mus.mp3
```

```bash
POPUP_DIR=./work python3 pipeline/build2.py   # -> work/LJ785_Nisshin_geppo_popup_v2.mp4
```

To make a new phrase:
- edit `ROW` in `build.py`;
- in `build2.py`, set the scene list (`SCENES`: file, start time, focal point, end zoom), the label anchor points in still-pixel coordinates (`OV`), and the voice start times (`VO`).

## Lessons learned

- **Never let the sun have rays.** Image models like to turn a red sun with radiating stripes into the Rising Sun flag, which is controversial in Korea and China. Say *"plain round vermilion sun disc, no rays, no stripes"*.
- **Make the flat frame by editing, not by generating.** If the image model just recolours the scene and leaves it standing, describe the frame as the *BEFORE state of a pop-up book* and list every element that must lie flat.
- **Story scenes can collapse back to the reference.** If a scene comes back as a near-copy of the finished diorama, ask for an explicit *close-up / low angle* and reference the character shot instead.
- **Labels pinned to objects** come cheap if the push-in zooms about a focal point *P*: a point *Q* in the still appears on screen at `P + (Q − P) · zoom`.

## Credits and licence

- **Code** (`pipeline/`): [MIT](LICENSE).
- **Sample media** (`samples/`): the images and reveal were generated with Google Flow, and the voices and music with ElevenLabs, by the repository owner. They are included only as a demonstration and are **not** covered by the MIT licence. Please don't reuse them as-is.
