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

Open the final collage and inspect every position for ordering, consistent crop, and clipped body/club. Confirm ten files and the selected timestamps in `selection_manifest.json`. If a selection is wrong, revise the JSON and re-export into a fresh directory. Return the individual images and collage using the delivery mode below. Mention source frame rate/resolution, output resolution, and any approximate positions. Do not claim that visual selection is mathematically verified or that the enhanced images are native higher-resolution captures. Do not use generated swing images as substitutes.

### Mobile ChatGPT delivery (required when using the phone workflow)

For ChatGPT on iPhone or Android, or when the user requests direct saving to their photo library, the primary deliverable is **11 individually rendered images in the conversation**: P1 through P10 in order, followed by the combined collage. Do not make the user ask for inline rendering separately.

1. Preserve the exported full-resolution JPEG files. Render those existing files using the user-visible code execution environment's image output facility, not a generative image tool. In a Python notebook environment, use Pillow and `IPython.display.display` to emit actual image outputs (not just print paths, return Markdown image syntax, or provide a ZIP).
2. Display in small batches (e.g. P1–P5, P6–P10, then the collage in a separate execution). If full-resolution images fail to render or are too large, make proportional display-only previews using Lanczos resampling, around 820 px wide for individual photos and at most 2052 px tall for the collage. Never overwrite or reduce the full-resolution exports.
3. Check that the execution actually returned visible image outputs, not just text or empty output. If a batch fails, retry with fewer images or smaller previews. Do not claim the pictures were rendered unless the output succeeded.
4. Provide the full-resolution JPEG file links as a secondary backup. Do not substitute links, Markdown-embedded images, a contact sheet, or a ZIP for the 11 separate rendered outputs when image rendering is available. Do not regenerate or recreate swing imagery.
5. Tell the user to tap or press and hold a rendered image and use Save Image / Save to Photos if available. The exact menu depends on the client. If the environment cannot render the images, explicitly disclose this and provide the full-resolution links with the phone's share-menu/Files fallback.

Example (adapt `out` to the actual export directory; run each batch separately in user-visible code execution):

```python
from pathlib import Path
from PIL import Image
from IPython.display import display

out = Path("/path/to/output")

def show_photo(path, max_width=820, max_height=2052):
    with Image.open(path) as source:
        preview = source.convert("RGB")
        preview.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
        display(preview)

# Execution 1
for i in range(1, 6):
    print(f"P{i}")
    show_photo(out / f"P{i:02d}.jpg")

# Execution 2
for i in range(6, 11):
    print(f"P{i}")
    show_photo(out / f"P{i:02d}.jpg")

# Execution 3
print("P1–P10 collage")
show_photo(out / "P1-P10.jpg")
```

This is an agent-side delivery step, not a change to the frame-extraction script. The app may save a rendered preview rather than the original full-resolution JPEG; use the backup file links when original pixel dimensions matter.

### Desktop / Codex delivery

Return the output directory and individual image paths, the collage, and the selection manifest. Include image previews when supported or requested. The mandatory mobile rendering procedure above does not apply to ordinary desktop file-based delivery.
