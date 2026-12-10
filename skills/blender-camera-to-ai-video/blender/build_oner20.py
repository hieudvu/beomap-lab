"""Golden Line ONER 20: one continuous 20 s drone take of a skier, built entirely in code. This is the clip every
AI video model gets as its video reference: camera + timing + body motion, never the look.

Juno is an articulated mannequin (shins, thighs, pelvis, chest, upper arms, forearms, head) posed from pose keys, so
the moves read as real skiing. ONE camera path, no cuts: the drone flies backwards just ahead of her, a little to her
right, from face to face. It never crosses her line and never flips its view; it banks gently into its own turns.

Beats (film seconds):
  0.0-2.6   summit: face close-up, slow push-in; she pulls her goggles down at 1.3 s
  2.6-4.3   the drone pulls back ahead of her and rises; she plants her poles and drops in
  4.3-7.0   open face: three deep carves toward the camera; from 6.2 s the drone swings round to her right side
  7.0-9.6   pine corridor: level side view from her right, about 6 m away; she tucks
  9.6-11.7  kicker: pop, flat 360 with a grab, slow motion 9.9-11.1 s; same side view, a little wider
  11.7-14.8 lands; three snow pillows; the drone drifts to a three-quarter front view
  14.8-17.2 run-out: hockey stop at 16.4 s, a wave of powder thrown to the side
  17.2-20.0 the drone pushes in to her face and holds; goggles up, a look back up the slope, "wow", grin

Look of the render: white snow, an orange mannequin, green cone trees with white caps, a brown box hut with a
red-orange flag, blue sky. The prompt tells each model to take only the camera and timing from it, never this look.

Run (tested with Blender 5.2, Eevee):
  blender -b --factory-startup --python build_oner20.py -- [--stills 1,5,...] [--render] [--prod] [1280x720]
Writes oner20.blend, beats.json, tags.json and frames/NNNN.png next to this file. Then encode the clean clip:
  ffmpeg -framerate 24 -i frames/%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 -preset medium \
         -movflags +faststart oner_ref_20s.mp4
"""
import json
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Euler, Matrix, Quaternion, Vector

HERE = Path(__file__).resolve().parent
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
random.seed(20)
FPS, DUR = 24, 20.0
FRAMES = round(DUR * FPS)
U = random.uniform
G = 9.8

BEATS = [  # (t0, t1, title, what happens, camera): used for the review tags and the occlusion report
    (0.0, 2.6, "SUMMIT", "Juno stands on the summit and pulls her goggles down.", "face close-up, slow push-in"),
    (2.6, 4.3, "DROP IN", "She plants her poles and drops in; the drone pulls back ahead of her, revealing the slope.", "pulls back ahead of her"),
    (4.3, 7.0, "OPEN FACE", "Three deep carves toward the camera, powder thrown sideways; then the drone swings to her right side.", "ahead of her, then swings to the side"),
    (7.0, 9.6, "PINES", "Into the pine corridor, tucked for speed, trunks sliding past.", "level side view from her right"),
    (9.6, 11.7, "KICKER 360", "Off the kicker: a 360 with a grab. SLOW MOTION.", "same side view: the full height of the jump"),
    (11.7, 14.8, "PILLOWS", "A clean landing, then three snow pillows in a row.", "drifts forward to three-quarter front, from her right"),
    (14.8, 17.2, "STOP", "On the flat: a hockey stop, a wave of snow thrown to the side; she turns to face the camera.", "eases toward her right side"),
    (17.2, 20.0, "GOGGLES UP", "She pushes her goggles up, looks back up the slope, says \"wow\", then grins.", "pushes in to her face, holds still"),
]


def ss(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, u):
    return a + (b - a) * u


def vlerp(a, b, u):
    return tuple(lerp(p, q, u) for p, q in zip(a, b))


def vadd(a, b):
    return tuple(p + q for p, q in zip(a, b))


def sp(u, w):
    return w * math.log1p(math.exp(max(-50, min(50, u / w))))


def env(y, a, b, fade=8):
    return ss((y - a) / fade) * (1 - ss((y - b) / fade))


def window(t, a, b, ramp):
    return ss((t - a) / ramp) * (1 - ss((t - b) / ramp))


# ---------------------------------------------------------------- terrain
def base_x(y):
    return 6 * math.sin(y / 60) + 2.5 * math.sin(y / 27 + 1)


SLOPES = [(-200, -1.0), (-3, 0.05), (6, 0.72), (52, 0.47), (97, 0.16), (106, 0.5), (124, 0.24), (162, 0.08), (178, 0.012)]
KICK_Y, KICK_H, KICK_W = 96.0, 1.3, 6.0


def slope(y):
    s = SLOPES[0][1]
    for (y0, s0), (y1, s1) in zip(SLOPES, SLOPES[1:]):
        s += (s1 - s0) * ss((y - y1) / 5 + 0.5)
    return s


PY0, PDY = -200.0, 0.25
PROF = [0.0]
for i in range(1, int((800 - PY0) / PDY) + 1):
    PROF.append(PROF[-1] - slope(PY0 + (i - 0.5) * PDY) * PDY)


def prof_raw(y):
    k = (y - PY0) / PDY
    i = max(0, min(len(PROF) - 2, int(k)))
    return lerp(PROF[i], PROF[i + 1], k - i)


Z0 = prof_raw(0.0)


def kick(y, c, w):
    if c - w < y <= c:
        return ss((y - (c - w)) / w) ** 1.4
    if c < y < c + 1.5:
        return 1 - ss((y - c) / 1.5)
    return 0.0


def ground(x, y):
    dx = x - base_x(y)
    z = prof_raw(y) - Z0
    z += 0.004 * dx * dx
    z -= 0.55 * sp(abs(dx) - 2, 2) * env(y, -80, 5, 10)                    # sharp summit
    z += 0.8 * math.sin(x / 13 + y / 23) * math.sin(y / 37) * ss((y - 10) / 20)
    z += KICK_H * kick(y, KICK_Y, KICK_W) * (1 - ss((abs(dx) - 3.5) / 3))
    z -= 40 * ss((dx - 18) / 30) * env(y, 115, 170, 14)                     # a bowl falls away on her right
    return z


# ---------------------------------------------------------------- timeline
Y_KEYS = [(0, 0), (3.0, 0), (3.5, 0.8), (4.3, 6.5), (7.0, 46), (9.6, KICK_Y), (11.73, 116), (12.6, 128),
          (14.8, 160), (16.4, 184), (16.8, 187), (20.0, 187)]
SLOW = [(9.9, 11.1, 0.35)]
AIR = [(9.6, 11.73)]
HOPS = [(12.85, 13.5, 0.75), (13.5, 14.15, 0.8), (14.15, 14.8, 0.65)]
TURNS = [(4.75, 4.2), (5.55, 4.6), (6.35, 4.0), (7.6, 0.8), (8.3, 0.8), (15.2, 1.4), (15.8, 1.2)]
SPIN = (9.72, 11.45, 360)
STOP = (16.35, 16.75)
STOP_YAW = -75


