---
name: golf-p-positions
description: Extract the ten golf swing checkpoints P1–P10 from a user-provided swing video, using numbered contact sheets and multimodal visual reasoning, then export consistent, sharpened, upscaled stills and a labeled swing collage. Can also draw a clubface check (open, neutral or closed) or swing-plane lines with on-plane labels on down-the-line footage, only when explicitly requested and confirmed after a warning about its limitations. Use for requests to extract or share golf swing positions, not for general swing coaching or generated swing imagery.
---

# Golf P-position extraction

Use this skill for a short video containing one complete golf swing. Preserve the actual captured body, club, camera angle and sequence. The agent selects frames visually; scripts do the deterministic processing. Do not use generative image tools, pose estimation, automatic swing segmentation, or 3D viewpoint reconstruction for this workflow.

## Requirements

Python 3 with Pillow (`python -m pip install Pillow`), FFmpeg and FFprobe on PATH, and an agent that can inspect images. Run commands using the path to this skill's `scripts/swing.py`. Use a fresh working directory for each video; do not overwrite the source.

### Source access and execution

Use the installed or attached skill files when available. In ordinary chat, do not require cloning a repository or installing a local skill. If the execution environment cannot download GitHub files, try the agent's web retrieval tools using the repository page, these raw URLs, or the public GitHub contents API:

- https://raw.githubusercontent.com/BigSwingTempo/golf-p-positions/main/skills/golf-p-positions/SKILL.md
- https://raw.githubusercontent.com/BigSwingTempo/golf-p-positions/main/skills/golf-p-positions/scripts/swing.py

Review the complete source and transfer the inspected Python script into the execution environment verbatim; do not write a substitute implementation. If retrieval is incomplete or the necessary video, dependencies, execution or visual inspection are unavailable, report the specific blocker. A failure to access an optional delivery tool must not stop processing when other suitable tools work. Check capabilities as needed; use any available code execution and actual image inspection for steps 1–4, independent of user-visible rendering.

## Optional checks: warn and confirm first

When the user asks for the clubface check or the swing-plane check, at any point in the conversation, your next response must be the warning below. Send it before you decode the video, mark points or do any other work on the request. Leave out the clubface or swing-plane line if they did not ask for that check, then stop and wait for their reply. The request is not confirmation, even if it names the flags or comes from a prepared prompt.

> Before I start, please note these limitations:
>
> - **Clubface check:** this may only work on videos of the highest quality with a high frame rate. On other footage, positions are likely to come back as unreadable or too close to call.
> - **Swing-plane check:** this is only reliable if the camera stays still from address to finish. Setting up or picking up the camera outside the swing doesn't matter. If I suspect small movement, you still get results, with a warning on the images. If the movement is large or obvious, I will stop the plane analysis and explain why. If nothing fixed is visible to compare, such as when hitting into a plain screen or net, you still get results, with a warning that I couldn't check.
> - **Footage and results:** this needs down-the-line footage, and the results are 2D visual checks, not true 3D measurements or coaching advice.
>
> Do you want to proceed?

Run a check only after a clear yes to it, and ask only once per check for each video. If the user accepts one check, run only that one. If they decline or their answer is unclear, do not run the check, and carry on with anything else they asked for, such as the standard photos.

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

### Optional clubface check (`--clubface`)

