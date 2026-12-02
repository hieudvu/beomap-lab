#!/usr/bin/env python3
"""Run MiniMax-H3 (Ref2VA / I2VA, turbo 8 steps) in ComfyUI on a Google Colab GPU, driven from your machine.

Needs: the Colab CLI (`uv tool install google-colab-cli`, then sign in once), ssh, Python 3.10+. No pip packages.

  python h3_colab.py run jobs.json              # up -> setup -> tunnel -> every job -> download -> ALWAYS stop
  python h3_colab.py up | setup | tunnel | down | status     # the same steps by hand (session name: --name, default h3)
  python h3_colab.py gen --prompt-file p.txt --ref a.png --ref b.png --seconds 5 --out out.mp4   # tunnel must be up

jobs.json: {"jobs": [{"id": "s01", "prompt_file": "s01.txt", "refs": ["hero.png", "room.png"], "seconds": 5,
             "size": "480x864", "seed": 1234, "first_frame": null}, ...]}
  refs: up to 9 pictures, cited in the prompt as <Picture 1>..<Picture N> in this order.
  first_frame: an image path instead of refs -> I2VA (the clip starts on that frame).
Each finished clip lands in ./takes/<id>_<seed>.mp4 and one line in ./takes/log.csv.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import http.client
import json
import mimetypes
import random
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from contextlib import contextmanager
from pathlib import Path

REMOTE = Path(__file__).with_name("remote")
LOCAL_PORT = 18188
HOST = f"http://127.0.0.1:{LOCAL_PORT}"

CLIP = "qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors"
VAE = "minimax_h3_video_vae_fp16.safetensors"
AVAE = "minimax_h3_audio_vae_fp32.safetensors"
LORA_R2V = "minimax_h3_ref2v_turbo_8step_v1.1_768p_comfyui_bf16.safetensors"
LORA_I2V = "minimax_h3_fl2v_turbo_8step_v1.2_768p_comfyui_bf16.safetensors"
UNETS_R2V = ("minimax_h3_ref2va_int8_convrot.safetensors",          # non-pruned, A100-class VRAM only
             "minimax_h3_ref2va_pruned_int8_convrot.safetensors",
             "minimax_h3_ref2va_pruned_fp8_scaled.safetensors")
UNETS_I2V = ("minimax_h3_fl2va_pruned_int8_convrot.safetensors", "minimax_h3_fl2va_pruned_fp8_scaled.safetensors")


def frames(seconds: float) -> int:
    """H3 wants 17k+5 frames at 24 fps (22, 39, ..., 124, 141, 158, ...)."""
    r = max(5, round(seconds * 24))
    return r + (5 - r % 17) % 17


# ------------------------------------------------------------------ Colab session
class BusyError(Exception):
    """Another session holds the account's one GPU slot. Never stopped automatically."""