def mono_cubic(keys):
    xs, ys = [k[0] for k in keys], [k[1] for k in keys]
    n = len(xs)
    d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [d[0]] + [0.0 if d[i - 1] * d[i] <= 0 else (d[i - 1] + d[i]) / 2 for i in range(1, n - 1)] + [d[-1]]
    for i in range(n - 1):
        if d[i] == 0:
            m[i] = m[i + 1] = 0.0
        else:
            a, b = m[i] / d[i], m[i + 1] / d[i]
            s = a * a + b * b
            if s > 9:
                t = 3 / math.sqrt(s)
                m[i], m[i + 1] = t * a * d[i], t * b * d[i]

    def f(x):
        if x <= xs[0]:
            return ys[0]
        if x >= xs[-1]:
            return ys[-1]
        i = max(j for j in range(n - 1) if xs[j] <= x)
        h = xs[i + 1] - xs[i]
        u = (x - xs[i]) / h
        return ((2 * u**3 - 3 * u**2 + 1) * ys[i] + (u**3 - 2 * u**2 + u) * h * m[i]
                + (-2 * u**3 + 3 * u**2) * ys[i + 1] + (u**3 - u**2) * h * m[i + 1])
    return f


y_of = mono_cubic(Y_KEYS)


def piece(keys, t):
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            return lerp(v0, v1, (t - t0) / (t1 - t0))
    return keys[0][1] if t < keys[0][0] else keys[-1][1]


def rate(t):
    for a, b, r in SLOW:
        if a <= t < b:
            return r
    return 1.0


def tau(t):
    out = t
    for a, b, r in SLOW:
        if t > a:
            out -= (min(t, b) - a) * (1 - r)
    return out


ENV = []
for i, (t, a) in enumerate(TURNS):
    if i == 0 or t - TURNS[i - 1][0] > 1.2:
        ENV.append((t - 0.45, 0.0))
    ENV.append((t, a))
    if i == len(TURNS) - 1 or TURNS[i + 1][0] - t > 1.2:
        ENV.append((t + 0.45, 0.0))
ENV.sort()
TT = [x[0] for x in TURNS]


def carve(t):
    if t <= TT[0]:
        ph = math.pi / 2
    elif t >= TT[-1]:
        ph = math.pi / 2 + (len(TT) - 1) * math.pi
    else:
        i = max(j for j in range(len(TT) - 1) if TT[j] <= t)
        ph = math.pi / 2 + (i + (t - TT[i]) / (TT[i + 1] - TT[i])) * math.pi
    return piece(ENV, t) * math.sin(ph)


def ground_pos(t):
    y = y_of(t)
    x = base_x(y) + carve(t)
    z = ground(x, y)
    for a, b, h in HOPS:
        if a < t < b:
            s = (tau(t) - tau(a)) / (tau(b) - tau(a))
            z += 4 * h * s * (1 - s)
    return (x, y, z)


def air_at(t):
    for a, b in AIR:
        if a <= t <= b:
            return (a, b)
    return None


def skier_pos(t):
    seg = air_at(t)
    if seg is None:
        return ground_pos(t)
    a, b = seg
    p0, p1 = ground_pos(a), ground_pos(b)
    T = tau(b) - tau(a)
    s = tau(t) - tau(a)
    vz = (p1[2] - p0[2] + 0.5 * G * T * T) / T
    u = s / T
    x, y = lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u)
    return (x, y, max(p0[2] + vz * s - 0.5 * G * s * s, ground(x, y)))


AIR_INFO = []
for a, b in AIR:
    hs = []
    for k in range(61):
        p = skier_pos(lerp(a, b, k / 60))
        hs.append(p[2] - ground(p[0], p[1]))
    AIR_INFO.append({"takeoff": a, "land": b, "real_air_s": round(tau(b) - tau(a), 2), "max_height_m": round(max(hs), 2)})
print("AIR", AIR_INFO)

# ---------------------------------------------------------------- poses (articulated mannequin)
LS, LT = 0.46, 0.46        # shin, thigh
DEF = dict(s=0.1, t=0.06, p=0.06, roll=0.0, twist=0.0, rax=0.15, ray=-0.15, rel=0.35, lax=0.15, lay=0.15, lel=0.35,
           hp=0.0, grin=0.0, hy=0.0, mo=0.0)
STAND = dict(DEF)
SKI = dict(DEF, s=0.5, t=0.32, p=0.5, rax=0.7, ray=-0.3, rel=0.7, lax=0.7, lay=0.3, lel=0.7, hp=-0.15)
TUCK = dict(SKI, s=0.8, t=1.0, p=1.15, rax=1.25, ray=-0.15, rel=1.2, lax=1.25, lay=0.15, lel=1.2, hp=-0.2)
POP = dict(SKI, s=0.22, t=0.12, p=0.35, rax=1.4, ray=-0.5, rel=0.4, lax=1.4, lay=0.5, lel=0.4, hp=-0.1)
GRAB = dict(SKI, s=0.95, t=1.55, p=0.75, rax=0.95, ray=-0.05, rel=0.15, lax=0.4, lay=1.35, lel=0.3, hp=-0.4, twist=0.25)
ABSORB = dict(SKI, s=0.78, t=0.85, p=0.85, rax=0.9, ray=-0.45, rel=0.8, lax=0.9, lay=0.45, lel=0.8, hp=-0.3)
PLANT = dict(SKI, s=0.4, t=0.25, p=0.45, rax=1.25, ray=-0.2, rel=0.5, lax=1.25, lay=0.2, lel=0.5)
PUSH = dict(SKI, s=0.55, t=0.45, p=0.75, rax=-0.65, ray=-0.25, rel=0.2, lax=-0.65, lay=0.25, lel=0.2, hp=-0.3)
REACH_R = dict(rax=2.55, ray=-0.25, rel=1.95)                     # right hand to the goggles
STOPP = dict(SKI, s=0.62, t=0.5, p=0.35, rax=0.5, ray=-0.7, rel=0.6, lax=0.5, lay=0.7, lel=0.6, hp=-0.1)


def mix(a, **kw):
    d = dict(a)
    d.update(kw)
    return d


