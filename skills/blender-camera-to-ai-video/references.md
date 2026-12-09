# The 15 references (as used in the real run)

The same 15 files went to HappyWan and to Seedance 2.5 on Dreamina. Each one got **one job** and, where the run had
one, a **never** clause, written as one line in the prompt's REFERENCE MANIFEST
([`prompts/happywan-dreamina-20s.md`](prompts/happywan-dreamina-20s.md)). The wording below is taken from that prompt.

The manifest ends with one rule for all the sheets: *"Never use the plain backgrounds, grids or labels of the
sheets."* Rows marked "sheet rule" rely on that line. Where the run had no never clause, the row says so; those
references are limited by a time window instead.

Groups: 1 video (the previs), 1 route map, 5 character pictures, 2 place pictures (style plate, hut plate),
6 keyframes. All pictures are the author's own generated art: the sheets and keyframes were painted with Codex, the
mountain behind the route map was painted with Gemini and the route was drawn on it by a script. Previews are
downscaled to 512 px.

| # | File | What it is | Its ONE job | Its NEVER clause |
|---|---|---|---|---|
| 1 | `oner_ref_20s.mp4` | The Blender previs, 20 s, 1280x720, 24 fps ([script](blender/build_oner20.py)) | The camera and the choreography only: camera position, direction, distance, height and speed, and the skier's actions second by second, with the same timing | Do NOT copy its look: its flat untextured shapes, doll-like mannequin, blocky triangle trees, box hut, pale colours or empty white ground |
| 2 | `map_oner_route.jpg` | Painted mountain with the run drawn on it, numbered 1-8 | The order and layout of the places on ONE downhill line (summit, drop, open powder face, pine forest, kicker, snow pillows, run-out, stop by the hut), and the mountain's look | Never draw the orange line, the dots, the numbered circles or any marker in the video |
| 3 | `image3_summit_style.png` | Painted keyframe: Juno on the summit (the same picture as #10) | The art style, colours and light of the whole film, plus the summit and the far mountain ranges | Not its pose or framing |
| 4 | `image1_juno_turnaround.png` | Turnaround sheet, goggles up | Juno's full body, outfit and gear with goggles up (0-1.3 s and 17.9-20 s) | Sheet rule |
| 5 | `juno_turnaround_gogglesdown.jpg` | Turnaround sheet, goggles down | Juno's full body, outfit and gear with goggles down (1.3-17.9 s) | Sheet rule |
| 6 | `juno_head_gogglesdown.jpg` | Head sheet, goggles down | Her helmet, goggles and braid from every angle | Sheet rule |
| 7 | `image2_juno_face.png` | One face cut from the expressions sheet | Her face, goggles up, for the opening and closing close-ups | Sheet rule |
| 8 | `juno_expressions.jpg` | Expressions sheet | Her expressions only: focused at the start, the open-mouthed amazed look for the "wow", the soft satisfied grin at the end | Not its pose (plus the sheet rule) |
| 9 | `kf_open_closeup.jpg` | Keyframe: opening close-up | The look of the opening close-up at 0 s: her face, goggles up, sunlit summit and blue sky behind | None in the run; limited to 0 s |
| 10 | `kf_summit_full.jpg` | Keyframe: summit crest | The look of the summit crest at 2.6-4.3 s | Not its framing |
| 11 | `kf_openface_carve.jpg` | Keyframe: carving the open face | The look of the open powder face and her carved tracks at 4.3-7 s | Not its camera angle |
| 12 | `kf_kicker_air.png` | Keyframe: mid-air | The look of her body, skis and spray in the air at 9.6-11.7 s | Not its camera angle |
| 13 | `kf_lower_spray.jpg` | Keyframe: deep powder spray | The look of the deep powder spray and lower slopes | Ignore the position of the hut in it |
| 14 | `kf_end_grin.jpg` | Keyframe: final close-up | The look of the final close-up at 20 s: goggles up, big grin | None in the run; limited to 20 s |
| 15 | `image5_hut.png` | Hut plate cut from a keyframe | The small wooden hut with the red-orange flag and the snowy pines at the bottom, 14.8-20 s | None in the run; limited to 14.8-20 s |

## Previews

| # | Preview |
|---|---|
| 1 | ![previs 1 s](previews/01_previs_1_0s.jpg) ![previs 5 s](previews/01_previs_5_0s.jpg) ![previs 8.5 s](previews/01_previs_8_5s.jpg) ![previs 16.6 s](previews/01_previs_16_6s.jpg) |
| 2 | ![route map](previews/02_map_oner_route.jpg) |
| 3 | ![style plate](previews/03_image3_summit_style.jpg) |
| 4 | ![turnaround, goggles up](previews/04_image1_juno_turnaround.jpg) |
| 5 | ![turnaround, goggles down](previews/05_juno_turnaround_gogglesdown.jpg) |
| 6 | ![head sheet](previews/06_juno_head_gogglesdown.jpg) |
| 7 | ![face](previews/07_image2_juno_face.jpg) |
| 8 | ![expressions](previews/08_juno_expressions.jpg) |
| 9 | ![opening close-up](previews/09_kf_open_closeup.jpg) |
| 10 | ![summit crest](previews/10_kf_summit_full.jpg) |
| 11 | ![open face carve](previews/11_kf_openface_carve.jpg) |
| 12 | ![kicker air](previews/12_kf_kicker_air.jpg) |
| 13 | ![lower spray](previews/13_kf_lower_spray.jpg) |
| 14 | ![end grin](previews/14_kf_end_grin.jpg) |
| 15 | ![hut](previews/15_image5_hut.jpg) |

## How to make your own set
- **One picture per gear state.** Goggles up and goggles down are two different sheets, and each one is tied to a
  time window in the prompt.
- **Time-box every keyframe.** A keyframe without a window leaks its scenery into the wrong part of the film.
- **Say what each picture must NOT give.** Usually that is its framing, camera angle, pose or plain background.
- **Strip markers before a map goes in.** If a map has a drawn route, say "never draw the line or the numbers".
- **Attach the full set every time.** The author's first Seedance try (Seedance 2.0 Fast on Higgsfield) went out
  with only 2 pictures, a turnaround and a face. It came back with the right camera but still the blocky previs
  world.
