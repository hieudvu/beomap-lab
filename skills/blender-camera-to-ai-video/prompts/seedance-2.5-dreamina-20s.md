# Seedance 2.5 on Dreamina: 20 s, 15 references

| | |
|---|---|
| Model | Seedance 2.5 (not Flash) |
| Platform | Dreamina, AI Video |
| Resolution / aspect | 720p, 16:9 (output measured 1280x720) |
| Duration | 20 s, one generation |
| References | the same 15 as the HappyWan run, same files, same order |
| Cost | list price 3,400 credits; charged 0 because Dreamina's Unlimited option was on for this model |
| Time | about 5-6 min |

**The prompt is identical to the HappyWan prompt, character for character.** That was the point of the test: same
previs, same references, same prompt, only the model changes. It is repeated here in full so you can copy it.

Uploaded to Dreamina in this order (15 files, see [`../references.md`](../references.md)):

1. `oner_ref_20s.mp4`: the Blender previs, 1280x720, 24 fps, 20 s (the only video)
2. `image1_juno_turnaround.png`
3. `image2_juno_face.png`
4. `image3_summit_style.png`
5. `juno_turnaround_gogglesdown.jpg`
6. `juno_head_gogglesdown.jpg`
7. `juno_expressions.jpg`
8. `image5_hut.png`
9. `map_oner_route.jpg`
10. `kf_open_closeup.jpg`
11. `kf_summit_full.jpg`
12. `kf_openface_carve.jpg`
13. `kf_kicker_air.png`
14. `kf_lower_spray.jpg`
15. `kf_end_grin.jpg`

In the prompt they are mentioned in the REFERENCE MANIFEST order instead (previs, map, style, sheets, keyframes,
hut). Each `[@name]` below is a Dreamina **@-mention**: in the prompt box type `@`, pick the uploaded file with that
name from the list, then type its job sentence right after it. Do not paste the bracket text literally. Before you
generate, check that there are exactly 15 mention chips and no stray `@`.

The prompt calls the previs "grey-box" (the usual name for a blockout). The render itself is white snow, an orange
mannequin and green cone trees; see [`../previews/`](../previews/).

## Prompt (exact)