POSE_KEYS = [
    (0.0, STAND), (1.05, STAND), (1.3, mix(STAND, **REACH_R)), (1.6, mix(STAND, **REACH_R)), (1.9, STAND),
    (2.7, mix(STAND, grin=0.4)), (3.0, PLANT), (3.35, PUSH), (3.75, SKI),
    (7.0, SKI), (7.5, TUCK), (9.25, TUCK), (9.6, POP), (9.95, GRAB), (11.05, GRAB), (11.5, POP), (11.73, POP),
    (11.9, ABSORB), (12.3, SKI),
    (12.85, POP), (13.1, GRAB), (13.35, ABSORB), (13.5, POP), (13.75, GRAB), (14.0, ABSORB), (14.15, POP),
    (14.45, GRAB), (14.8, ABSORB), (15.2, SKI),
    (16.3, SKI), (16.5, STOPP), (16.85, STOPP), (17.35, mix(STAND, hp=-0.05)), (17.6, mix(STAND, hp=-0.05)),
    (17.85, mix(STAND, **REACH_R)), (18.2, mix(STAND, **REACH_R)), (18.45, STAND),
    (18.8, mix(STAND, hy=-0.95, hp=0.3)), (19.0, mix(STAND, hy=-0.95, hp=0.3, mo=1.0)), (19.3, mix(STAND, hy=-0.95, hp=0.3, mo=1.0)),
    (19.65, mix(STAND, hy=-0.1, grin=0.55)), (20.0, mix(STAND, hy=0.0, grin=0.6)),
]


def pose_at(t):
    for (t0, a), (t1, b) in zip(POSE_KEYS, POSE_KEYS[1:]):
        if t0 <= t <= t1:
            u = ss((t - t0) / (t1 - t0))
            return {k: lerp(a[k], b[k], u) for k in DEF}
    return dict(POSE_KEYS[-1][1])


def hip_h(s, t):
    return LS * math.cos(s) + LT * math.cos(t) + 0.08


H_STAND = hip_h(DEF["s"], DEF["t"])

# ---------------------------------------------------------------- scene
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 0, FRAMES - 1
RES = next((a for a in ARGS if "x" in a and a.replace("x", "").isdigit()), "960x540")
sc.render.resolution_x, sc.render.resolution_y = (int(v) for v in RES.split("x"))
sc.render.resolution_percentage = 100
sc.world = bpy.data.worlds.new("W")

TRACK = (0.72, 0.8, 0.95)
SNOW, ROCK, PINE, GOLD = (0.97, 0.97, 0.99), (0.36, 0.25, 0.19), (0.2, 0.32, 0.17), (1.0, 0.72, 0.25)
JACKET, PANTS, SKI_C, SKIN, BOOT, GLOVE = (0.92, 0.4, 0.1), (0.93, 0.85, 0.7), (0.85, 0.18, 0.1), (0.72, 0.48, 0.34), (0.2, 0.15, 0.12), (0.35, 0.2, 0.12)
FAR = (0.8, 0.86, 0.97)


def col(o, rgb):
    o.color = (*rgb, 1.0)
    return o


def mk_mesh(name, build, smooth=True):
    bm = bmesh.new()
    build(bm)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    return me


BALL = mk_mesh("Ball", lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0))
CONE = mk_mesh("Cone", lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=1.0, radius2=0.0, depth=1.0))
PEAK = mk_mesh("Peak", lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=1.0, radius2=0.0, depth=1.0), False)
CUBE = mk_mesh("Cube", lambda bm: bmesh.ops.create_cube(bm, size=1.0), False)
CYL = mk_mesh("Cyl", lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=1.0, radius2=1.0, depth=1.0))


def link(name, me, loc=(0, 0, 0), scale=(1, 1, 1), rgb=SNOW, parent=None):
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    o.location, o.scale = loc, scale
    if parent:
        o.parent = parent
    return col(o, rgb)


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    o.location = loc
    sc.collection.objects.link(o)
    if parent:
        o.parent = parent
    return o


def bake(idb, path, frames, vals, interp="LINEAR"):
    ad = idb.animation_data or idb.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(idb.name + "Act")
    act = ad.action
    dim = len(vals[0]) if isinstance(vals[0], (tuple, list)) else 0
    for i in range(max(dim, 1)):
        fc = act.fcurve_ensure_for_datablock(idb, path, index=i)
        kp = fc.keyframe_points
        start = len(kp)
        kp.add(len(frames))
        for j, (f, v) in enumerate(zip(frames, vals)):
            k = kp[start + j]
            k.co = (f, v[i] if dim else float(v))
            k.interpolation = interp
        fc.update()


def visible(o, a, b):
    fr, vals = ([0, a], [1.0, 0.0]) if a > 0 else ([0], [0.0])
    if b < FRAMES:
        fr.append(b)
        vals.append(1.0)
    bake(o, "hide_render", fr, vals, "CONSTANT")
    bake(o, "hide_viewport", fr, vals, "CONSTANT")


# terrain mesh
XS = sorted(set(list(range(-260, -60, 8)) + list(range(-60, 61, 2)) + list(range(60, 261, 8))))
YS = sorted(set(list(range(-160, -20, 4)) + [y / 2 for y in range(-40, 460)] + list(range(232, 640, 6))))
verts = []
for y in YS:
    bx = base_x(y)
    for x in XS:
        verts.append((x + bx, y, ground(x + bx, y)))
nx = len(XS)
faces = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(len(YS) - 1) for i in range(nx - 1)]
me = bpy.data.meshes.new("Terrain")
me.from_pydata(verts, [], faces)
for p in me.polygons:
    p.use_smooth = True
link("Terrain", me)

for i in range(70):  # far ranges all round
    ang = U(0, 2 * math.pi)
    dist = U(650, 1900)
    cx, cy = math.sin(ang) * dist, 120 + math.cos(ang) * dist
    h = U(260, 720) * (dist / 1300) ** 0.4
    r = h * U(0.8, 1.3)
    pk = link(f"Range{i}", PEAK, (cx, cy, -260 + h / 2), (r, r * U(0.7, 1.2), h), (0.55, 0.52, 0.56))
    pk.rotation_euler = (0, 0, U(0, 6.28))
    cap = link(f"RangeCap{i}", PEAK, (cx, cy, -260 + h * 0.82), (r * 0.36, r * 0.36 * U(0.7, 1.2), h * 0.36), FAR)
    cap.rotation_euler = pk.rotation_euler
link("Valley", CUBE, (0, 400, -262), (5000, 5000, 2), (0.85, 0.88, 0.95))

trees = []


def tree(name, x, y, h):
    z = ground(x, y)
    rb = 0.24 * h
    a = link(f"Tree{name}", CONE, (x, y, z + h / 2), (rb, rb, h), PINE)
    b = link(f"TreeCap{name}", CONE, (x, y, z + h * 0.8), (rb * 0.42, rb * 0.42, h * 0.4), SNOW)
    trees.append((x, y, z, h, rb, a, b))


n = 0
for _ in range(1500):
    y = U(6, 230)
    dx = random.choice((-1, 1)) * U(3.4, 70)
    if y < 48 and abs(dx) < 15:                       # open face
        continue
    if 48 <= y < 92 and abs(dx) < 3.4:                # the corridor through the pines
        continue
    if 90 <= y < 130 and abs(dx) < 40:                # kicker, air, landing: sky behind the 360
        continue
    if 130 <= y < 166 and abs(dx) < 11:               # pillow line
        continue
    if 166 <= y and abs(dx) < 14:                     # run-out
        continue
    if 112 <= y < 175 and dx > 14:                    # the bowl on her right
        continue
    if not (48 <= y < 92) and random.random() < 0.5:
        continue
    tree(n, base_x(y) + dx, y, U(8, 15) if 48 <= y < 92 else U(5, 11))
    n += 1

