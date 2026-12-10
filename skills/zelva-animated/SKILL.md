---
name: zelva-animated
description: Use when writing, storyboarding or prompting an animated true-story, strange-fact or what-if vertical Short (9:16, ~60-100 s, narrator voiceover, word-by-word captions) whose clips come from an AI video generator, or when reviewing one that feels slow, over-moved or loses viewers early.
---

# Animated story Shorts (the Zelva grammar)

## Overview
Measured from 13 Shorts and 1 long video of Zelva Studio (@ZelvaStudio), an animated true-story channel whose
Shorts hit 0.6-2.4M views: ffmpeg scene detection, Whisper word timings, frame-by-frame shot logs and optical-flow
camera measurement. The core: **a new composition every 2-3 s, and a camera that holds, makes one fast move, and
holds again.** Story energy comes from the narration and the cutting; the camera adds punctuation, not drift.

This is a study of their grammar, made to learn from and to find your own style. Never copy their characters,
stories or art: swap the STYLE block for your own look. Credit and support the original channel.

The making-of video behind this skill: https://youtu.be/eEA5B8RBTj0

## The contract: what a finished package contains
Produce these parts, in this order:

1. **Title**: 7-9 words, Title Case, exactly one emoji at the end. Formulas: "He + paradox verb phrase"
   (*He Paid To Feed His Killers 🤔*), "How/Why + person + surprising outcome", or a superlative. The title is a
   question the last 10 s answer.
2. **Narration**: 200-260 words read at ~160 wpm (≈ 85-95 s). Word 1 starts at 0.0 s. One protagonist.
3. **Shot table**: **20-26 rows**. Each row: `# | t | beat | size | angle | camera move | on screen | narration | prompt`.
   Compute `t` from the words, not by feel: t(row) = words spoken before that row ÷ 2.67 (160 wpm), plus ~0.5 s per
   marked pause. The last row must start before 90 s; if it doesn't, cut words, not shots.
4. **Caption spec** and **music/SFX cues** (rules below).
5. **Fact notes**: the claims to verify before publishing.

## Narration recipe
- **Sentence 1 = the hook**: an extreme action already happening, or a paradox. Never a summary
  ("one man stopped a war") and never a date/place opener.
  - in medias res: *"He's being dragged toward a pit full of starving dogs."* (flash back, return to this image near the end)
  - paradox: *"He spent two years planting flowers for a wife who can't see a single one."*
  - odd action, hidden why: *"He buys every shovel in town."*
- Short sentences. One-word sentences are the emphasis device ("Too slow." "Day 11." "Nothing.").
- Pause 0.3-1 s only before the twist word.
- End on a one-sentence moral or inversion (*"The real gold wasn't in the river. It was in selling the tools."*),
  optionally a cut-off sentence as comment bait.

## Beat sheet (~85 s, 20-24 clips)
| Beat | Time | Shot sizes | Camera |
|---|---|---|---|
| Hook | 0-4 | ONE held CU/ECU of the action (no establishing shot, no title card) | hold, or one fast push-in after a beat |
| Who / where | 4-14 | WS once, then MS | hold; place/date as a small serif card if needed |
| Backstory / plan | 14-28 | MS, number-as-prop CU | hold; at most one tilt that links two subjects |
| Inciting incident | 28-38 | MCU push-in, prop ECU | push-in on the decision |
| Escalation | 38-58 | densest: a beat every ~2 s, montage of time passing | mostly holds, short fast moves; a truck for travel |
| Twist | 58-68 | hold one shot longer, then the loser's reaction ECU | handheld ONLY if it is a physical threat |
| Payoff | 68-78 | low backlit hero WS, pull-out | hold → short pull-out or push-in → hold |
| Moral / final line | 78-85 | ECU of an object, vast-hall WS, or pull-out to scale | slow, held, fewest cuts |

Cut rhythm: slow at the hook and the last 10 s, fastest in the middle.

## Camera: hold, burst, hold (measured)
Measured with optical flow (so zooms count): Zelva's camera **moves in 45-51% of frames, but is fast in only
15-26%**. It holds, makes one fast move, and holds again. The number that matters is *fast* movement, not movement.
A camera that drifts the whole time reads as AI, not as Zelva.

- Every row's camera cell is one of: `hold`, or `hold → [move] → hold` with the move named and timed
  (e.g. `hold 1 s → fast push-in 0.6 s → hold`).
- Never write "the camera keeps moving" or "brisk movement throughout": that asks for drift.
- Never schedule a crash zoom at 0 s: every model spends it in the first frame or two. Hold first, then burst.
- Moves that work: fast push-in on a face or prop, zoom, truck with a mover, pedestal (rise/fall), pull-out to
  reveal scale at the end. A move toward something that is not already in the keyframe gets ignored, and a big
  pull-out makes the model invent whatever is outside the frame.
