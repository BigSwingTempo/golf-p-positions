---
name: golf-p-positions
description: Extract the ten golf swing checkpoints P1–P10 from a user-provided swing video, using numbered contact sheets and multimodal visual reasoning, then export consistent, sharpened, upscaled stills and a labeled swing collage. Use for requests to extract or share golf swing positions, not for swing coaching or generated swing imagery.
---

# Golf P-position extraction

Use this skill for a short video containing one complete golf swing. Preserve the actual captured body, club, camera angle and sequence. The agent selects frames visually; scripts do the deterministic processing. Do not use generative image tools, pose estimation, automatic swing segmentation, or 3D viewpoint reconstruction for this workflow.

## Requirements

Python 3 with Pillow (`python -m pip install Pillow`), FFmpeg and FFprobe on PATH, and an agent that can inspect images. Run commands using the path to this skill's `scripts/swing.py`. Use a fresh working directory for each video; do not overwrite the source.

## 1. Decode and index

Run:

```sh
python scripts/swing.py prepare /path/to/swing.mp4 /path/to/workdir
```

The script probes the video, decodes the first video stream to lossless PNGs in presentation order (one per decoded frame), creates numbered contact sheets, and records frame indices and presentation timestamps where available in `manifest.json`. Frame numbering starts at 1. The original experiment was a 30 FPS, 58-frame clip. For long or multi-swing videos, request a trimmed single-swing clip or an explicit time range before proceeding; automatic segmentation is outside this skill.

## 2. Visually identify the P positions

Open the actual `contact_*.jpg` images using the available image-inspection capability. Do not merely read filenames or assume equal spacing between checkpoints. Follow the chronological motion of the golfer, hands and club. Use the definitions below; check adjacent original PNG frames at full resolution, especially near transition and impact. If uncertain, inspect a larger contact sheet or individual neighboring frames. Do not select positions using elapsed time alone. Do not invent a frame when the position is missing or obscured; disclose the limitation and ask for a better clip if necessary. A checkpoint may be approximate when it falls between recorded frames.

| Position | Visual checkpoint |
|---|---|
| P1 | Address, stable setup before takeaway |
| P2 | Club shaft approximately parallel to ground, backswing |
| P3 | Lead arm approximately parallel to ground, backswing |
| P4 | Top of backswing / transition |
| P5 | Lead arm approximately parallel to ground, downswing |
| P6 | Club shaft approximately parallel to ground, downswing |
| P7 | Impact, or closest captured frame to ball contact |
| P8 | Club shaft approximately parallel to ground, follow-through |
| P9 | Lead arm approximately parallel to ground, follow-through |
| P10 | Established finish |

The lead arm is the left arm for a right-handed golfer and right arm for a left-handed golfer. Perspective and occlusion may make exact angles ambiguous. Verify the swing phase as well as apparent alignment. Use visible club motion and ball movement for impact where possible. Select ten strictly increasing source frame indices, with P1 before P2 and so on. If the footage cannot support all ten, do not silently substitute misleading frames.

Write the selections as `selections.json` in the working directory, using the shape below (numbers are illustrative only, never reuse them without inspecting the current clip):

```json
{"P1":10,"P2":20,"P3":23,"P4":30,"P5":33,"P6":35,"P7":36,"P8":38,"P9":39,"P10":54}
```

## 3. Format, enhance and export

```sh
python scripts/swing.py export /path/to/workdir /path/to/workdir/selections.json /path/to/output
```

By default, preserve the entire source frame with identical dimensions across all positions. If the clip has unnecessary borders, choose a single crop in source pixels that works for every selected frame; supply `--crop left top right bottom`. Inspect all ten before applying it; do not cut off the club or body. Never independently zoom or move each frame unless the user explicitly requests it.

The script exports ten individual JPEGs (`P01.jpg`–`P10.jpg`) at 3× source/cropped width and height, using Lanczos resampling and moderate unsharp masking, matching the original enhancement approach. It creates a vertical two-column, five-row collage with only P1–P10 labels, minimal gutters, no header or descriptions. The collage keeps the common frame aspect ratio by default. For the original square-tile social layout, use `--square-grid` only after verifying that a common centered square crop retains important swing geometry. `--grid-tile-width 816` matches the original collage tile width. Upscaling increases pixel count (9× by default), not captured detail.

## 4. Verify and deliver

Open the final collage and inspect every position for ordering, consistent crop, and clipped body/club. Confirm ten files and the selected timestamps in `selection_manifest.json`. If a selection is wrong, revise the JSON and re-export into a fresh directory. Return the individual images and collage, ideally using inline image previews (for direct iPhone photo saving when the client supports it) as well as file links. Mention source frame rate/resolution, output resolution, and any approximate positions. Do not claim that visual selection is mathematically verified or that the enhanced images are native higher-resolution captures. Do not use generated swing images as substitutes.