for i in range(3):  # kicker: packed snow sides so it reads as a built jump
    link(f"KickerSide{i}", BALL, (base_x(KICK_Y) + (i - 1) * 2.6, KICK_Y - 1.2, ground(base_x(KICK_Y), KICK_Y - 1.2) - 0.45),
         (1.1, 2.6, 0.75))
for i, (a, b, h) in enumerate(HOPS):
    x, y, z = ground_pos(a)
    link(f"Pillow{i}", BALL, (x, y, z - 0.42), (1.6, 1.6, 0.72))
    for k in range(5):
        px, py = x + random.choice((-1, 1)) * U(2.5, 7), y + U(-4, 4)
        link(f"Pillow{i}_{k}", BALL, (px, py, ground(px, py) - 0.3), (U(1.2, 1.9),) * 2 + (0.75,))

# ---------------------------------------------------------------- Juno: articulated mannequin (root = between the boots, facing +Y, her right = +X)
root = empty("Juno")
skiroot = empty("Skis", parent=root)
for sd, x in (("L", -0.13), ("R", 0.13)):
    link(f"Ski{sd}", CUBE, (x, 0.1, 0.02), (0.1, 1.75, 0.03), SKI_C, skiroot)
    link(f"SkiTip{sd}", CUBE, (x, 0.98, 0.07), (0.1, 0.18, 0.03), SKI_C, skiroot).rotation_euler = (0.5, 0, 0)
    link(f"SkiTail{sd}", CUBE, (x, -0.78, 0.06), (0.1, 0.15, 0.03), SKI_C, skiroot).rotation_euler = (-0.45, 0, 0)
JOINT = {}
for sd, x in (("L", -0.12), ("R", 0.12)):
    foot = empty(f"Foot{sd}", (x, 0.0, 0.05), skiroot)
    link(f"Boot{sd}", CUBE, (0, 0.03, 0.08), (0.13, 0.3, 0.17), BOOT, foot)
    shin = empty(f"ShinPivot{sd}", (0, 0, 0.1), foot)
    link(f"Shin{sd}", BALL, (0, 0, LS / 2), (0.075, 0.08, LS / 2 + 0.03), PANTS, shin)
    knee = empty(f"Knee{sd}", (0, 0, LS), shin)
    link(f"Thigh{sd}", BALL, (0, 0, LT / 2), (0.095, 0.1, LT / 2 + 0.04), PANTS, knee)
    hip = empty(f"Hip{sd}", (0, 0, LT), knee)
    JOINT[sd] = (shin, knee, hip)
pelvis = empty("Pelvis", (-0.12, 0, 0), JOINT["R"][2])             # pelvis rides on the right hip, centred
link("Seat", BALL, (0, -0.02, 0.02), (0.19, 0.13, 0.12), PANTS, pelvis)
chest = empty("Chest", (0, 0, 0.0), pelvis)
link("Torso", BALL, (0, 0.0, 0.27), (0.22, 0.15, 0.28), JACKET, chest)
link("Collar", BALL, (0, 0.0, 0.52), (0.13, 0.11, 0.07), JACKET, chest)
for k in range(2):  # braces
    link(f"Brace{k}", CUBE, ((k - 0.5) * 0.18, 0.14, 0.26), (0.03, 0.01, 0.4), (0.25, 0.22, 0.2), chest)
ARM = {}
for sd, x in (("L", -0.22), ("R", 0.22)):
    sh = empty(f"Shoulder{sd}", (x, 0.0, 0.47), chest)
    link(f"Upper{sd}", BALL, (0, 0, -0.14), (0.07, 0.075, 0.16), JACKET, sh)
    el = empty(f"Elbow{sd}", (0, 0, -0.28), sh)
    link(f"Fore{sd}", BALL, (0, 0, -0.13), (0.06, 0.065, 0.15), JACKET, el)
    link(f"Glove{sd}", BALL, (0, 0, -0.28), (0.055, 0.06, 0.065), GLOVE, el)
    pole = empty(f"PoleRoot{sd}", (0, 0, -0.28), el)
    link(f"Pole{sd}", CYL, (0, 0.0, -0.55), (0.012, 0.012, 1.1), (0.3, 0.3, 0.32), pole).rotation_euler = (0.0, 0, 0)
    ARM[sd] = (sh, el, pole)
neck = empty("Neck", (0, 0.0, 0.56), chest)
head = empty("Head", (0, 0.02, 0.13), neck)
link("Face", BALL, (0, 0, 0), (0.1, 0.11, 0.12), SKIN, head)
link("Helmet", BALL, (0, -0.012, 0.045), (0.125, 0.135, 0.115), (0.97, 0.95, 0.9), head)
for side in (-1, 1):
    link(f"Eye{side}", BALL, (side * 0.037, 0.098, 0.004), (0.013, 0.008, 0.016), (0.12, 0.07, 0.05), head)
    link(f"Brow{side}", CUBE, (side * 0.037, 0.103, 0.03), (0.03, 0.006, 0.007), (0.2, 0.12, 0.08), head)
mouth = link("Mouth", BALL, (0.004, 0.1, -0.055), (0.026, 0.008, 0.009), (0.45, 0.16, 0.12), head)
for k in range(7):  # one braid over her LEFT shoulder
    u = k / 6
    link(f"Braid{k}", BALL, (-0.07 - 0.08 * u, -0.06 + 0.13 * u, -0.05 - 0.34 * u), (0.033, 0.033, 0.04), (0.22, 0.12, 0.07), head)
gog = empty("GogglePivot", (0, 0, 0), head)
link("Goggles", BALL, (0, 0.115, 0.012), (0.115, 0.034, 0.048), GOLD, gog)
link("Strap", BALL, (0, 0.0, 0.012), (0.128, 0.138, 0.02), (0.93, 0.85, 0.7), gog)

# ---------------------------------------------------------------- bake Juno
FR = list(range(FRAMES))
P = [skier_pos(f / FPS) for f in FR]
V = []
for f in FR:
    a, b = P[max(f - 1, 0)], P[min(f + 1, FRAMES - 1)]
    r = max(rate(f / FPS), 1e-3)
    V.append(tuple((b[i] - a[i]) * FPS / 2 / r for i in range(3)))
YAW, yp = [], 0.0
for f in FR:
    t = f / FPS
    if math.hypot(V[f][0], V[f][1]) > 0.8 and t < STOP[0] and not air_at(t):
        yp = math.atan2(-V[f][0], V[f][1])
    YAW.append(yp)
