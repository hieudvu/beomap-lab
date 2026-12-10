---
name: blender-camera-to-ai-video
description: Use when you want an AI video model (HappyWan, Seedance 2.5, MAGI-2, MiniMax H3 or similar) to follow a camera move you planned in Blender: building the previs camera by script, preparing the look stills and character sheets, writing a reference manifest where every reference has one job and one "never", writing a second-by-second prompt, picking the model, or fixing a take that copied the blocky previs look, ignored the pictures or broke at the joins.
---

# Blender camera to AI video

## Overview
Plan one camera move in Blender, then hand it to an AI video model as a **video reference**. The model keeps your
camera and timing and paints its own world over it. This is the exact setup from one test: a 20 s, one-take ski
run, built as a Python script by Claude Code (no keyframes set by hand). The same previs went to four models:
MAGI-2 (Higgsfield), MiniMax H3 (open weights), Seedance 2.5 (Dreamina) and HappyWan (Dreamina).

The recipe that worked, in three parts:
1. **Paint the look as stills first.** In the test, Codex painted three looks and one was kept.
2. **Attach 15 references, each with ONE job and a "never" clause.** For example, the previs gives camera and
   timing, never the look; the sheets give face and gear, never their white backgrounds.
3. **Write one long prompt, second by second, like a shot list.**

The making-of video: https://youtu.be/kSl93K2fS8A

## The three rules
1. **A video reference gives the camera, and it beats every picture you add.** (Learned from MAGI-2.)
2. **Give every reference one job, and say what it must never do.** (Learned from Seedance.)
3. **If you chain clips, lock the first frame. And write every prompt second by second.** (Learned from H3.)

## Which model for what

| You want | Use | What the test showed |
|---|---|---|
| Faithful to your previs | **Seedance 2.5** (Dreamina) | Follows the previs camera closely, sharp at 720p, and reads the 360 spin better than HappyWan. But the hockey stop sank into the snow pillows, exactly like the previs. |
| Wow, for less | **HappyWan** (Dreamina) | Holds the camera too, and was the author's winner. Better snow and spray, real trees, a full background, a wave of powder on the stop, better sound. Quoted 1,560 credits at 720p vs Seedance's 3,400 list price, about 2.2 times cheaper. Catches: a long wait (about 30 min), and it added a man's voice cheering that the prompt did not ask for. |
| Open weights | **MiniMax H3** (your own GPU) | Best slow motion of the test, on the jump. But it makes about 5 s per gen, so 20 s took 4 chained clips, and the joins broke. Setup: [`../h3-colab`](../h3-colab/SKILL.md). |
| (not recommended for this) | MAGI-2 (Higgsfield) | Followed the camera perfectly, but painted straight over the blocks (cone trees stayed cones). It ignored every picture, even in a re-run with all the sheets. With pictures only and no previs, its painting was beautiful. |

## Step 1: the previs camera, built by script
Script and numbers: [`blender/build_oner20.py`](blender/build_oner20.py), [`blender/camera.md`](blender/camera.md).

- **Let an agent write the whole scene as one Python script:** terrain, a blocky articulated mannequin, simple
  props (cone trees, a box hut, snow-ball pillows), the subject's path and one camera. Every frame is baked from
  code, so you can change one number and re-run it in seconds.
- **One smooth move. No side switches, no fast spins.** The models copy the camera faithfully, so they copy its
  mistakes too: a side switch flips screen direction mid-shot. The first camera in
  the test had 6 side switches and spins up to 266 deg/s. The rebuilt one flies backwards just ahead of the skier,
  a little to her right, never crosses her line, and peaks at 60 deg/s (mean 12).
- **Check the log, not just the picture:**
  - camera turn rate: nothing over 90 deg/s;
  - occlusion per beat: nothing blocking the subject;
  - any tree in the camera path removed.
- **Give the model the clean render.** A captioned copy (beat names, a storyboard grid) is easier for you to
  review, but the clip the models got had no overlay at all.
- **Lock the beats to seconds** (0-2.6 s summit, 2.6-4.3 s drop, ...) and reuse exactly those seconds in the
  prompt.

## Step 2: the look, as stills
- **Paint the style before any video gen.** Try a few looks and keep one. Check the light logic: one sun, out of
  frame, every shadow agreeing.
- **Character sheets, one per gear state.** In the test: a turnaround with goggles up, a turnaround with goggles
  down, a head sheet with goggles down, an expressions sheet, and one face cut from it.
- **One keyframe per key beat**, painted in the chosen style: opening close-up, summit, carve, mid-air, spray,
  final close-up.
- **A plate for each place the subject must end up**, like the hut at the bottom.
- **A route map** of the whole run, numbered, so the places come in the right order.

## Step 3: 15 references, one job each
The full table, with the exact wording used: [`references.md`](references.md).

- Write the manifest as one line per reference: `[@name] = <its one job>; <what it must never give>`.
- **Tie pictures to time windows**: goggles-up sheet for 0-1.3 s and 17.9-20 s, goggles-down sheet for
  1.3-17.9 s, each keyframe to its beat.
- **Name what each picture must not give**: "not its framing", "not its camera angle", "not its pose", "ignore the
  position of the hut in it", "never draw the orange line, the dots, the numbered circles".
- **End with one rule for every sheet**: "Never use the plain backgrounds, grids or labels of the sheets."
- **Attach the full set every time.** The run that got only 2 pictures came back with the right camera and the
  previs world.

