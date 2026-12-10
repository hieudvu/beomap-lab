# The previs camera, in numbers

Everything here comes from [`build_oner20.py`](build_oner20.py) and its own log. Nobody set a keyframe by hand:
Claude Code wrote the script, and Blender bakes every frame from it.

## Run it
Tested with Blender 5.2 (Eevee); older versions are untested. Without `--render` the script only builds the scene
and prints its checks; it writes no frames.

```bash
blender -b --factory-startup --python build_oner20.py -- --render 1280x720
ffmpeg -framerate 24 -i frames/%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 -preset medium \
       -movflags +faststart oner_ref_20s.mp4
```
`oner_ref_20s.mp4` is the file name the prompts refer to.

## Clip
- 20.0 s at 24 fps = 480 frames, rendered at 1280x720 (pass `1280x720`; the default is 960x540), Eevee.
- The clip given to the models is the **clean** render: no captions, no labels. Captioned versions are for human
  review only.
- Camera: 36 mm sensor width, depth of field at f/4, focus on her face when the camera is within 2 m of it,
  otherwise on her hips. Motion blur shutter 0.25.

## The path: one move, key by key
`CK` in the script: each key is (time, position, look-at, lens in mm). Positions are offsets in metres:
`L` = in her head's own frame, `F` = from her face, `S` = from her smoothed hips (x = to her right,
y = downhill ahead of her, z = up). A Catmull-Rom spline runs through the keys, then a light smoothing pass
(the drone has mass) everywhere except the face shots (before 2.0 s and after 18.3 s).

| t (s) | Camera at | Looks at | Lens | What the shot is |
|---|---|---|---|---|
| 0.0 | L (0.03, 0.85, 0.04) | face | 42 | face close-up |
| 1.9 | L (0.03, 0.62, 0.03) | face | 42 | slow push-in while she pulls the goggles down |
| 2.6 | L (0.08, 1.2, 0.2) | face | 38 | starts to pull back |
| 3.4 | S (0.9, 4.0, 1.0) | hips +0.1 | 30 | flying backwards ahead of her |
| 4.6 | S (1.6, 7.5, 2.2) | hips | 24 | high ahead of her, the open face below |
| 6.2 | S (2.4, 6.5, 1.6) | hips | 24 | starts the swing to her right side |
| 7.6 | S (5.5, 1.0, 1.0) | hips +0.5 ahead | 28 | level side view from her right |
| 8.8 | S (5.5, 0.3, 0.9) | hips +0.6 ahead | 28 | side view, pines behind her |
| 9.6 | S (5.5, 0.0, 0.6) | +0.5 ahead, +0.4 up | 28 | take-off |
| 10.5 | S (6.0, 0.0, 0.4) | +0.3 ahead, +0.3 up | 28 | a little wider for the full jump height |
| 11.4 | S (6.0, 0.3, 0.6) | +0.3 ahead | 28 | landing |
| 12.0 | S (5.5, 1.0, 0.8) | +0.3 ahead | 28 | drifting forward |
| 13.2 | S (4.0, 3.5, 1.0) | hips | 26 | three-quarter front, pillows |
| 14.6 | S (3.4, 4.6, 1.1) | hips | 26 | three-quarter front |
| 16.2 | S (4.2, 1.4, 0.9) | hips +0.2 | 28 | easing to her right side for the stop |
| 17.2 | F (2.0, 0.55, 0.0) | face | 32 | push-in starts |
| 18.0 | F (1.16, 0.31, 0.05) | face | 36 | medium close-up |
| 20.0 | F (0.8, 0.22, 0.04) | face | 40 | holds while she turns her head and grins |

- Bank: the camera rolls into its own sideways acceleration, at most 0.14 rad (about 8 degrees), and not at all
  in the face shots.
- The camera never goes lower than 0.25 m above the snow.
- Any tree the path would touch is removed (18 in this run): a trunk filling the lens reads as a flash.

## Measured (printed by the script)
- **Camera turn rate: max 60 deg/s, mean 12 deg/s, 0 frames over 90 deg/s.**
- The first camera Claude Code wrote had 6 side switches and spins up to 266 deg/s. It was rebuilt as the single
  move above.
- The jump: take-off 9.6 s, landing 11.73 s, 1.35 s of real air time, highest point 2.08 m above the snow.
- Slow motion 9.9-11.1 s at 0.35x speed, the only slow motion.
- Her right side faces the camera from 7.0 s to 14.8 s: she always travels screen-left to screen-right there.

## Adapting it
- Change the beats in `Y_KEYS` (where she is along the run at each second), `POSE_KEYS` (her body),
  `HOPS`/`SPIN`/`STOP` (tricks) and `CK` (the camera). Keep one camera move: change positions gradually from key
  to key, and keep the camera on one side of her.
- After each change, read the `CAMERA turn rate` line in the log. If anything goes over 90 deg/s, smooth that
  stretch before you give the clip to a model.
- The `OCCLUSION` line counts, per beat, the frames where something blocks the camera's view of her chest.
  Keep it near zero.
