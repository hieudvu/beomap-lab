# beomap lab

Skills, scripts and notes from the [beomap lab](https://www.youtube.com/@beomaplab) channel: one software engineer
trying things with AI video, animation and code, measuring what works, and sharing the method. New experiments land
here as they happen.

## Skills

| Skill | What it does |
|---|---|
| [`zelva-animated`](skills/zelva-animated/SKILL.md) | Writes, storyboards and prompts an animated true-story / strange-fact vertical Short (9:16, 60–100 s, narrator + word-by-word captions) in the shot grammar of Zelva Studio, measured frame by frame. Includes the camera rule (hold, burst, hold), the prompt order that stops props appearing from nowhere, and how to measure your clips. |
| [`h3-colab`](skills/h3-colab/SKILL.md) | Runs MiniMax-H3 (open weights) in ComfyUI on a Google Colab GPU from your machine: one command allocates the GPU, installs the models, runs your clips and always stops the VM. Plus how to write H3 prompts that actually follow the camera. |

Made while recording [I Made a True-Crime Short in Zelva Studio Style With AI](https://youtu.be/eEA5B8RBTj0).

### Install (Claude Code)

```bash
git clone https://github.com/hieudvu/beomap-lab.git
mkdir -p ~/.claude/skills
cp -r beomap-lab/skills/zelva-animated beomap-lab/skills/h3-colab ~/.claude/skills/
```

Then ask Claude for a Short ("write an animated true-story Short about …") and the skill loads on its own.
Other agents (Codex, Antigravity, Gemini) can read `SKILL.md` directly as instructions.

## License

MIT, see [LICENSE](LICENSE).

## Credit

The style studied here belongs to [Zelva Studio](https://www.youtube.com/@ZelvaStudio). This is a study of their
grammar to learn from, not a way to copy their characters, stories or art. Bring your own look.
