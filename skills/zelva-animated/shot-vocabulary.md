# Shot vocabulary: 17 prompt templates

Append a STYLE block to every prompt. Keep the same STYLE for the whole video.

- **Reference look (their channel, for study only)**: `2D hand-inked animation, thick uneven ink outlines, flat cel
  colour fills with paper and crayon grain, saturated skin tones with blue-violet shadow shapes, exaggerated cartoon
  faces, limited palette of [5 colours], no photorealism, no text in frame, vertical 9:16.`
- **Your look**: replace it with your own style block. Describe the marks (line weight, texture, fills), not the
  mood. Never ship their look.

Every prompt also ends with: `lower quarter of the frame calm and uncluttered, no subtitles, no text, no logo.`

Character tokens: define each person once (`HENRY: slim man, flat grey cap, rust-brown waistcoat`) and paste the
token plus the same reference image into every clip of that person.

| # | Shot | Use when | Camera | Prompt template (+ STYLE) |
|---|---|---|---|---|
| 1 | Hook CU, held | first 3–4 s | hold → fast push-in → hold | `Close-up, eye level, [CHARACTER] mid-action [verb], face fills frame, [emotion], [light], camera holds 1 s, then a fast push-in toward the face, then holds, 5 s.` |
| 2 | Hook ECU object | the object is the stake | hold | `Extreme close-up of [blade/bottle/coin] in [hand], glint of light, shallow focus, camera holds, 4 s.` |
| 3 | Reveal pull-out | scale, place, consequence; endings | pull-out | `Camera starts close on [subject], slowly pulls back and rises to reveal [wide scene], [time of day], 6 s.` Keep it modest: a big pull-out makes the model invent everything outside the keyframe. Safer: start the keyframe wide and zoom out from a crop of it. |
| 4 | Establishing WS | who/where, once | hold | `Wide shot of [place] at [time of day], small figures, simple composition, camera holds, 5 s.` |
| 5 | Medium story shot | the workhorse (~40% of rows) | hold | `Medium shot, eye level, [CHARACTER] [action], [emotion], background [setting] softly blurred, camera holds, characters animate subtly, 5 s.` |
| 6 | Push-in on decision | just before the key line | push-in | `Medium close-up of [CHARACTER] facing camera, [expression: resolve/dread], camera holds 1 s, then pushes in fast toward the face, then holds, 5 s.` |
| 7 | Tilt/crane link | joins two subjects | tilt | `Camera tilts down from [subject 1] to [subject 2], one continuous move, medium shot, 5 s.` |
| 8 | Track with mover | action travel | track | `Tracking shot, camera moves sideways alongside [CHARACTER/horse/train], background motion blur, 5 s.` |
| 9 | Charge at lens | peak physical jeopardy only | handheld | `Low angle at ground level, [threat] charging straight at camera, handheld shake, dust, motion blur, 4 s.` |
| 10 | Top-down surround | trapped / surrounded | hold | `Top-down overhead shot of [CHARACTER] in the centre of a circle of [crowd], radial composition, camera holds, 5 s.` |
| 11 | OTS foreground | threat or dialogue | hold (rack focus optional) | `Over-the-shoulder, foreground [hand with gun / back of head] out of focus, [CHARACTER] in focus behind, camera holds, 5 s.` |
| 12 | Reaction ECU | right after the twist | hold | `Extreme close-up of [CHARACTER] eyes and mouth in shock, flat background colour, hold, tiny tremble, camera holds, 3 s.` |
| 13 | Time-passes vignette | montage / "Day N" | hold | `Same location as before, [light change: dusk to night / season change], [CHARACTER] doing [repeated action], camera holds, 4 s.` Make 2–3, cut 2 s each. |
| 14 | Number-as-prop | money, counts, dates | hold | `Close-up of [blackboard/price tag/ledger] showing "[N]", [hand pointing], camera holds, 4 s.` Model text is unreliable: add the digits in the edit if they come out wrong. |
| 15 | Payoff backlit hero | resolution | hold → push-in → hold | `Low angle, [CHARACTER] silhouetted against a huge warm sun, light shafts, calm, camera holds, then a short fast push-in, then holds, 6 s.` |
| 16 | Vast-hall ending | final line, loneliness | hold | `Extreme wide, one-point perspective, long symmetric hall, tiny [CHARACTER] walking away from camera, camera holds, 6 s.` |
| 17 | Frontal silent line | "nobody spoke" endings | hold → short push → hold | `Wide shot, a line of [people] facing camera in silence, symmetric, camera holds, then one short push-in, then holds, 5 s.` |

## Mapping to the beat sheet
Hook #1/#2 · Who/where #4 → #5 · Backstory #5, #14, one #7 · Inciting #6, #11, #2 · Escalation #13 montage, #8, #5,
(#9) · Twist held #5 → #12 · Payoff #15, #3 · Final #14 or #16/#17, or the last line on a pull-out.

Camera cells: write "hold" or "hold → [move] → hold" (see SKILL.md, Camera). Moves are short and fast, never a
drift across the whole clip; about half the rows are pure holds.