- Rough share of rows: ~half pure holds, the rest one move each. Measure the result (below), don't eyeball it.

## Shot sizes and angles
MS 38% (story), WS 25% (place/scale only), CU 23% (emotion, props), ECU 7%, MCU 5%.
Eye level 77%, low 14% (menace, power), high 6%, top-down 3% (trapped, surrounded).

## Picture rules
- Every composition keeps the **lower ~25% calm** for captions.
- Numbers are **in-world props** (price tag, blackboard, medal) or a small serif card. No maps, charts or infographics.
- Time passing: change of light/season on the same location, a "Day N" caption, 2-3 vignette montage.
- Characters: one silhouette, two-colour costume, one prop each; same reference image for every clip of that person.
- Transitions: hard cuts on the first word of a caption phrase. Fade to black only for literal darkness. No dip-to-black.

## Captions and sound
- Captions: heavy rounded sans, yellow (~#F2D600) with a thin dark outline, centred at ~78% of frame height,
  1-3 words at a time, digits as digits.
- The music bed is **never silent** (voice + bed throughout, ~-16 LUFS). Swells/stings at the setup→conflict
  hinge, 3-5 s before the payoff, and on the final line. Use a drop in bed level, never dead silence.

## Prompting the video model
Build every clip prompt in this order:
1. **Start state**: "Start exactly on the keyframe; nothing appears that is not in it." The model draws whatever the
   prompt names: ask for "the judge brings the gavel down" over a keyframe with no gavel and no hand, and it invents
   both out of thin air.
2. **Identity line** per character, pasted verbatim from the character sheet, plus the same reference image.
3. **Action as a timeline**, one action per clip, with second marks ("0-2 s she checks the watch, 2-3 s snaps it
   shut"). Seedance follows this literally.
4. **Camera**, in the model's own vocabulary (MiniMax H3: push in, truck, pedestal, arc shot, zoom, "large amplitude
   at fast speed"). Use its words, not yours.
5. **Style block**: describe the marks, not the mood. "Clean" or "cinematic" means nothing to an image model;
   "short dashes and dots over flat colour" means a lot.
6. **Closing frame** ("ends" line). On H3 this line decides whether the camera moves at all: if it says "same" or
   "slightly closer", the camera barely moves. Name a clearly different framing.
7. Negatives: no subtitles, no text, no logo, no camera shake unless asked; lower quarter calm.

Then, per model:
- Generate 4-8 s, use 2-4 s. Veo saves the good motion for the end of the clip: speed the clip up a little and slide
  the window to where the motion is, instead of cutting at the end of the line.
- Seedance slips in the last second: trim tails.
- A broken take (a moustache that grows into a beard, people vanishing mid-move) may just be the seed. **Re-roll
  once with a fresh seed before rewriting the prompt.**
- Templates for all 17 shot types: [shot-vocabulary.md](shot-vocabulary.md).

## Measure it
Your eyes will say "moving" when the numbers say "drift". After every round, measure each clip:
- % of frames where the camera moves, and % where it moves fast (optical flow, e.g. OpenCV Farneback on
  downscaled frames, global motion magnitude per frame; calibrate the "fast" threshold on a Zelva clip).
- Target: inside 45-51% moving and 15-26% fast. Fix prompts shot by shot until the takes land there.
- Also measure the edit: cuts per minute, first word at ≤0.2 s, ~160 wpm.

## Cuts
Mostly hard cuts on the first word of a caption phrase. Whip only when both clips are moving the same way at the
join, and blur in that direction. Never add a static blur on each side of a cut: it blurs, then pops.

## Common mistakes
| Mistake | Fix |
|---|---|
| Hook is a summary or "Autumn, 1983…" | Open on the most extreme moment, in action, held |
| 12-15 shots of 6 s each | 20-26 rows; a new composition every 2-3 s |
| A camera move in every shot, or "keeps moving" | hold → one fast move → hold; measure fast-move % |
| Prompt names a prop the keyframe lacks | Start state: nothing appears that isn't in the keyframe |
| Crash zoom at 0 s | Hold first, then burst |
| Rewriting a prompt after one bad take | Re-roll a fresh seed first |
| Silence or a 0.3 s "dead air" beat | Drop the bed, never kill it |
| Map with missile arcs / charts | Put the number on an in-world prop |
| Captions mid-frame over faces | ~78% height; keep the lower quarter calm in every prompt |
| Fade/dip to black between beats | Hard cut on the phrase |