LEAN = []
for f in FR:
    a = (YAW[min(f + 2, FRAMES - 1)] - YAW[max(f - 2, 0)]) * FPS / 4 * math.hypot(V[f][0], V[f][1])
    LEAN.append(max(-0.65, min(0.65, 0.75 * math.atan(a / 9.8))))
LEAN = [sum(LEAN[max(0, f - 3):f + 4]) / len(LEAN[max(0, f - 3):f + 4]) for f in FR]

POSES = [pose_at(f / FPS) for f in FR]
LOC, ROT, SHIN, KNEE, HIP, PELV, CHEST, NECK, GOGL, GOGR, MOUTH = [], [], [], [], [], [], [], [], [], [], []
ARMS = {sd: ([], [], []) for sd in "LR"}
for f in FR:
    t = f / FPS
    ps = POSES[f]
    seg = air_at(t)
    yaw = YAW[f]
    a0, a1, deg = SPIN
    yaw += math.radians(deg) * ss((t - a0) / (a1 - a0))
    st = ss((t - STOP[0]) / (STOP[1] - STOP[0]))
    yaw += math.radians(STOP_YAW) * st
    lean = 0.0 if seg else LEAN[f]
    lean += 0.35 * st * (1 - ss((t - 16.9) / 0.5))
    vx, vy, vz = V[f]
    pitch = 0.0 if seg else max(-0.45, min(0.45, 0.85 * math.atan2(vz, max(0.5, math.hypot(vx, vy)))))
    pitch *= 1 - st
    lift = (H_STAND - hip_h(ps["s"], ps["t"])) if seg or any(a < t < b for a, b, _ in HOPS) else 0.0
    x, y, z = P[f]
    LOC.append((x, y, z + lift))
    ROT.append((pitch, lean, yaw))
    s_, t_ = ps["s"], ps["t"]
    SHIN.append((-s_, 0, 0))
    KNEE.append((s_ + t_, 0, 0))
    HIP.append((-t_, 0, 0))
    PELV.append((0, -0.55 * lean, ps["twist"]))                     # angulation: hips counter the lean
    CHEST.append((-ps["p"], 0.25 * lean, -0.4 * ps["twist"]))
    NECK.append((ps["p"] + ps["hp"], -0.2 * lean, ps["hy"]))
    for sd, sign in (("L", -1), ("R", 1)):
        ax, ay, el = (ps["lax"], ps["lay"], ps["lel"]) if sd == "L" else (ps["rax"], ps["ray"], ps["rel"])
        ARMS[sd][0].append((ax, ay, 0))
        ARMS[sd][1].append((el, 0, 0))
        ARMS[sd][2].append((-ax - el + 0.35, 0, 0))                  # poles trail back and down
    up = 1 - ss((t - 1.35) / 0.25) + ss((t - 18.0) / 0.3)
    GOGL.append((0, -0.01 * up, 0.045 * up))
    GOGR.append((0.62 * up, 0, 0))
    MOUTH.append((0.026 * (1 + 0.9 * ps["grin"]) * (1 - 0.35 * ps["mo"]), 0.008, 0.009 * (1 + 0.6 * ps["grin"]) * (1 + 1.6 * ps["mo"])))
bake(root, "location", FR, LOC)
bake(root, "rotation_euler", FR, ROT)
for sd in "LR":
    shin, knee, hip = JOINT[sd]
    bake(shin, "rotation_euler", FR, SHIN)
    bake(knee, "rotation_euler", FR, KNEE)
    bake(hip, "rotation_euler", FR, HIP)
    sh, el, pole = ARM[sd]
    bake(sh, "rotation_euler", FR, ARMS[sd][0])
    bake(el, "rotation_euler", FR, ARMS[sd][1])
    bake(pole, "rotation_euler", FR, ARMS[sd][2])
bake(pelvis, "rotation_euler", FR, PELV)
bake(chest, "rotation_euler", FR, CHEST)
bake(neck, "rotation_euler", FR, NECK)
bake(gog, "location", FR, GOGL)
bake(gog, "rotation_euler", FR, GOGR)
bake(mouth, "scale", FR, MOUTH)

HEADW, FACEW, HIPW = [], [], []
for f in FR:
    sc.frame_set(f)
    mw = head.matrix_world.copy()
    HEADW.append(mw)
    FACEW.append(tuple(mw @ Vector((0, 0.1, 0.0))))
    HIPW.append(tuple(pelvis.matrix_world.translation))


GW = 14
HIPS_S = []
for f in FR:
    acc, wsum = [0.0, 0.0, 0.0], 0.0
    for j in range(max(0, f - GW), min(FRAMES, f + GW + 1)):
        wgt = math.exp(-((j - f) / (GW / 2)) ** 2)
        for k in range(3):
            acc[k] += HIPW[j][k] * wgt
        wsum += wgt
    HIPS_S.append(tuple(a / wsum for a in acc))


def fwd(f):
    vx, vy, _ = V[min(max(f, 0), FRAMES - 1)]
    n_ = math.hypot(vx, vy)
    return (vx / n_, vy / n_) if n_ > 0.3 else (-math.sin(YAW[f]), math.cos(YAW[f]))


# ski tracks
tf = [f for f in range(round(3.4 * FPS), round(16.8 * FPS), 2) if not air_at(f / FPS) and not air_at((f + 2) / FPS)
      and not any(a < f / FPS < b for a, b, _ in HOPS)]
for ci in range(0, len(tf) - 1, 4):
    chunk = tf[ci:ci + 5]
    if len(chunk) < 2 or chunk[-1] - chunk[0] > 12:
        continue
    vs, fs = [], []
    for f in chunk:
        x, y, z = P[f]
        fx, fy = fwd(f)
        lx, ly = fy, -fx
        for off in (-0.2, -0.07, 0.07, 0.2):
            xx, yy = x + lx * off, y + ly * off
            vs.append((xx, yy, ground(xx, yy) + 0.04))
    for j in range(len(chunk) - 1):
        for k in (0, 2):
            a = j * 4 + k
            fs.append((a, a + 1, a + 5, a + 4))
    me = bpy.data.meshes.new(f"Track{ci}")
    me.from_pydata(vs, [], fs)
    visible(link(f"Track{ci}", me, rgb=TRACK), chunk[-1], FRAMES + 1)

# ---------------------------------------------------------------- snow
NP = [0]
TAUF = [tau(f / FPS) for f in range(FRAMES + 1)]


def puff(f0, p0, v, r, life, drag=1.6, g=5.0, rgb=(0.99, 0.99, 1.0)):
    NP[0] += 1
    o = link(f"Snow{NP[0]}", BALL, p0, (r, r, r), rgb)
    frames, locs, scl = [], [], []
    f = f0
    while True:
        a = TAUF[min(f, FRAMES)] - TAUF[f0]
        k = (1 - math.exp(-drag * a)) / drag
        x, y = p0[0] + v[0] * k, p0[1] + v[1] * k
        z = max(p0[2] + v[2] * k - 0.5 * g * a * a, ground(x, y) + r * 0.4)
        s = r * (1 + 0.9 * a / life)
        frames.append(f)
        locs.append((x, y, z))
        scl.append((s, s, s))
        if a > life or f >= FRAMES - 1:
            break
        f += 1 if rate(f / FPS) < 1 else 2
    bake(o, "location", frames, locs)
    bake(o, "scale", frames, scl)
    visible(o, f0, frames[-1] + 1)