## Step 4: one prompt, second by second
The exact prompts: [`prompts/`](prompts/). The HappyWan prompt (also used, unchanged, for Seedance 2.5) is built
in this order:
1. **First line:** the style in one phrase, the length and ratio, then "a single continuous unbroken take from
   start to finish: one camera move, no cuts, no jump cuts, no split screens, no transitions".
2. **REFERENCE MANIFEST** (Step 3).
3. **STYLE:** forms, shading, brush, palette, one sun and where it is.
4. **SUBJECT:** the character described once, head to skis, with left and right fixed ("braid over her LEFT
   shoulder only").
5. **LOCKS:** what must never change or must change exactly once:
   - the camera never shakes or spins;
   - goggles down at 1.3 s, up at 17.9 s;
   - one pole in each hand;
   - screen direction from 7 to 14.8 s;
   - the only slow motion window;
   - true-scale jumps;
   - spray never at the lens;
   - only one person, no text.
6. **TIMELINE:** one row per previs beat, `00:04.3-00:07.0 | camera + action + place | sound`. Use the same
   seconds as the previs. Give counts and rhythm ("three carved turns, left, right, left, about 0.8 s each").
7. **Ends on:** the final frame in one sentence.
8. **SOUND:** ambient only, list every sound, and say "no background music, no narration, no subtitles".

## Step 5: run it
- **Dreamina click path, settings and prices:** [`dreamina-steps.md`](dreamina-steps.md).
- **Run HappyWan at 720p from the start.** The test ran it at 480p (720 credits; 720p was quoted 1,560) and then
  had to upscale.
- **MAGI-2 via the Higgsfield CLI:** commands in [`prompts/magi-2-higgsfield.md`](prompts/magi-2-higgsfield.md).
- **Costs of every test:** [`costs.md`](costs.md).

## Step 6: if you have a 480p take, upscale it like this
Three ways were compared on the same frames:
- a plain resize stays soft;
- an anime upscaler flattens the paint;
- **a general upscaler blended with about a third of the original keeps the brushwork.**

```bash
# 1. frames out, keeping the source's own timing
mkdir -p in x4 && ffmpeg -i take_480p.mp4 -map 0:v -fps_mode passthrough in/%04d.png
ffprobe -v error -select_streams v -show_entries stream=avg_frame_rate -of csv=p=0 take_480p.mp4   # -> FPS
# 2. general 4x model (Real-ESRGAN ncnn-vulkan, model realesrgan-x4plus)
realesrgan-ncnn-vulkan -i in -o x4 -n realesrgan-x4plus -s 4 -f png
# 3. both to 1080p, 65% upscaled + 35% original, original sound back on
ffmpeg -framerate FPS -i x4/%04d.png -framerate FPS -i in/%04d.png -i take_480p.mp4 -filter_complex \
  "[0:v]scale=1920:1080:flags=lanczos,setsar=1[a];[1:v]scale=1920:1080:flags=lanczos,setsar=1[b];\
[a][b]blend=all_expr='A*0.65+B*0.35',format=yuv420p[v]" \
  -map "[v]" -map "2:a?" -c:v libx264 -crf 14 -preset slow -c:a aac -b:a 192k -shortest take_1080p.mp4
```

## Step 7: chaining clips (H3 and other 5 s models)
Running H3 on Colab is covered in [`../h3-colab/SKILL.md`](../h3-colab/SKILL.md). For a long shot:
- **Split the previs into clips and put the joins in calm moments:** mid-carve, the tuck before the lip, after
  the pillows. Never put a join mid-air.
- **Lock the first frame.** Start each clip from the previous take's exact frame (`first_frame` in `h3-colab`,
  I2VA). The test passed the previous frame only as a reference picture: a hint, not a lock. It got a camera jump
  at 4.58 s, hard cuts at 9.88 s and 13.33 s, the skier shrinking at 14.58 s, and the painted look fading after
  the first clip.
- **Write each clip's prompt second by second too**, with its opening matching the previous clip's last frame.
- Settings that ran: A100, 1344x768, 30 steps, no turbo, 34-41 GPU minutes per 5 s clip.

## Known weak spots in the real takes
- **The kicker ramp.** Neither HappyWan nor Seedance drew a real built ramp: HappyWan made a rock lip, Seedance a
  low hop. There was no
  reference picture of the ramp itself. Next time, give it its own painted still.
- **The 360 and the grab** were hard to read in HappyWan. Seedance read the spin better.
- **The "wow" head turn** went to screen-right in both HappyWan and Seedance, although the prompt says screen-left.
- **Unasked sound.** HappyWan added a man's voice right before her "wow", although the prompt asked for ambient
  sound and her single "wow" only.

## Files
- [`prompts/happywan-dreamina-20s.md`](prompts/happywan-dreamina-20s.md): the winning prompt, with refs and settings
- [`prompts/seedance-2.5-dreamina-20s.md`](prompts/seedance-2.5-dreamina-20s.md): the same prompt, Seedance settings
- [`prompts/magi-2-higgsfield.md`](prompts/magi-2-higgsfield.md): all three MAGI-2 prompts and CLI commands
- [`references.md`](references.md): all 15 references, each with its job, its never clause and a preview
- [`prompts/minimax-h3-chained.md`](prompts/minimax-h3-chained.md): the 4 chained H3 clip prompts, refs, seeds and settings
- [`blender/build_oner20.py`](blender/build_oner20.py): the previs scene and camera (Blender 5.2, runs headless)
- [`blender/camera.md`](blender/camera.md): the camera keys and measured numbers
- [`dreamina-steps.md`](dreamina-steps.md): the Dreamina click path and settings
- [`costs.md`](costs.md): what every test cost