def _out(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def is_live(name: str) -> bool:
    r = _out(["colab", "status", "-s", name])
    return "Hardware:" in (r.stdout or "") + (r.stderr or "")


def up(name: str, gpus=("A100", "L4"), rounds: int = 15, wait_s: float = 60) -> str:
    if is_live(name):
        return "already running"
    for rnd in range(rounds):
        for gpu in gpus:
            r = _out(["colab", "new", "-s", name, "--gpu", gpu])
            text = (r.stdout or "") + (r.stderr or "")
            if r.returncode == 0:
                for _ in range(4):                     # `colab status` can lag a fresh `colab new`
                    if is_live(name):
                        print(f"[colab] {name}: got {gpu}", flush=True)
                        return gpu
                    time.sleep(5)
            if "precondition" in text and not is_live(name):
                raise BusyError("another Colab session holds the GPU (see `colab sessions`); not stopping it")
        print(f"[colab] round {rnd + 1}/{rounds}: no {'/'.join(gpus)} free", flush=True)
        if rnd + 1 < rounds:
            time.sleep(wait_s)
    raise RuntimeError(f"no {'/'.join(gpus)} after {rounds} rounds")


def remote_bash(name: str, script: str, timeout: float) -> str:
    r = subprocess.run(["colab", "ssh", "-s", name, "--", "bash"], input=script, capture_output=True, text=True,
                       timeout=timeout)
    if r.returncode:
        raise RuntimeError(f"remote script failed ({r.returncode}):\n{(r.stdout or '')[-3000:]}\n{r.stderr[-2000:]}")
    return r.stdout


def setup(name: str) -> None:
    print(remote_bash(name, (REMOTE / "setup.sh").read_text(), 5400)[-1500:], flush=True)   # ~10 min first time
    print(remote_bash(name, (REMOTE / "start.sh").read_text(), 600)[-800:], flush=True)


def tunnel(name: str) -> subprocess.Popen:
    p = subprocess.Popen(["ssh", "-N", "-L", f"{LOCAL_PORT}:127.0.0.1:8188",
                          "-o", f"ProxyCommand=colab ssh --proxy-mode -s {name}",
                          "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null",
                          "-o", "ServerAliveInterval=30", "-o", "ExitOnForwardFailure=yes", "root@colab"],
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    for _ in range(60):
        try:
            socket.create_connection(("127.0.0.1", LOCAL_PORT), 1).close()
            return p
        except OSError:
            if p.poll() is not None:
                raise RuntimeError(f"ssh tunnel exited: {p.stderr.read().decode()[-1000:]}")
            time.sleep(1)
    p.terminate()
    raise RuntimeError("ssh tunnel did not come up")


def down(name: str, tries: int = 3) -> None:
    """Stop and verify. An idle VM keeps billing, so failing here is loud."""
    for i in range(tries):
        _out(["colab", "stop", "-s", name])
        if not is_live(name):
            print(f"[colab] {name} stopped", flush=True)
            return
        if i + 1 < tries:
            time.sleep(10)
    raise RuntimeError(f"Colab session {name} is STILL RUNNING (billing): run `colab stop -s {name}`")


@contextmanager
def session(name: str):
    try:
        up(name)
    except BaseException:
        if is_live(name):
            down(name)
        raise
    tun = None
    try:
        setup(name)
        tun = tunnel(name)
        yield
    finally:
        if tun is not None:
            tun.terminate()
        down(name)


# ------------------------------------------------------------------ ComfyUI client
class Comfy:
    def __init__(self, host: str = HOST):
        self.host = host.rstrip("/")
        self._by_sha: dict[str, str] = {}

    def _req(self, path: str, data: bytes | None = None, ctype: str = "application/json", timeout: int = 120):
        req = urllib.request.Request(self.host + path, data=data, headers={"Content-Type": ctype} if data else {})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()

    def _json(self, path: str, data: bytes | None = None, ctype: str = "application/json"):
        return json.loads(self._req(path, data, ctype))

    def upload(self, path: Path) -> str:
        raw = Path(path).read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        if sha in self._by_sha:
            return self._by_sha[sha]
        name, b = f"{sha[:8]}_{Path(path).name}", uuid.uuid4().hex
        body = (f'--{b}\r\nContent-Disposition: form-data; name="image"; filename="{name}"\r\n'
                f"Content-Type: {mimetypes.guess_type(name)[0] or 'image/png'}\r\n\r\n").encode() + raw + \
            f'\r\n--{b}\r\nContent-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n--{b}--\r\n'.encode()
        got = self._json("/upload/image", body, f"multipart/form-data; boundary={b}")["name"]
        self._by_sha[sha] = got
        return got

    def pick_unet(self, i2v: bool) -> str:
        have = self._json("/object_info/UNETLoader")["UNETLoader"]["input"]["required"]["unet_name"][0]
        for n in (UNETS_I2V if i2v else UNETS_R2V):
            if n in have:
                return n
        raise RuntimeError(f"no H3 DiT on the server (have: {have})")

    def submit(self, wf: dict) -> str:
        res = self._json("/prompt", json.dumps({"prompt": wf}).encode())
        if res.get("node_errors"):
            raise RuntimeError(f"node errors: {json.dumps(res['node_errors'])[:2000]}")
        return res["prompt_id"]

    def wait(self, pid: str, poll: float = 10, timeout: float = 3 * 3600) -> dict:
        t0, misses = time.time(), 0
        while True:
            try:
                h = self._json(f"/history/{pid}")
                misses = 0
            except (urllib.error.URLError, OSError, http.client.HTTPException, json.JSONDecodeError):
                misses += 1
                if misses > 5:
                    raise RuntimeError(f"{pid}: lost contact with ComfyUI")
                time.sleep(poll)
                continue
            if pid in h:
                st = h[pid].get("status", {})
                if st.get("status_str") == "error":
                    raise RuntimeError(f"{pid}: {json.dumps(st.get('messages', [])[-2:])[:2000]}")
                if st.get("completed"):
                    return h[pid].get("outputs", {})
            if time.time() - t0 > timeout:
                raise RuntimeError(f"{pid}: timed out")
            time.sleep(poll)

    def download(self, outputs: dict, dst: Path) -> Path:
        f = [x for o in outputs.values() for x in o.get("videos", []) + o.get("images", []) + o.get("gifs", [])][0]
        q = urllib.parse.urlencode({"filename": f["filename"], "subfolder": f.get("subfolder", ""),
                                    "type": f.get("type", "output")})
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(self._req(f"/view?{q}", timeout=600))
        return dst


# ------------------------------------------------------------------ workflow (ComfyUI API format)
def workflow(unet: str, prompt: str, images: list[str], w: int, h: int, length: int, seed: int, steps: int,
             i2v: bool, prefix: str) -> dict:
    W: dict = {
        "unet": {"class_type": "UNETLoader", "inputs": {"unet_name": unet, "weight_dtype": "default"}},
        "clip": {"class_type": "CLIPLoader", "inputs": {"clip_name": CLIP, "type": "minimax", "device": "default"}},
        "vae": {"class_type": "VAELoader", "inputs": {"vae_name": VAE}},
        "avae": {"class_type": "VAELoader", "inputs": {"vae_name": AVAE}},
    }
    if i2v:
        W["first"] = {"class_type": "LoadImage", "inputs": {"image": images[0]}}
        W["r2v"] = {"class_type": "MiniMaxH3ImageToVideo",
                    "inputs": {"clip": ["clip", 0], "vae": ["vae", 0], "first_frame": ["first", 0], "prompt": prompt,
                               "width": w, "height": h, "length": length}}
    else:
        r2v = {"clip": ["clip", 0], "vae": ["vae", 0], "audio_vae": ["avae", 0], "prompt": prompt,
               "width": w, "height": h, "length": length, "ref_image_size": "match"}
        for i, name in enumerate(images):
            W[f"img{i}"] = {"class_type": "LoadImage", "inputs": {"image": name}}
            r2v[f"ref_images.ref_image_{i}"] = [f"img{i}", 0]
        W["r2v"] = {"class_type": "MiniMaxH3ReferenceToVideo", "inputs": r2v}
    W["lora"] = {"class_type": "LoraLoaderModelOnly",
                 "inputs": {"model": ["unet", 0], "lora_name": LORA_I2V if i2v else LORA_R2V, "strength_model": 1.0}}
    W["guider"] = {"class_type": "BasicGuider", "inputs": {"model": ["lora", 0], "conditioning": ["r2v", 0]}}
    W["sched"] = {"class_type": "BasicScheduler",
                  "inputs": {"model": ["lora", 0], "scheduler": "simple", "steps": steps, "denoise": 1.0}}
    W["sampler"] = {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "res_multistep"}}
    W["noise"] = {"class_type": "RandomNoise", "inputs": {"noise_seed": seed}}
    W["sca"] = {"class_type": "SamplerCustomAdvanced",
                "inputs": {"noise": ["noise", 0], "guider": ["guider", 0], "sampler": ["sampler", 0],
                           "sigmas": ["sched", 0], "latent_image": ["r2v", 1]}}
    W["dec"] = {"class_type": "VAEDecode", "inputs": {"samples": ["sca", 0], "vae": ["vae", 0]}}
    W["adec"] = {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["sca", 0], "vae": ["avae", 0]}}
    W["mk"] = {"class_type": "CreateVideo", "inputs": {"images": ["dec", 0], "audio": ["adec", 0], "fps": 24}}
    W["save"] = {"class_type": "SaveVideo",
                 "inputs": {"video": ["mk", 0], "filename_prefix": prefix, "format": "auto", "codec": "auto"}}
    return W