def burst(t, kind):
    f0 = round(t * FPS)
    x, y, z = P[f0]
    fx, fy = fwd(f0)
    lx, ly = fy, -fx
    if kind == "carve":
        side = -1 if LEAN[f0] > 0 else 1
        for _ in range(18):
            s, fw, up = U(4, 9), U(0.5, 5), U(2, 5.5)
            puff(f0, (x, y, z + 0.1), (lx * side * s + fx * fw, ly * side * s + fy * fw, up), U(0.08, 0.2), 1.1)
    elif kind == "land":
        for _ in range(20):
            sd, s = random.choice((-1, 1)), U(3, 7)
            puff(f0, (x, y, z + 0.1), (lx * sd * s + fx * U(0, 3), ly * sd * s + fy * U(0, 3), U(1.2, 3)), U(0.15, 0.35), 1.0)
    elif kind == "stop":
        for _ in range(80):
            s, sd, up = U(5, 13), U(-3, 3), U(1.5, 5)
            puff(f0, (x, y, z + 0.1), (fx * s + lx * sd, fy * s + ly * sd, up), U(0.1, 0.3), 1.5)
    elif kind == "takeoff":
        for _ in range(12):
            puff(f0, (x, y, z + 0.05), (fx * U(2, 6) + U(-1, 1), fy * U(2, 6) + U(-1, 1), U(1, 3)), U(0.1, 0.25), 1.0)


for t, a in TURNS:
    if a >= 1.2:
        burst(t, "carve")
burst(9.6, "takeoff")
burst(11.73, "land")
for a, b, _ in HOPS:
    burst(a, "takeoff")
    burst(b, "land")
burst(16.4, "stop")
burst(16.6, "stop")
for i in range(70):  # plume off the summit
    f0 = round(U(0.0, 4.4) * FPS)
    px, py = base_x(0) + U(1, 3), U(-6, -2)
    puff(f0, (px, py, ground(px, py) + U(0.5, 2.0)), (U(9, 15), U(-3, 0), U(0.5, 2.0)), U(0.06, 0.16), 1.4, drag=0.5, g=0.4)
for i in range(200):  # ice crystals hanging in the slow motion
    t = U(9.7, 11.5)
    x, y, z = skier_pos(t)
    p = (x + U(-4, 4), y + U(-3, 3), z + U(-1.5, 3.5))
    o = link(f"Crystal{i}", BALL, p, (1, 1, 1), (1.0, 0.96, 0.85))
    r = U(0.012, 0.035)
    o.scale = (r, r, r)
    f0, f1 = round(9.85 * FPS), round(11.2 * FPS)
    bake(o, "location", [f0, f1], [p, (p[0] + U(-0.2, 0.2), p[1] + U(-0.2, 0.2), p[2] - 0.15)])
    visible(o, f0, f1)

# ---------------------------------------------------------------- the hut, behind her when she faces the drone at the end
S = P[round(17.5 * FPS)]
FACING = (math.cos(math.radians(15)), math.sin(math.radians(15)))       # she ends facing +x, a little downhill
HUT = (S[0] - 15 * FACING[0] - 3.5, S[1] - 15 * FACING[1] - 4)
hz = ground(*HUT)
link("Hut", CUBE, (HUT[0], HUT[1], hz + 1.6), (4.4, 5.0, 3.4), (0.5, 0.3, 0.18))
for side in (-1, 1):
    rf = link(f"Roof{side}", CUBE, (HUT[0] + side * 1.15, HUT[1], hz + 4.0), (2.7, 5.6, 0.35))
    rf.rotation_euler = (0, math.radians(-32 * side), 0)
link("RoofSnow", CUBE, (HUT[0], HUT[1], hz + 4.75), (0.7, 5.6, 0.25))
FLAG = (HUT[0] + 3.0, HUT[1] + 3.2)
fz = ground(*FLAG)
link("FlagPole", CYL, (FLAG[0], FLAG[1], fz + 3.0), (0.05, 0.05, 6.0), (0.35, 0.3, 0.25))
link("Flag", CUBE, (FLAG[0], FLAG[1] + 0.75, fz + 5.4), (0.05, 1.5, 0.9), (0.95, 0.33, 0.12))

# ---------------------------------------------------------------- the FPV camera: one continuous path, Catmull-Rom through keys
FACE = ("F", (0, 0, 0))
HIPS = ("H", (0, 0, 0.1))
CK = [  # (t, pos, look, lens): ONE move. The drone flies backwards ahead of her, a little to her right, from face to face;
    # it never crosses her line and never flips its view; at the end it holds still while she turns her head
    (0.0, ("L", (0.03, 0.85, 0.04)), FACE, 42),
    (1.9, ("L", (0.03, 0.62, 0.03)), FACE, 42),
    (2.6, ("L", (0.08, 1.2, 0.2)), FACE, 38),
    (3.4, ("S", (0.9, 4.0, 1.0)), ("S", (0, 0, 0.1)), 30),
    (4.6, ("S", (1.6, 7.5, 2.2)), ("S", (0, 0, 0.0)), 24),
    (6.2, ("S", (2.4, 6.5, 1.6)), ("S", (0, 0, 0.0)), 24),
    (7.6, ("S", (5.5, 1.0, 1.0)), ("S", (0, 0.5, 0.0)), 28),
    (8.8, ("S", (5.5, 0.3, 0.9)), ("S", (0, 0.6, 0.1)), 28),
    (9.6, ("S", (5.5, 0.0, 0.6)), ("S", (0, 0.5, 0.4)), 28),
    (10.5, ("S", (6.0, 0.0, 0.4)), ("S", (0, 0.3, 0.3)), 28),
    (11.4, ("S", (6.0, 0.3, 0.6)), ("S", (0, 0.3, 0.1)), 28),
    (12.0, ("S", (5.5, 1.0, 0.8)), ("S", (0, 0.3, 0.0)), 28),
    (13.2, ("S", (4.0, 3.5, 1.0)), ("S", (0, 0, 0.0)), 26),
    (14.6, ("S", (3.4, 4.6, 1.1)), ("S", (0, 0, 0.0)), 26),
    (16.2, ("S", (4.2, 1.4, 0.9)), ("S", (0, 0, 0.2)), 28),
    (17.2, ("F", (2.0, 0.55, 0.0)), FACE, 32),
    (18.0, ("F", (1.16, 0.31, 0.05)), FACE, 36),
    (20.0, ("F", (0.8, 0.22, 0.04)), FACE, 40),
]


