# Golf P-Positions

**A Codex skill by Big Swing Tempo**

Turn a short golf swing video into ten consistent, enhanced P-position photos and a labeled, vertical collage. The skill uses a multimodal agent to identify the swing checkpoints and conventional software to extract and process the original frames. No generative swing imagery or custom golf-specific ML model is required.

## Workflow

1. Decode the video into numbered frames with FFmpeg.
2. Generate contact sheets with Python and Pillow.
3. Have the agent inspect the images and select the closest frame to each checkpoint, P1–P10.
4. Validate the selected indices and apply consistent framing.
5. Upscale each image 3× in each dimension using Lanczos resampling and apply moderate sharpening.
6. Export ten individual JPEGs, a vertical labeled collage, and a selection manifest.

![Engineering workflow](docs/workflow.svg)

The optional viewpoint-normalization experiment shown in the diagram is **not included** in the skill.

## Requirements

- Codex or another compatible agent with image inspection and command execution.
- Python 3, Pillow, FFmpeg and FFprobe available in the environment where the agent runs.
- A short MP4 or MOV containing one complete swing, preferably filmed with a stationary camera and the full golfer and club visible.

Install Python dependencies from this repository:

```sh
python -m pip install -r requirements.txt
```

Install FFmpeg using your operating system's package manager if needed, and check `ffmpeg -version` and `ffprobe -version`.

## Install in Codex

Copy the `skills/golf-p-positions` folder into your project's `.agents/skills/` directory, or into `~/.agents/skills/` for reuse across projects. Restart or refresh Codex if it does not discover the skill. You can also ask Codex's `$skill-installer` to install from this folder:

```text
$skill-installer https://github.com/BigSwingTempo/golf-p-positions/tree/main/skills/golf-p-positions
```

Then attach or provide the path to a swing video and ask Codex:

```text
$golf-p-positions Extract all 10 P positions from my golf swing video.
Return individual enhanced JPEGs and a vertical P1–P10 collage.
```

## Manual script usage

From the repository root:

```sh
python skills/golf-p-positions/scripts/swing.py prepare swing.mp4 work
```

Inspect the numbered contact sheets in `work/`. The agent (or a human) must identify the ten checkpoints and write the selected **1-based** frame indices to `work/selections.json`. The selections must contain P1 through P10 in chronological order. See [SKILL.md](skills/golf-p-positions/SKILL.md) for the definitions and JSON schema.

```sh
python skills/golf-p-positions/scripts/swing.py export work work/selections.json output
```

Use fresh working/output directories for each run. Optional flags include `--crop LEFT TOP RIGHT BOTTOM`, `--scale`, `--grid-tile-width`, and `--square-grid`. Use a common crop only when the golfer and club remain visible in all ten frames.

## Outputs

- `P01.jpg` through `P10.jpg` — individual enhanced photos
- `P1-P10.jpg` — labeled two-column, five-row collage
- `selection_manifest.json` — frame indices, timestamps when available, and output dimensions

## Limitations

- This is a proof of concept, not a validated biomechanical measurement system. Visual frame selection may be wrong, particularly near impact or when the club is blurred or obscured.
- It does not automatically trim a long recording or distinguish practice swings. Trim the recording to a single swing first.
- Upscaling increases pixel count, not the original captured detail.
- This preserves the captured camera angle; it does not perform 3D reconstruction or viewpoint correction.
- The tall collage may be cropped in X's timeline preview. Open the image to view the complete sequence.
- Use videos you have permission to process and share. The repository does not include third-party swing footage or frames.

The deterministic pipeline has been tested on the original 58-frame experiment. Independent model accuracy on new clips and across camera angles has not been benchmarked.

## Feedback

If you try it, share your results with Big Swing Tempo or open an issue. Please do not upload footage without permission.

## License

A license has not yet been selected by the repository owner. Public visibility alone does not grant an open-source license.
