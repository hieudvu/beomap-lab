# MAGI-2 on Higgsfield: the previs as a video reference

Two MAGI-2 runs with a video reference. Both followed the previs camera closely, and both kept the previs look
(cone trees, flat snow) and ignored the pictures. They are here so you can see what was tried, and so you can tell
the author if you know how to make MAGI-2 keep a video reference's camera AND use the image references.

## Run 1: 20 s

| | |
|---|---|
| Model | MAGI-2 |
| Platform | Higgsfield (`higgsfield` CLI) |
| Resolution / aspect | 16:9 (output measured 1920x1080, 25 fps) |
| Duration | 20 s |
| References, in order | Video 1 = `oner_ref_20s.mp4` (the previs); Image 1 = `image1_juno_turnaround.png`; Image 2 = `image2_juno_face.png` |
| Cost | 50 credits |

```bash
higgsfield generate create magi_2 --prompt "$(cat prompt_magi2_20s.txt)" --duration 20 \
  --video-references oner_ref_20s.mp4 \
  --image-references image1_juno_turnaround.png --image-references image2_juno_face.png --wait --json
```

### Prompt (exact)

```text
FORMAT: one 20-second 16:9 film, ONE continuous camera move with no cuts, one downhill ski run by one skier on one mountain on one bright bluebird day. Real-time speed everywhere except 9.9-11.1 s, the only slow-motion moment.

REFERENCES (each has one job):
Video 1 = the camera path, the timing and the body motion only: follow its camera position, direction, distance and speed, and Juno's actions, second by second. Video 1 is a grey-box previs: do NOT copy its look - not its flat untextured shapes, the doll-like mannequin, the blocky trees, the plain brown box hut or its pale washed-out colours. Everything you see comes from the ART STYLE, CHARACTER and the beat text.
Image 1 = Juno's full-length identity, outfit and gear in every second; do not use its plain background.
Image 2 = Juno's face for the close-ups at 0-2.6 s and 17.2-20 s: angular face, strong dark eyebrows, uneven freckles across wind-reddened cheeks and nose, warm brown eyes, a slightly crooked grin; do not use its background.

ART STYLE: painterly stylised 3D like a hand-painted animated feature film: angular sculpted forms built from clear flat planes, stepped matte shading in 2-3 values with visible big brush strokes on faces, fabric, rock and snow, matte surfaces, a subtle canvas grain, no outlines. Crisp bluebird day: snow bright white in the sun and cool lavender-blue in the shade, deep clear ultramarine sky, warm brown-grey rock, deep green pines; her burnt-orange jacket is the most saturated warm colour in every frame. One high sun from the upper left, always out of frame; short crisp shadows on the snow that agree in every second. The image stays crisp, clean and evenly exposed from start to end.

CHARACTER (same in every second): JUNO, a 28-year-old woman, a professional freeskier, matching Image 1, athletic build, warm light-brown complexion. One thick dark-brown braid with a few flyaway hairs hanging over her LEFT shoulder only. Matte white helmet with small scuffs; gold mirrored goggles reflecting the blue sky, on a worn cream band. Burnt-orange puffy jacket, creased and slightly faded, cream zipper, hood down behind a high collar, a small stitched patch on the right sleeve. Cream ski salopettes with dark shoulder braces, a little baggy. Chocolate-brown worn leather gloves. Red twin-tip skis with cream stripes and scratched edges, each fixed to its boot by a binding at the middle of the ski; one dark grey pole in each hand.

LOCKS:
- One shot, one camera, no cuts, no jump in time; the camera glides smoothly and never shakes or spins.
- Goggles: up on the helmet at 0 s; she pulls them down at 1.3 s; they stay down over her eyes until 17.8 s; she pushes them up once at 17.9-18.4 s and they stay up to the end.
- She holds one pole in each gloved hand the whole time.
- From 2.6 s she skis downhill; from 7.0 s to 14.8 s she always travels from screen-left to screen-right and the camera stays on her right side.
- The jump and hops are low and true to scale; every landing is clean on both skis with bent knees, powder puffing out sideways.
- Kicked-up snow always flies sideways or behind her, away from the camera; the lens stays clean and dry.
- Only one person in the whole film. No lifts, no other buildings than the one small wooden hut at the end. No text, logos or numbers anywhere.

BEATS:
[0-2.6s] Camera: close-up of Juno's face from the front matching Image 2, a slow steady push-in. Action: on the summit, gold goggles up on her helmet, she looks down the slope past the lens, focused, breathing; at 1.3 s she pulls the goggles down over her eyes in one quick move. Environment: sunlit summit rock and lavender-shaded snow soft behind her, deep blue sky at the top edge, a thin plume of snow blowing off the ridge. Sound: wind, then the click of the goggles. Bridge: she leans forward and the camera starts to pull back.
[2.6-4.3s] Camera: flies backward ahead of her and rises, keeping her centred, revealing her whole body and then the summit behind her. Action: she plants both poles and drops over the snowy crest straight toward the camera, knees bent. Environment: by 4.3 s she is one quarter of the frame height on the white crest, the sharp summit rocks and blue sky behind her. Sound: pole plants crunch, skis start to hiss. Bridge: the camera keeps flying backward, high in front of her.
[4.3-7.0s] Camera: drone height ahead of her, looking down the open snow face at her, flying backward with her at her speed; from 6.2 s it begins a smooth wide swing around to her right side. Action: three deep carved turns toward the camera - left, right, left - each about 0.8 s, her body leaning hard into each turn, skis on edge cutting curved trenches in the fresh snow behind her, fans of powder flying sideways. Environment: wide open sunlit snow face with long blue shadows, no trees yet. Sound: rising hiss and the crunch of each edge. Bridge: the swing finishes level with her as she reaches the forest edge.
[7.0-9.6s] Camera: level beside her on her right side, 6 m away, a parallel side view moving with her at exactly her speed, so she stays the same size near frame centre. Action: she drops into a low compact tuck, poles tucked under her arms, and races from screen-left to screen-right down a slope that falls from left to right. Environment: a dark wall of deep green snowy pines on the far side of the run behind her, sliding past fast; bright snow in the foreground. Sound: fast wind and a steady ski hiss. Bridge: ahead of her a low kicker of packed snow rises.
[9.6-11.7s] Camera: the same side view from her right, a little wider, holding the full height of the jump in frame. Action: she pops off the kicker's white lip into the air, rotates one full flat 360-degree spin while one hand grabs her ski, then opens up and lands cleanly on both skis at 11.7 s with bent knees and a puff of powder to the side. Slow motion from 9.9 s to 11.1 s only, then real speed again. Environment: the row of snowy pines behind her, blue sky above them. Sound: the hiss cuts out in the air, a soft whoosh, then the thump of the landing. Bridge: she rides out of the landing to the right.
[11.7-14.8s] Camera: drifts forward to a three-quarter front view from her right, slightly ahead of her, at the same distance. Action: she hops over three low round snow pillows in a row, about 0.65 s each, absorbing each one with her knees and landing each time with a small sideways puff of powder. Environment: soft white snow mounds, snowy pines on the right edge. Sound: three soft thumps in rhythm. Bridge: the slope flattens into a wide run-out.
[14.8-17.2s] Camera: slows and drifts toward her right side, coming closer, at chest height. Action: on the flat she snaps into a hockey stop at 16.4 s, both red skis turned sideways and edged hard, a crisp wave of snow spraying out to the side away from the lens and settling within a second; she rises from her low stance, stands tall and faces the camera. Environment: the small wooden hut with a red-orange flag and snowy pines appear behind her. Sound: one short, loud scrape, then powder pattering down. Bridge: the camera keeps easing in toward her face.
[17.2-20.0s] Camera: pushes in to a medium close-up of her face matching Image 2 and holds still. Action: her right gloved hand pushes the goggles up onto her helmet (17.9-18.4 s) and drops; she turns her head over her right shoulder, toward screen-left, to look back up at the slope she just skied (18.8-19.3 s), and says one quiet, amazed "wow"; then she turns back to the camera and settles into a satisfied crooked grin, holding it for the final half second. Environment: the wooden hut with its red-orange flag and the snowy pines soft and out of focus behind her under the deep blue sky. Ends on: a still medium close-up of Juno grinning at the camera, goggles up.

AUDIO: ambient sound effects only, no music, no voice-over: wind, ski hiss, powder thumps, the scrape of the stop, and her single quiet "wow" at 19 s.
```