```text
Painterly stylised 3D animated feature, hand-painted matte look. 20 s, 16:9, a single continuous unbroken take from start to finish: one camera move, no cuts, no jump cuts, no split screens, no transitions.

REFERENCE MANIFEST (each reference has one job; use only that job):
[@oner_ref_20s] = the camera and the choreography only: copy its camera position, direction, distance, height and speed and the skier's actions second by second, with the same timing. It is a grey-box previs: do NOT copy its look, its flat untextured shapes, doll-like mannequin, blocky triangle trees, box hut, pale colours or empty white ground.
[@map_oner_route] = the route map of the mountain: the whole run is ONE downhill line in this order: 1 summit, 2 drop, 3 open powder face, 4 pine forest, 5 kicker at the forest edge, 6 the field of round snow pillows, 7 the flat run-out, 8 the stop beside the wooden hut. Use it for the order and layout of the places and for the mountain's look. Never draw the orange line, the dots, the numbered circles or any marker in the video.
[@image3_summit_style] = the art style, colours and light of the whole film, plus the summit and the far mountain ranges; not its pose or framing.
[@image1_juno_turnaround] = Juno's full body, outfit and gear with goggles up (0-1.3 s and 17.9-20 s).
[@juno_turnaround_gogglesdown] = Juno's full body, outfit and gear with goggles down (1.3-17.9 s).
[@juno_head_gogglesdown] = her helmet, goggles and braid from every angle.
[@image2_juno_face] = her face, goggles up, for the opening and closing close-ups.
[@juno_expressions] = her expressions only: focused at the start, the open-mouthed amazed look for the "wow", the soft satisfied grin at the end; not its pose.
[@kf_open_closeup] = the look of the opening close-up at 0 s: her face, goggles up, sunlit summit and blue sky behind.
[@kf_summit_full] = the look of the summit crest at 2.6-4.3 s; not its framing.
[@kf_openface_carve] = the look of the open powder face and her carved tracks at 4.3-7 s; not its camera angle.
[@kf_kicker_air] = the look of her body, skis and spray in the air at 9.6-11.7 s; not its camera angle.
[@kf_lower_spray] = the look of the deep powder spray and lower slopes; ignore the position of the hut in it.
[@kf_end_grin] = the look of the final close-up at 20 s: goggles up, big grin.
[@image5_hut] = the small wooden hut with the red-orange flag and the snowy pines at the bottom, 14.8-20 s.
Never use the plain backgrounds, grids or labels of the sheets.

STYLE: angular sculpted forms built from clear flat planes, stepped matte shading in 2-3 values with big visible brush strokes on skin, fabric, rock and snow, subtle canvas grain, no outlines, no plastic sheen. Bright bluebird day: snow bright white in sun and lavender-blue in shade, deep ultramarine sky, brown-grey rock, deep green snow-laden pines; her burnt-orange jacket is the most saturated colour in every frame. One high sun from the upper left, out of frame, crisp short shadows that agree throughout. Clean, evenly exposed, a little powder haze backlit in the air.

SUBJECT: JUNO, a 28-year-old woman, a professional freeskier, athletic build, warm light-brown complexion. One thick dark-brown braid with a few flyaway hairs hanging over her LEFT shoulder only. Matte white helmet with small scuffs; gold mirrored goggles reflecting the blue sky, on a worn cream band. Burnt-orange puffy jacket, creased and slightly faded, cream zipper, hood down behind a high collar, a small stitched patch on the right sleeve. Cream ski salopettes with dark shoulder braces, a little baggy. Chocolate-brown worn leather gloves. Red twin-tip skis with cream stripes and scratched edges, each fixed to its boot by a binding at the middle of the ski; one dark grey pole in each hand.

LOCKS: one smooth camera that never shakes or spins. Goggles up at 0 s, pulled down at 1.3 s, down until 17.9 s, pushed up once at 17.9-18.4 s. One pole in each hand always. From 7 s to 14.8 s she travels screen-left to screen-right with the camera on her right side. Real-time speed except 9.9-11.1 s, the only slow motion. Low true-scale jumps with clean two-ski landings on bent knees, skis plant with weight. Snow sprays sideways or behind her, never at the lens. Only one person. No text, numbers, logos or watermarks.

TIMELINE:
00:00.0-00:02.6 | Close-up of Juno's face from the front, slow push-in. Goggles up on her helmet, she looks down the slope past the lens, focused, eyes on the line below; at 1.3 s she pulls the goggles down in one quick move with her right hand. Sunlit summit rock, lavender snow and blue sky soft behind her, snow streaming off the ridge. | Wind, the click of the goggles.
00:02.6-00:04.3 | The camera flies backward ahead of her and rises, revealing her whole body: she plants both poles and drops over the white crest straight toward the camera; by 4.3 s she is a quarter of the frame height, sharp summit rocks and blue sky behind. | Poles crunch, skis hiss.
00:04.3-00:07.0 | Drone height ahead of her, looking down the open powder face, flying backward at her speed: three deep carved turns toward the camera, left, right, left, about 0.8 s each, body leaning hard, skis cutting curved trenches, powder fanning out sideways. From 6.2 s the camera swings smoothly around to her right side. | Rhythmic carve hiss.
00:07.0-00:09.6 | Level parallel side view from her right, 6 m away, moving at her exact speed so she stays the same size near centre: in a low tuck, poles under her arms, she races screen-left to screen-right down a slope falling left to right, a dark wall of snow-laden pines behind her sliding past. | Fast wind, steady hiss.
00:09.6-00:11.7 | Same side view, a little wider: at the forest edge she pops off a low kicker of packed snow, spins one full flat 360 in the air while one hand grabs her ski (slow motion 9.9-11.1 s), and lands cleanly on both skis at 11.7 s with a sideways puff, the pine row behind her. | Soft whoosh, then a thump.
00:11.7-00:14.8 | The camera drifts forward to a three-quarter front view from her right: she hops over three low round snow pillows in a row, about 0.65 s each, absorbing each with her knees, a small sideways puff of powder on every landing. | Three soft thumps.
00:14.8-00:17.2 | On the flat run-out the camera slows and eases toward her right side at chest height: she snaps into a hockey stop at 16.4 s, both red skis sideways and edged hard, a crisp wave of snow spraying out to the side away from the lens; she rises, stands tall and faces the camera. The small wooden hut with the red-orange flag and snowy pines behind her. | One short loud scrape.
00:17.2-00:20.0 | The camera pushes in to a medium close-up of her face and holds still, the hut and flag soft behind her. Her right gloved hand pushes the goggles up onto her helmet; she turns her head over her right shoulder, toward screen-left, to look back up at the slope she just skied, and says one quiet amazed "wow"; then she turns back to the camera and settles into a satisfied crooked grin. Hold the final second on a settled view. | Her single quiet "wow".
Ends on: a still medium close-up of Juno grinning at the camera, goggles up.

SOUND: ambient sound only: wind, ski hiss, powder thumps, the scrape, her single quiet "wow". No background music, no narration, no subtitles.
```