def gen(c: Comfy, job: dict, out_dir: Path = Path("takes"), steps: int = 8) -> Path:
    w, h = (int(x) for x in str(job.get("size", "480x864")).split("x"))
    seed = int(job["seed"]) if job.get("seed") is not None else random.randrange(1, 2**31)
    prompt = Path(job["prompt_file"]).read_text() if job.get("prompt_file") else job["prompt"]
    i2v = bool(job.get("first_frame"))
    pics = [job["first_frame"]] if i2v else list(job.get("refs", []))
    if len(pics) > 9:
        raise ValueError(f"{job['id']}: H3 takes at most 9 pictures")
    names = [c.upload(Path(p)) for p in pics]
    length = frames(float(job.get("seconds", 5)))
    t0 = time.time()
    pid = c.submit(workflow(c.pick_unet(i2v), prompt, names, w, h, length, seed, steps, i2v, f"{job['id']}_{seed}"))
    print(f"[{job['id']}] queued {w}x{h} {length}f seed {seed}", flush=True)
    dst = c.download(c.wait(pid), out_dir / f"{job['id']}_{seed}.mp4")
    log = out_dir / "log.csv"
    new = not log.exists()
    with log.open("a", newline="") as f:
        wr = csv.writer(f)
        if new:
            wr.writerow(["time", "id", "mode", "size", "frames", "steps", "seed", "seconds", "file"])
        wr.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), job["id"], "i2va" if i2v else "ref2va", f"{w}x{h}", length,
                     steps, seed, round(time.time() - t0), dst.name])
    print(f"[{job['id']}] done in {round(time.time() - t0)} s -> {dst}", flush=True)
    return dst


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["run", "up", "setup", "tunnel", "down", "status", "gen"])
    ap.add_argument("jobs", nargs="?", help="jobs.json (for run)")
    ap.add_argument("--name", default="h3", help="Colab session name")
    ap.add_argument("--gpus", default="A100,L4")
    ap.add_argument("--out", help="gen: output mp4")
    ap.add_argument("--prompt-file")
    ap.add_argument("--ref", action="append", default=[])
    ap.add_argument("--first-frame")
    ap.add_argument("--seconds", type=float, default=5)
    ap.add_argument("--size", default="480x864")
    ap.add_argument("--seed", type=int)
    a = ap.parse_args(argv)
    if a.cmd == "run":
        jobs = json.loads(Path(a.jobs).read_text())["jobs"]
        failed = []
        with session(a.name):
            c = Comfy()
            for j in jobs:
                try:
                    gen(c, j)
                except Exception as e:      # one bad job never leaves the VM billing; the session still stops
                    failed.append(j["id"])
                    print(f"[{j['id']}] FAILED: {e}", flush=True)
        print("failed:", failed or "none")
        return 1 if failed else 0
    if a.cmd == "up":
        print(up(a.name, tuple(a.gpus.split(","))))
    elif a.cmd == "setup":
        setup(a.name)
    elif a.cmd == "tunnel":
        p = tunnel(a.name)
        print(f"tunnel up on {HOST} (Ctrl-C to close)")
        try:
            p.wait()
        except KeyboardInterrupt:
            p.terminate()
    elif a.cmd == "down":
        down(a.name)
    elif a.cmd == "status":
        print(_out(["colab", "sessions"]).stdout)
    elif a.cmd == "gen":
        out = Path(a.out) if a.out else None
        job = {"id": out.stem if out else "clip", "prompt_file": a.prompt_file, "refs": a.ref,
               "first_frame": a.first_frame, "seconds": a.seconds, "size": a.size, "seed": a.seed}
        dst = gen(Comfy(), job, out.parent if out else Path("takes"))
        if out and dst != out:
            dst.rename(out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