def resolve(spec, f):
    kind, w = spec
    if kind == "L":
        return tuple(HEADW[f] @ Vector(w))
    if kind == "F":
        return vadd(FACEW[f], w)
    if kind == "H":
        return vadd(HIPW[f], w)
    if kind == "S":
        return vadd(HIPS_S[f], w)
    return w


def catmull(p0, p1, p2, p3, u):
    u2, u3 = u * u, u * u * u
    return tuple(0.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u2 + (-a + 3 * b - 3 * c + d) * u3)
                 for a, b, c, d in zip(p0, p1, p2, p3))


CP, CT, CL = [], [], []
for f in FR:
    t = f / FPS
    i = max(j for j in range(len(CK)) if CK[j][0] <= t) if t < CK[-1][0] else len(CK) - 2
    i = min(i, len(CK) - 2)
    idx = [max(0, i - 1), i, i + 1, min(len(CK) - 1, i + 2)]
    u = (t - CK[i][0]) / (CK[i + 1][0] - CK[i][0])
    u = max(0.0, min(1.0, u))
    pts = [resolve(CK[k][1], f) for k in idx]
    looks = [resolve(CK[k][2], f) for k in idx]
    c = catmull(*pts, u)
    lk = catmull(*looks, u)
    c = (c[0], c[1], max(c[2], ground(c[0], c[1]) + 0.25))
    CP.append(c)
    CT.append(lk)
    CL.append(lerp(CK[i][3], CK[i + 1][3], ss(u)))
# smooth the path a little (the drone has mass) without lagging the face shots
def smooth(seq, k):
    out = []
    for f in range(len(seq)):
        w = [seq[j] for j in range(max(0, f - k), min(len(seq), f + k + 1))]
        out.append(tuple(sum(v[i] for v in w) / len(w) for i in range(3)))
    return out


CPS = smooth(CP, 3)
CTS = smooth(CT, 2)
CP = [CP[f] if (f / FPS < 2.0 or f / FPS > 18.3) else CPS[f] for f in FR]
CT = [CT[f] if (f / FPS < 2.0 or f / FPS > 18.3) else CTS[f] for f in FR]
# bank: roll into the drone's own lateral acceleration
ROLL = []
for f in FR:
    a, b, c = CP[max(f - 2, 0)], CP[f], CP[min(f + 2, FRAMES - 1)]
    acc = Vector(c) - 2 * Vector(b) + Vector(a)
    d = (Vector(CT[f]) - Vector(CP[f])).normalized()
    right = d.cross(Vector((0, 0, 1)))
    right = right.normalized() if right.length > 1e-4 else Vector((1, 0, 0))
    lat = acc.dot(right) * FPS * FPS / 4
    ROLL.append(max(-0.14, min(0.14, -0.03 * lat)))
ROLL = [sum(ROLL[max(0, f - 5):f + 6]) / len(ROLL[max(0, f - 5):f + 6]) for f in FR]
ROLL = [r * (1 - window(f / FPS, -1, 2.2, 0.3)) * (1 - window(f / FPS, 17.9, 21, 0.4)) for f, r in enumerate(ROLL)]

# no tree may touch the drone's path (a trunk filling the lens reads as a flash)
cut = 0
for x, y, z, h, rb, a, b in trees:
    for c in CP[::2]:
        if abs(c[1] - y) > rb + 2 or abs(c[0] - x) > rb + 2:
            continue
        hh = (c[2] - z) / h
        if -0.1 < hh < 1.0 and math.hypot(c[0] - x, c[1] - y) < rb * (1 - max(hh, 0)) + 1.6:
            bpy.data.objects.remove(a)
            bpy.data.objects.remove(b)
            cut += 1
            break
print("trees removed from the camera path:", cut)
VIEW = [(Vector(CT[f]) - Vector(CP[f])).normalized() for f in FR]
ang = [math.degrees(VIEW[f].angle(VIEW[f - 1])) * FPS for f in range(1, FRAMES)]
print("CAMERA turn rate deg/s: max %.0f, mean %.0f, frames over 90: %d" % (max(ang), sum(ang) / len(ang), sum(a > 90 for a in ang)))
print("CAMERA fast at s:", sorted({round((f + 1) / FPS, 1) for f, a in enumerate(ang) if a > 90}))
cam_data = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam
cam_data.clip_start, cam_data.clip_end = 0.02, 9000
cam_data.sensor_width = 36
cam.rotation_mode = "QUATERNION"
QS = []
for f in FR:
    d = Vector(CT[f]) - Vector(CP[f])
    q = d.to_track_quat("-Z", "Y")
    q = q @ Quaternion((0, 0, 1), ROLL[f])
    if QS and QS[-1].dot(q) < 0:
        q.negate()
    QS.append(q)
bake(cam, "location", FR, CP)
bake(cam, "rotation_quaternion", FR, [tuple(q) for q in QS])
bake(cam_data, "lens", FR, CL)
cam_data.dof.use_dof = True
focus = empty("Focus")
cam_data.dof.focus_object = focus
bake(focus, "location", FR, [FACEW[f] if math.dist(CP[f], FACEW[f]) < 2 else HIPW[f] for f in FR])
cam_data.dof.aperture_fstop = 4.0

# ---------------------------------------------------------------- look
for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        sc.render.engine = eng
        break
    except TypeError:
        pass
sc.eevee.taa_render_samples = 32 if "--prod" in ARGS else 16
try:
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.25
except AttributeError:
    pass
sc.view_settings.view_transform = "Standard"
w = sc.world
w.use_nodes = True
wn = w.node_tree
bg = next(n_ for n_ in wn.nodes if n_.type == "BACKGROUND")
bg.inputs[0].default_value = (0.55, 0.7, 1.0, 1)
bg.inputs[1].default_value = 0.45
sky = wn.nodes.new("ShaderNodeBackground")
sky.inputs[1].default_value = 1.0
tc = wn.nodes.new("ShaderNodeTexCoord")
sep = wn.nodes.new("ShaderNodeSeparateXYZ")
ramp = wn.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.0, (0.5, 0.66, 0.96, 1)
ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.9, (0.04, 0.14, 0.52, 1)
wn.links.new(tc.outputs["Generated"], sep.inputs[0])
wn.links.new(sep.outputs["Z"], ramp.inputs[0])
wn.links.new(ramp.outputs[0], sky.inputs[0])
lp = wn.nodes.new("ShaderNodeLightPath")
mx = wn.nodes.new("ShaderNodeMixShader")
outw = next(n_ for n_ in wn.nodes if n_.type == "OUTPUT_WORLD")
wn.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
wn.links.new(bg.outputs[0], mx.inputs[1])
wn.links.new(sky.outputs[0], mx.inputs[2])
wn.links.new(mx.outputs[0], outw.inputs[0])