## Run 2: 4 s re-run of the jump, with more pictures

| | |
|---|---|
| Model | MAGI-2 |
| Platform | Higgsfield (`higgsfield` CLI) |
| Resolution / aspect | 16:9, audio on (output measured 1920x1080, 25 fps) |
| Duration | 4 s |
| References, in order | Video 1 = the previs cut to 9-13 s (`oner_ref_9-13.mp4`); Image 1 = `juno_turnaround_gogglesdown.jpg`; Image 2 = `juno_head_gogglesdown.jpg`; Image 3 = `image3_summit_style.png`; Image 4 = `kf_kicker_air.png` |
| Cost | 10 credits |
| Result | nearly the same as run 1: same cone trees |

```bash
higgsfield generate create magi_2 --prompt "$(cat prompt_magi2_4s_kicker.txt)" --duration 4 \
  --aspect_ratio 16:9 --generate_audio true --video-references oner_ref_9-13.mp4 \
  --image-references juno_turnaround_gogglesdown.jpg --image-references juno_head_gogglesdown.jpg \
  --image-references image3_summit_style.png --image-references kf_kicker_air.png --json
```

### Prompt (exact)

```text
FORMAT: one 4-second 16:9 shot, ONE continuous camera move with no cuts: a freeskier hits a kicker at the edge of a pine forest on a bright bluebird day. Real-time speed except 0.9-2.1 s, the only slow motion.

REFERENCES (each has one job):
Video 1 = the camera path, the timing and the body motion only: follow its camera position, direction, distance and speed, and Juno's actions, frame by frame. Video 1 is a grey-box previs: do NOT copy its look - not its flat untextured shapes, the doll-like mannequin, the blocky triangle trees, the empty white ground or its pale washed-out colours.
Image 1 = Juno's full-length identity, outfit and gear with the goggles DOWN over her eyes; do not use its plain background.
Image 2 = her helmet, gold goggles and braid seen from every angle, for the spin; do not use its background.
Image 3 = the art style, colours and light of the whole shot and the far mountain ranges; not its pose or framing.
Image 4 = the look of her body, red skis, gloves and powder spray in the air, painted in the film's style; not its camera angle.

ART STYLE: painterly stylised 3D like a hand-painted animated feature film: angular sculpted forms built from clear flat planes, stepped matte shading in 2-3 values with visible big brush strokes on fabric, rock and snow, matte surfaces, a subtle canvas grain, no outlines. Crisp bluebird day: snow bright white in the sun and cool lavender-blue in the shade, deep clear ultramarine sky, deep green snow-laden pines; her burnt-orange jacket is the most saturated colour in the frame. One high sun from the upper left, out of frame; crisp short shadows on the snow that agree all through the shot. A little powder haze backlit in the air.

CHARACTER: JUNO, a 28-year-old woman, a professional freeskier, matching Image 1, athletic build, warm light-brown complexion. One thick dark-brown braid with a few flyaway hairs hanging over her LEFT shoulder only. Matte white helmet with small scuffs; gold mirrored goggles DOWN over her eyes, reflecting the blue sky, on a worn cream band. Burnt-orange puffy jacket, creased and slightly faded, cream zipper, hood down behind a high collar, a small stitched patch on the right sleeve. Cream ski salopettes with dark shoulder braces, a little baggy. Chocolate-brown worn leather gloves. Red twin-tip skis with cream stripes and scratched edges, each fixed to its boot by a binding at the middle of the ski; one dark grey pole in each hand.

LOCKS:
- One shot, one camera, no cuts; the camera glides smoothly and never shakes or spins.
- She travels from screen-left to screen-right the whole time; the camera stays on her right side.
- Goggles stay down. One pole in each gloved hand always.
- The jump is low and true to scale, about 2 m high; she lands cleanly on both skis with bent knees, the skis plant with weight.
- Snow flies sideways or behind her, never at the lens. Only one person. No text, logos or numbers.

BEATS:
[0-0.6s] Camera: level parallel side view from her right, about 6 m away, moving with her at her exact speed so she stays the same size near frame centre. Action: in a low compact tuck, poles under her arms, she races screen-left to screen-right toward a low kicker of packed snow at the edge of the forest. Environment: a dark wall of deep green snow-laden pines behind her on a slope falling left to right, sliding past. Sound: fast wind, steady ski hiss.
[0.6-2.7s] Camera: the same side view, a little wider, holding the full height of the jump. Action: at 0.6 s she pops off the kicker's white lip, rotates one full flat 360-degree spin in the air while one gloved hand grabs her ski, then opens up and lands cleanly on both skis at 2.7 s with bent knees and a puff of powder to the side. Slow motion from 0.9 s to 2.1 s only. Environment: the pine row behind her, blue sky above. Sound: the hiss cuts out in the air, a soft whoosh, then the thump of the landing.
[2.7-4.0s] Camera: drifts forward to a three-quarter front view from her right, slightly ahead of her. Action: she rides out of the landing, rises, and absorbs the first low round snow pillow with her knees, a small sideways puff of powder. Environment: soft white snow mounds, snowy pines at the right edge. Sound: a soft thump.
Ends on: Juno skiing toward screen-right in a three-quarter front view, balanced, goggles down.

AUDIO: ambient sound only, no music: wind, ski hiss, the whoosh, the landing thump.
```
