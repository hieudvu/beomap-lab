# Dreamina: attaching a video reference plus pictures

How the HappyWan and Seedance 2.5 runs were set up on Dreamina (web) in December 2026. Anything marked
**(check in your UI)** was not recorded during the run, or the UI may have changed since.

## Click path
1. Open Dreamina and go to **AI Video** (the run used `dreamina.capcut.com/ai-tool/generate?type=video`).
   Close any pop-up that covers the prompt bar.
2. **Pick the model** in the model menu of the prompt bar: *HappyWan* or *Seedance 2.5*.
   The earlier Seedance 2.5 Flash setup ran in **Omni reference** mode. Whether HappyWan uses the same mode
   name: **(check in your UI)**.
3. **Upload the references** with the upload / "+" box in the prompt bar. It takes several files at once, and the
   video and the pictures go into the same reference list. The run uploaded the 15 files in batches (3, then 5,
   then 7). The limit per upload: **(check in your UI)**.
4. **Set the format** in the prompt bar: **16:9**, the resolution (**480p** for the HappyWan run, **720p** for
   Seedance 2.5) and **20 s**.
5. **Write the prompt with @-mentions.** Click in the prompt box and type `@`. A list of the uploaded references
   opens. Pick one by its file name: it turns into a mention chip. Then type its job sentence right after it. Do
   this for all 15, in the order of the REFERENCE MANIFEST in
   [`prompts/happywan-dreamina-20s.md`](prompts/happywan-dreamina-20s.md). Then paste the rest of the prompt
   (STYLE, SUBJECT, LOCKS, TIMELINE, SOUND).
6. **Check the box before you pay:**
   - exactly 15 mention chips;
   - no stray `@` left as plain text;
   - the whole prompt is there (Dreamina counted about 7.3k characters).
7. **Read the price** next to the round up-arrow Generate button, bottom right of the prompt bar. Then click it.
8. Wait: HappyWan took about 30 minutes, Seedance 2.5 about 5-6 minutes.

## Settings and prices seen on screen

| Model | Settings | Price shown |
|---|---|---|
| HappyWan | 480p, 16:9, 20 s, 15 refs incl. the previs video | 720 credits (charged) |
| HappyWan | same, at 720p | 1,560 credits (quote only) |
| Seedance 2.5 | 720p, 16:9, 20 s, 15 refs incl. the previs video, Unlimited on | 0 charged, 3,400 list |
| Seedance 2.5 Flash | 480p, 20 s, no video ref | 420 (quote only) |
| Seedance 2.5 Flash | 480p, 20 s, with the previs video ref | 840 (quote only) |

- **A video reference doubled the price** in the Flash quotes (420 to 840).
- **Unlimited option:** when it was on for Seedance 2.5, the price showed 0 with the list price struck through.
  Which models and resolutions it covers depends on your account **(check in your UI)**.
- **Generate audio:** both outputs came back with sound (wind, skis, her "wow"). The prompt asks for ambient sound
  only. HappyWan still added a man's voice cheering just before her "wow".
- **Negative prompt:** the run found no separate negative field, so every "no ..." went into the prompt itself
  **(check in your UI)**.
- **Output:** HappyWan came back 854x480 at 60 fps. Seedance 2.5 came back 1280x720.

## If an agent drives the browser
The upload button opens the system file picker, which a browser agent cannot use. The run worked around it in page
JavaScript: it disabled `window.showOpenFilePicker`, caught the hidden file input when the upload box was clicked,
and set the files on that input. The Generate click itself is a purchase, so leave it to the human. The price
check in step 7 is the human's to make.