def painterly(name, metal=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        if n_.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n_)
    outm = next(n_ for n_ in nt.nodes if n_.type == "OUTPUT_MATERIAL")
    info = nt.nodes.new("ShaderNodeObjectInfo")
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse")
    s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    steps = nt.nodes.new("ShaderNodeValToRGB")
    cr = steps.color_ramp
    cr.interpolation = "CONSTANT"
    cr.elements[0].position, cr.elements[0].color = 0.0, (0.45, 0.52, 0.8, 1)
    cr.elements[1].position, cr.elements[1].color = 0.2, (0.7, 0.75, 0.93, 1)
    e = cr.elements.new(0.4)
    e.color = (1.0, 1.0, 1.0, 1)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.6
    brush = nt.nodes.new("ShaderNodeMapRange")
    brush.inputs["To Min"].default_value, brush.inputs["To Max"].default_value = 0.93, 1.05
    m1 = nt.nodes.new("ShaderNodeMix")
    m1.data_type, m1.blend_type = "RGBA", "MULTIPLY"
    m1.inputs["Factor"].default_value = 1.0
    m2 = nt.nodes.new("ShaderNodeMix")
    m2.data_type, m2.blend_type = "RGBA", "MULTIPLY"
    m2.inputs["Factor"].default_value = 1.0
    em = nt.nodes.new("ShaderNodeEmission")
    L = nt.links.new
    L(dif.outputs[0], s2r.inputs[0])
    L(s2r.outputs["Color"], bw.inputs[0])
    L(bw.outputs[0], steps.inputs[0])
    L(steps.outputs[0], m1.inputs[6])
    L(info.outputs["Color"], m1.inputs[7])
    L(noise.outputs["Fac"], brush.inputs["Value"])
    L(m1.outputs[2], m2.inputs[6])
    L(brush.outputs[0], m2.inputs[7])
    if metal:
        gl = nt.nodes.new("ShaderNodeBsdfGlossy")
        gl.inputs["Roughness"].default_value = 0.15
        gl.inputs["Color"].default_value = (1.0, 0.75, 0.3, 1)
        add = nt.nodes.new("ShaderNodeAddShader")
        L(m2.outputs[2], em.inputs[0])
        L(em.outputs[0], add.inputs[0])
        L(gl.outputs[0], add.inputs[1])
        L(add.outputs[0], outm.inputs[0])
    else:
        camd = nt.nodes.new("ShaderNodeCameraData")
        hzr = nt.nodes.new("ShaderNodeMapRange")
        hzr.inputs["From Min"].default_value, hzr.inputs["From Max"].default_value = 60.0, 2200.0
        hzr.inputs["To Min"].default_value, hzr.inputs["To Max"].default_value = 0.0, 0.6
        hzm = nt.nodes.new("ShaderNodeMix")
        hzm.data_type = "RGBA"
        hzm.inputs[7].default_value = (0.64, 0.76, 0.97, 1)
        L(camd.outputs["View Distance"], hzr.inputs["Value"])
        L(hzr.outputs[0], hzm.inputs[0])
        L(m2.outputs[2], hzm.inputs[6])
        L(hzm.outputs[2], em.inputs[0])
        L(em.outputs[0], outm.inputs[0])
    return m


pbase, pgold = painterly("Painterly"), painterly("PainterlyGold", metal=True)
for o in sc.objects:
    if o.type == "MESH":
        o.data.materials.clear()
        o.data.materials.append(pgold if o.name == "Goggles" else pbase)
lamp = bpy.data.lights.new("Key", "SUN")
lamp.energy, lamp.color, lamp.angle = 4.0, (1.0, 0.98, 0.94), math.radians(2)
lo = bpy.data.objects.new("Key", lamp)
sc.collection.objects.link(lo)
lo.rotation_euler = Vector((0.35, 0.45, -0.82)).to_track_quat("-Z", "Y").to_euler()

# ---------------------------------------------------------------- review data: tags + occlusion
PLACES = {"SUMMIT": (base_x(0), 0, ground(base_x(0), 0) + 1),
          "KICKER": (base_x(KICK_Y), KICK_Y, ground(base_x(KICK_Y), KICK_Y) + 0.3),
          "PILLOWS": ground_pos(13.5), "HUT": (HUT[0], HUT[1], hz + 5.2)}
ROUTE = [(0, "summit"), (6, "open face"), (48, "pines"), (KICK_Y, "kicker"), (128, "pillows"), (162, "run-out + hut")]
tags, occl = [], {}
W_, H_ = sc.render.resolution_x, sc.render.resolution_y
for f in FR:
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    rec = {"y": round(P[f][1], 1), "tags": {}}
    pts = {"JUNO": vadd(HIPW[f], (0, 0, 0.75))}
    pts.update(PLACES)
    for k, pnt in pts.items():
        v = world_to_camera_view(sc, cam, Vector(pnt))
        if 0.02 < v.x < 0.98 and 0.04 < v.y < 0.96 and v.z > 0:
            size = 0
            if k == "JUNO":
                feet = world_to_camera_view(sc, cam, Vector(P[f]))
                size = abs(v.y - feet.y) * H_
            rec["tags"][k] = [round(v.x * W_), round((1 - v.y) * H_), round(size)]
    tags.append(rec)
    co = cam.matrix_world.translation
    chest = Vector(vadd(HIPW[f], (0, 0, 0.3)))
    d = chest - co
    hit, *_ = sc.ray_cast(dg, co + d.normalized() * 0.05, d.normalized(), distance=max(0.1, d.length - 0.6))
    b = next(i for i, bt in enumerate(BEATS) if bt[0] <= f / FPS < bt[1] or i == len(BEATS) - 1)
    occl.setdefault(BEATS[b][2], [0, 0])
    occl[BEATS[b][2]][1] += 1
    occl[BEATS[b][2]][0] += int(bool(hit))
print("OCCLUSION", occl)
(HERE / "tags.json").write_text(json.dumps(tags, separators=(",", ":")))
(HERE / "beats.json").write_text(json.dumps({
    "fps": FPS, "frames": FRAMES, "res": [W_, H_], "air": AIR_INFO, "occlusion": occl, "slow": SLOW,
    "beats": [{"t0": a, "t1": b, "title": ti, "cap": c, "cam": cm} for a, b, ti, c, cm in BEATS],
    "route": [{"y": y, "name": nm} for y, nm in ROUTE], "route_end": 190}, ensure_ascii=False, indent=1))
print("particles", NP[0])
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "oner20.blend"))
if "--stills" in ARGS:
    outd = HERE / "stills"
    outd.mkdir(exist_ok=True)
    for s_ in ARGS[ARGS.index("--stills") + 1].split(","):
        f = min(FRAMES - 1, round(float(s_) * FPS))
        sc.frame_set(f)
        sc.render.filepath = str(outd / f"t{float(s_):05.2f}.png")
        bpy.ops.render.render(write_still=True)
if "--render" in ARGS:
    (HERE / "frames").mkdir(exist_ok=True)
    sc.render.filepath = str(HERE / "frames") + "/"
    bpy.ops.render.render(animation=True)