**This is off by default.** A standard run produces only the ten images, the collage and the selection manifest. Do not mark points, run this check or offer a verdict unless the user explicitly asks for `--clubface`, clubface lines or an open/closed check, and then says yes to the [warning](#optional-checks-warn-and-confirm-first). It adds a separate `clubface` folder inside the output directory and does not change the clean images. It supports down-the-line footage only: if the clip is from another angle, tell the user and skip it.

The result is a 2D image angle compared with a body line, not a true 3D clubface angle. You mark points; the script calculates every angle and label. Never state or change a verdict yourself, and never adjust points to reach a particular result.

| Position | Reference line to mark | Result |
|---|---|---|
| P2, P6 | Spine: mid-hip to base of neck | Open, neutral, closed or too close to call |
| P4 | Lead forearm: elbow to wrist | Open, neutral, closed or too close to call |
| P1, P7 | None: do not mark | Always "not measurable", because the face points away from the camera and the ground angle is foreshortened |
| P3, P5 | None: do not mark | Always "not measurable", because the shaft can lie flat to the camera, where turning the face barely moves the line in the image and the direction can reverse |
| P8, P9, P10 | None: do not mark | No label |

**Read coordinates from a grid.** Do not estimate them from contact sheets or exports. Use each position's source frame number from `selections.json`. Coordinates are source-frame pixels, including when the export used `--crop`. Look at the whole frame first, then enlarge the clubhead and the reference line separately:

```sh
python scripts/swing.py zoom /path/to/workdir FRAME /path/to/workdir/zoom/p2-full.png
python scripts/swing.py zoom /path/to/workdir FRAME /path/to/workdir/zoom/p2-head.png --box LEFT TOP RIGHT BOTTOM
```

`zoom` will not overwrite an existing file, so give each image a new name.

**Mark the clubface** from heel to toe, using the leading edge if it is clearly visible and otherwise the head's heel-to-toe outline. A clearly identified sole edge can stand in for the leading edge, because the two run roughly parallel. Mark a position as unreadable if the heel or toe is hidden, blurred or blended into the background, if you cannot tell which edge you are looking at, or if you cannot tell which way the head is oriented. The script's error estimate only covers pixel precision, so a guessed point can produce a confident, wrong verdict. Do not mistake a sunlit shaft crossing the head for the leading edge; a stripe that lines up with the hands is probably the shaft.

Write `annotations.json` with an entry for each of P2, P4 and P6, and no others (numbers are illustrative only). `handedness` is how the golfer appears in the video, so a mirrored video of a right-handed golfer is `left`:

```json
{
  "handedness": "right",
  "view": "down_the_line",
  "positions": {
    "P2": {"clubface": {"heel": [273, 389], "toe": [287, 372]}, "reference": {"start": [175, 360], "end": [228, 275]}},
    "P4": {"status": "unreadable", "reason": "Clubhead blends into the dark trees"},
    "P6": {"status": "unreadable", "reason": "Hosel hidden behind the forearm"}
  }
}
```

Then export with the marks, using a new, empty output directory. If the marks have a mistake, the script stops before writing anything:

```sh
python scripts/swing.py export /path/to/workdir /path/to/workdir/selections.json /path/to/output --clubface /path/to/workdir/annotations.json
```

`--neutral-tolerance` sets the neutral band in degrees (default 3). `--point-error` sets the assumed marking precision in source pixels (default 1). Both work only with `--clubface`, and are recorded in `clubface/clubface_manifest.json` along with each position's result.

**How results are decided.** Open means the clubface line is rotated from the reference toward vertical in the image, and closed means rotated toward horizontal. The script combines the estimated error of both lines. It says neutral or open/closed only when the whole error range is on one side of the neutral boundary, and otherwise says too close to call. On low-resolution clips, a neutral result may be impossible; report that rather than working around it.

**Verify and report.** Open every image in the `clubface` folder and confirm the lines sit on the clubhead and the body, and that the caption band does not hide them. Report each result as a 2D visual check. Do not present these results as coaching advice or as a measurement of true face angle.

### Optional swing-plane check (`--plane`)

**This is off by default.** Do not mark points, run this check or offer a verdict unless the user explicitly asks for `--plane`, plane lines or an on-plane check, and then says yes to the [warning](#optional-checks-warn-and-confirm-first). It adds a separate `plane` folder and does not change the clean images or the `clubface` folder; both flags can be used together. It supports down-the-line footage only.

**The camera should not move during the swing.** Two lines are fixed from address in source pixels and drawn on all ten frames, so they only mean something if the camera is still. Only the swing counts: check the selected P1 to P10 frames, and ignore any camera handling before P1 or after P10, such as setting the camera up or picking it back up.

Before marking the swing, mark the address points and compare a fixed feature (a tree, a post, a horizon edge, or indoors a net frame, screen edge, mat edge or floor line) across all ten selected frames. Do not use anything that can move, such as a net or screen reacting to the ball. Record what you find as `camera` in `plane.json`, and let the script decide the outcome:

| `camera` entry | Use it when | Outcome |
|---|---|---|
| `{"feature": "net frame", "shift_px": 6, "frames": ["P3", "P6"]}` | A fixed feature is visible. Give its largest shift in source pixels, 0 if none, and the two positions it is furthest apart between, earlier one first | Up to 2 px: no warning. Above that: a warning. From 5% of club length: aborted |
| `{"status": "no_fixed_feature"}` | Nothing fixed is visible, such as a plain screen or net filling the background | A warning that movement could not be checked |
| `{"status": "obvious_movement", "reason": "The camera pans to follow the ball"}` | The camera clearly moves during the swing but the shift cannot be measured, such as a pan, a zoom, hand-held shake or the feature leaving the frame | Aborted |

If the movement looks large or obvious, you can write `"positions": {}` rather than marking P2–P6. If the script does not abort, it stops with nothing written and asks for the marks.

**A warning** appears on every image and collage tile in the `plane` folder, and as `camera.warning` in `plane/plane_manifest.json`. Start the plane report with that text and say the results may not be accurate. Never leave it out or soften it, and never adjust `shift_px` to reach a particular outcome: the script's error range does not include camera movement, so a label can look certain and still be wrong.

**An abort** gives no plane results. The `plane` folder holds only `plane_manifest.json`, with the reason. The standard photos and any clubface check are still written, because they do not depend on a still camera. Tell the user: "I stopped the swing-plane check because the camera moved during the swing: [reason from the manifest]. There are no plane results. Your standard photos and any clubface results are not affected."

The lines show the plane edge-on only when the camera is behind the ball on the target line, at about hand height; a camera behind the hands or low to the ground shifts points closer to the camera, most of all the clubhead at P2 and P6. Mention the camera position when you report.

The result is a 2D position in the image against lines set at address, not a 3D swing plane. You mark points; the script calculates every distance and label. Never state or change a verdict yourself, and never adjust points to reach a particular result. Distances are in percent of the club length at address (ball to butt end, in the image), so they do not depend on resolution.

| Position | Points to mark | Result |
|---|---|---|
| P1 | `address`: `ball`, `butt` (grip end), `neck` (base of neck), `toes` (front of the toes, at ground level) | Sets the shaft plane (ball through butt, white) and the shoulder plane (ball through base of neck, pink) |
| P2 | `clubhead` (middle of the head) | Above the shaft plane = outside, below = inside, otherwise on plane |
| P3 | `hosel`, `butt`: two points on the shaft's centre line | Where the shaft, extended past the butt, meets the ground line: inside the toes = steep, between toes and ball = on plane, beyond the ball = flat |
| P4 | `hands` (middle of the grip in the hands) | Above the shoulder plane, between the planes, or below the shaft plane |
| P5 | `hosel`, `butt` | As P3, but beyond the ball = shallow |
| P6 | `clubhead` | Above the shaft plane = steep, below = shallow, otherwise on plane |
| P7–P10 | None | Lines drawn, no label |

Read coordinates with `zoom`, exactly as for the clubface check. If the ball is hidden at address, use the middle of the clubhead's leading edge. If the very end of the grip is hidden in the hands, use a point on the grip's centre line just outside the hands; any two well-separated points on the shaft's centre line define its direction. At P3 and P5, mark the hosel rather than the middle of the clubhead, because the head sits off the shaft line. Mark a position unreadable if a point is hidden or blurred beyond locating it. If an address point cannot be read, skip the whole plane check.

Write `plane.json` with the address points, the camera entry and an entry for each of P2–P6, and no others (numbers are illustrative only):

```json
{
  "handedness": "right",
  "view": "down_the_line",
  "address": {"ball": [386, 528], "butt": [237, 400], "neck": [245, 272], "toes": [242, 560]},
  "camera": {"feature": "fence post", "shift_px": 1, "frames": ["P1", "P10"]},
  "positions": {
    "P2": {"clubhead": [280, 385]},
    "P3": {"hosel": [99, 154], "butt": [200, 295]},
    "P4": {"hands": [185, 252]},
    "P5": {"status": "unreadable", "reason": "Shaft lost in motion blur"},
    "P6": {"clubhead": [202, 342]}
  }
}
```

Then export into a new, empty directory. If the marks have a mistake (for example the ball on the wrong side of the toes for the stated handedness, or hosel and butt swapped), the script stops before writing anything:

```sh
python scripts/swing.py export /path/to/workdir /path/to/workdir/selections.json /path/to/output --plane /path/to/workdir/plane.json
```

`--plane-tolerance` sets the on-plane band for P2, P4 and P6 in percent of club length (default 5). P3 and P5 use the toes and ball as their band. `--point-error` is shared with the clubface check. As there, a label is given only when the whole estimated error range is on one side of a boundary; otherwise the result is too close to call. Settings and results are recorded in `plane/plane_manifest.json`.

**Verify and report.** Open every image in the `plane` folder. Confirm the white line runs up the shaft and the pink line through the base of the neck at P1, that the lines stay put against any fixed feature in every frame, that each mark sits on the clubhead, hands or shaft, and that the camera warning band, if any, does not hide them. If this reveals movement you did not record, correct `camera` in `plane.json` and export again into a new, empty directory. Report each result as a 2D visual check with the camera position caveat. Do not present the labels as coaching advice: for example, many good players look shallow at P5.

### Mobile ChatGPT delivery (preferred; attempt after validated export)

For the phone workflow (or any request to save directly to Photos), the preferred output is a sequence of **11 actual user-visible image outputs**: P1 through P10 individually, then the collage. Download links, Markdown image syntax, a ZIP, or files created on disk are not evidence of inline rendering, but are valid fallback delivery. An image inspected privately by the agent is not necessarily visible to the user.

**Complete extraction, visual selection, export and validation before attempting inline rendering.** Use any available suitable execution and image-inspection tools for processing. A missing or failing user-visible Python tool must not prevent those steps. After export, use user-visible Python or an equivalent tool that actually emits images to the conversation, if available. Do not mistake private image inspection for user-visible rendering or use generative image tools. If inline rendering fails after reasonable retries, deliver validated files via individual links and a ZIP instead.

#### Render one image first, then render the remainder

Use the existing exported JPEGs. Run the following in a user-visible Python notebook or equivalent tool that actually emits image outputs to the conversation. Adapt the output directory and filenames to the actual files. This example uses the standard export names.

```python
from pathlib import Path
from PIL import Image
from IPython.display import display

out = Path("/path/to/output")

def render_photo(path, max_width=820, max_height=2052):
    with Image.open(path) as source:
        preview = source.convert("RGB")
        preview.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
        display(preview)

# First execution: prove that an image output is emitted.
print("P1")
render_photo(out / "P01.jpg")
```

Check the returned execution result. It must contain actual image output, not just the label P1, a path, a file attachment, or a successful exit status. If the result is empty or text-only, retry in the user-visible image-display tool with a smaller preview, e.g. 640 px wide and 1600 px tall. If possible, use an alternative user-visible image display method. Do not mistake successful file creation for successful rendering.

Once the first image output succeeds, execute separate calls for the remaining images. Small batches are acceptable only if every image in the batch appears in the output; otherwise retry individually.

```python
# Separate execution after P1 has rendered:
for i in range(2, 6):
    print(f"P{i}")
    render_photo(out / f"P{i:02d}.jpg")
```

```python
# Separate execution:
for i in range(6, 11):
    print(f"P{i}")
    render_photo(out / f"P{i:02d}.jpg")
```

```python
# Separate execution for the tall collage:
print("P1–P10 collage")
render_photo(out / "P1-P10.jpg", max_width=820, max_height=2052)
```

If using separate notebook sessions, repeat the imports, path, and render function as needed. Keep the full-resolution exports unchanged. The smaller previews are deliberately used to avoid image-output size failures; a saved preview may have fewer pixels than the original JPEG.

#### Completion criteria

- Confirm the tool responses contain all ten individual image outputs and the collage before saying that the images have been displayed. Retry missing outputs only; no need to reprocess the video.
- If previews rendered, finish with a short instruction to tap or press and hold the rendered photos and choose Save Image / Save to Photos, if available. In chat, provide full-resolution individual JPEG links, the collage, and a ZIP containing all eleven JPEGs and the selection manifest where file delivery is supported. Keep these separate from the inline rendering step.
- The model cannot inspect the user's iPhone interface or guarantee a particular save menu. If the client suppresses tool images, or no user-visible rendering tool is available, state that direct inline rendering could not be confirmed in this session. Provide the existing JPEG links and explain the share-menu or Files-to-Photos fallback. Never claim that direct saving succeeded merely because a file was exported. Report which processing and delivery steps succeeded, any nonfatal retrieval or execution errors and any remaining limitations.

#### Recovery without reprocessing

If the user says they only see file links, immediately attempt the rendering procedure above on the previously exported JPEGs. Start with P1 alone at a display-friendly size, check its actual image output, and continue with the remaining images. Do not regenerate images or re-extract frames. If rendering is unavailable after reasonable attempts, explain the limitation and provide the existing downloads rather than aborting.

### Other chat delivery (including Claude Chat)

Use the same validated exports. Provide downloadable individual JPEGs, the collage, and a ZIP with the selection manifest where supported. Inline previews are optional unless requested. Report unavailable tools and approximate positions. No local installation is required for an ordinary chat session that can retrieve and execute the complete source.

### Desktop / Codex delivery

Return the output directory and individual image paths, the collage, and the selection manifest. Include image previews when supported or requested. The mandatory mobile rendering procedure above does not apply to ordinary desktop file-based delivery.
