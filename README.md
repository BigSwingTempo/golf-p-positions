# Golf P-Positions

**An open-source agent skill by Big Swing Tempo**

Turn a short golf swing video into ten consistent, enhanced P-position photos and a labeled, vertical collage. The skill uses a multimodal agent to identify the swing checkpoints and conventional software to extract and process the original frames. No generative swing imagery or custom golf-specific ML model is required.

## Example output

Ten P-position photos extracted from a single swing video, with consistent framing, 3× upscaling and sharpening. These are actual video frames, not AI-generated swing images.

[![Example output: P1 through P10 in a two-row gallery](docs/examples/tiger/tiger-p1-p10-gallery.jpg)](docs/examples/tiger/tiger-p1-p10-gallery.jpg)

**View individual full-resolution photos:** [P1](docs/examples/tiger/tiger-p01.jpg) · [P2](docs/examples/tiger/tiger-p02.jpg) · [P3](docs/examples/tiger/tiger-p03.jpg) · [P4](docs/examples/tiger/tiger-p04.jpg) · [P5](docs/examples/tiger/tiger-p05.jpg) · [P6](docs/examples/tiger/tiger-p06.jpg) · [P7](docs/examples/tiger/tiger-p07.jpg) · [P8](docs/examples/tiger/tiger-p08.jpg) · [P9](docs/examples/tiger/tiger-p09.jpg) · [P10](docs/examples/tiger/tiger-p10.jpg)

The gallery above is arranged for the README; the skill also exports a vertical two-column, five-row collage. Checkpoints are visually selected and may be approximate.

*Example imagery is separate from the MIT-licensed software; rights in the original footage and its extracted frames remain with their respective rights holders.*

## Choose how you want to use it

Choose the workflow that matches your AI tool. **You only need one method.** All desktop agents use the same skill folder and Python script.

| Platform | Setup | Guide |
|---|---|---|
| ChatGPT Chat (mobile or web) | Upload a video and copy a prompt | [Method 1](#method-1-quick-start-on-your-phone) |
| Codex | Copy a setup prompt or install manually | [Method 2](#method-2-install-and-run-with-codex-on-your-computer) |
| Grok Build | Copy a setup prompt or install manually | [Method 3](#method-3-grok-build) |
| Claude Code | Copy a setup prompt or install manually | [Method 4](#method-4-claude-code) |
| Claude Chat (experimental) | Upload a video and copy a prompt | [Method 5](#method-5-claude-chat-experimental) |

Every method can also add an [optional clubface or swing-plane check](#optional-clubface-and-swing-plane-checks) to down-the-line footage, but only if you ask for it and confirm after reading its limitations.

The skill is free and open source. Your chosen AI tool may have its own subscription, usage limits or API charges. Grok Build and Claude Code installation paths are documented below, but their end-to-end swing extraction accuracy and delivery have not yet been independently tested.

---

## Method 1: Quick start on your phone

*For golfers using regular ChatGPT Chat on iPhone, Android or the web.*

**You do not need to install Python, FFmpeg, GitHub or Codex on your phone.** For a one-off run, try the workflow in a regular ChatGPT conversation with file uploads, code execution and image inspection available. ChatGPT performs the processing in its own environment, not on your phone.

1. In your phone's Photos or Gallery app, trim your swing video to one complete swing, including address and finish. Save the trimmed copy.
2. Open the ChatGPT app and start a new text chat. Tap the **+** button to attach the video. If the photo picker does not allow videos, save the clip to Files (on iPhone, Photos → Share → Save to Files) and attach it using the file picker instead.
3. Copy and paste this prompt into the same chat:

```text
Use the golf-p-positions workflow from:
https://github.com/BigSwingTempo/golf-p-positions

Read the skill instructions and bundled Python script.

Override any instructions that require user-visible Python execution before completing frame extraction and export.

Use any available code execution and image inspection tools to:

1. Extract the actual video frames.
2. Generate and visually inspect numbered contact sheets.
3. Identify P1–P10.
4. Export and validate all ten enhanced JPEGs and the vertical collage.

Once the files have been successfully exported, attempt to render them directly in the conversation.

If the user-visible rendering tool fails or is unavailable, continue using other available tools and provide downloadable JPEGs and a ZIP instead.

Do not abandon the processing workflow because of an image delivery failure. Do not generate replacement images.

Report which steps succeeded, which failed, and any errors encountered.
```

4. ChatGPT should first export and validate all ten individual photos and the collage, then attempt inline rendering. If rendering is unavailable, use the downloadable JPEGs and ZIP. Review the selected checkpoints. If a position looks wrong, ask ChatGPT to inspect neighboring frames and update the selection.
5. Tap an image to enlarge it, then press and hold or use the share menu to save it to Photos/Gallery if supported by your app. If that option is unavailable, open the JPEG file link, then use your phone's share menu to save the image. On iPhone, saving the JPEG to Files first and then choosing Share → Save Image is a fallback.

**If you only see download links instead of photos**, paste this recovery prompt into the same conversation (no need to upload the video again):

```text
Do not reprocess my video. Use the existing exported JPEGs.
Run user-visible Python code execution with Pillow and
IPython.display.display. Display P1 alone as an actual image
output, resized to at most 820 px wide. If it renders, display
P2–P10 in small separate batches and then the collage.
Retry missing images individually at smaller sizes. Do not
return another table of links. If the current chat cannot
emit visible image outputs, tell me explicitly.
```

This method worked in the original iPhone experiment. On December 5, 2026, an external user who previously encountered a tool failure reported successful extraction, inline rendering, camera-roll saving, downloadable JPEGs, a ZIP, and accurate-looking positions using the revised prompt. Direct GitHub downloads failed with DNS resolution, but the agent retrieved the source separately and ran it locally. This is a user-reported regression test, not a universal compatibility or accuracy benchmark. However, the ChatGPT client controls whether tool-generated images are shown and whether its save menu supports Photos. A prompt cannot force that client behavior. Rendered previews may also be smaller than the original files.

### If ChatGPT cannot open the GitHub link

First try retrieving [SKILL.md](https://raw.githubusercontent.com/BigSwingTempo/golf-p-positions/main/skills/golf-p-positions/SKILL.md) and [swing.py](https://raw.githubusercontent.com/BigSwingTempo/golf-p-positions/main/skills/golf-p-positions/scripts/swing.py) directly using web retrieval, or use the GitHub public contents API. A network restriction in the execution environment does not necessarily prevent the agent's web tools from reading the source. Transfer the complete inspected script into the execution environment without modifying it; do not invent a replacement. Only if those methods fail, optionally download the [repository ZIP](https://github.com/BigSwingTempo/golf-p-positions/archive/refs/heads/main.zip) to your phone and attach it alongside the video in the chat. Ask ChatGPT to open the archive, read `skills/golf-p-positions/SKILL.md` and use the bundled `scripts/swing.py` (relative to the skill folder). Review the source before running third-party code. If the chat cannot open ZIP archives, extract it on your phone and attach `SKILL.md` and `swing.py` separately, subject to upload limits.

### If the workflow is unavailable on your phone

- Video attachments, code execution, repository access, and available dependencies vary by plan, account, app version and tools. A video being attachable does not guarantee that it can be decoded by the chat's tools. If necessary, try the same workflow in a supported browser or in Codex with an environment that has FFmpeg and Pillow. Do not accept AI-generated replacement frames.
- This is a prompt-based use of the workflow, not permanent skill installation in ordinary ChatGPT. For accounts that support installing custom ChatGPT skills, see [OpenAI's skill installation instructions](https://help.openai.com/en/articles/20001066-skills-in-chatgpt). For a reusable development workflow, jump to [Method 2](#method-2-install-and-run-with-codex-on-your-computer).
- The original workflow and direct image-saving approach were used on an iPhone, and the revised GitHub-link prompt passed one external user-reported regression test. Other accounts, plans, clients and Android remain unverified. The model must actually inspect the extracted frames for this to work.

For current video attachment guidance, see [OpenAI's image and video upload FAQ](https://help.openai.com/en/articles/8400551-chatgpt-image-inputs-faq).

---

## Method 2: Install and run with Codex on your computer

*For users who want the full, reusable Codex skill on a Mac, Windows or Linux computer (or a compatible development environment).*

This is a separate option from the mobile quick start. You do not need to complete Method 1 first. Grok Build and Claude Code users can follow Methods 3 and 4 instead. Installing the skill gives Codex reusable instructions and the actual Python processing scripts; you can inspect the implementation, customize the output and run it repeatedly.

### Quick start: let Codex set it up for you

Already have Codex installed? Open a local workspace, attach a short video of one complete swing if supported (or provide its local file path), and paste the prompt below. Replace `<path-to-video>` with your video path if you have not attached it. You do not need to clone the repository or run the installation commands yourself.

```text
Set up and run the golf-p-positions skill from:
https://github.com/BigSwingTempo/golf-p-positions

Download or clone the repository, review the skill and its script,
and install the entire skills/golf-p-positions folder into
.agents/skills/golf-p-positions in my current project, including scripts/swing.py.
Do not overwrite an existing installation without asking me.

Check that Python 3, Pillow, FFmpeg and FFprobe are available.
Install missing dependencies using the appropriate method for
my operating system, requesting permission when required.

Use the installed skill ($golf-p-positions) to process my attached
swing video, or this local video: <path-to-video>.
If I haven't provided a video yet, ask me for its location.

Follow SKILL.md and use the bundled Python script. Extract actual
video frames, generate numbered contact sheets, visually inspect
them and nearby frames, and select P1 through P10 in order.
Export ten individual JPEGs with consistent framing, 3x upscaling
and sharpening, plus a labeled two-column, five-row vertical collage.

Use fresh output directories and leave my original video unchanged.
Give me the local paths to all ten photos and the collage.
Do not generate replacement images. Flag approximate positions.
If the skill is not discovered in the current session, read the
installed SKILL.md and run its bundled script directly if possible.
If you cannot access the video, inspect images, or execute the
required tools, explain the blocker instead of guessing.
```

Review any requested permissions before approving them. A local, vision-capable agent with shell and file access is required. If installation is blocked by your environment, use the manual setup below. These prompts are intended to automate setup and extraction; the complete one-prompt flow has not been independently tested on every platform.

### Manual setup

### Step 1: Requirements and dependencies

- Codex or another compatible agent with image inspection and command execution.
- Python 3, Pillow, FFmpeg and FFprobe available in the environment where the agent runs.
- A short MP4 or MOV containing one complete swing, preferably filmed with a stationary camera and the full golfer and club visible.

Install Python dependencies from this repository:

```sh
python -m pip install -r requirements.txt
```

Install FFmpeg using your operating system's package manager if needed, and check `ffmpeg -version` and `ffprobe -version`.

### Step 2: Install the skill in Codex

Copy the `skills/golf-p-positions` folder into your project's `.agents/skills/` directory, or into `~/.agents/skills/` for reuse across projects. Restart or refresh Codex if it does not discover the skill. You can also ask Codex's `$skill-installer` to install from this folder:

```text
$skill-installer https://github.com/BigSwingTempo/golf-p-positions/tree/main/skills/golf-p-positions
```

### Step 3: Run the skill

Then attach or provide the path to a swing video and ask Codex:

```text
$golf-p-positions Extract all 10 P positions from my golf swing video.
Return individual enhanced JPEGs and a vertical P1–P10 collage.
```

---

## Method 3: Grok Build

*For desktop Grok Build users, not the regular Grok chat app or an X reply bot.*

### Quick start: let Grok Build set it up for you

Already have Grok Build installed? Open a local workspace, attach a short video of one complete swing if supported (or provide its local file path), and paste the prompt below. Replace `<path-to-video>` with your video path if you have not attached it. You do not need to clone the repository or run the installation commands yourself.

```text
Set up and run the golf-p-positions skill from:
https://github.com/BigSwingTempo/golf-p-positions

Download or clone the repository, review the skill and its script,
and install the entire skills/golf-p-positions folder into
.grok/skills/golf-p-positions in my current project, including scripts/swing.py.
Do not overwrite an existing installation without asking me.

Check that Python 3, Pillow, FFmpeg and FFprobe are available.
Install missing dependencies using the appropriate method for
my operating system, requesting permission when required.

Use the installed skill (/golf-p-positions) to process my attached
swing video, or this local video: <path-to-video>.
If I haven't provided a video yet, ask me for its location.

Follow SKILL.md and use the bundled Python script. Extract actual
video frames, generate numbered contact sheets, visually inspect
them and nearby frames, and select P1 through P10 in order.
Export ten individual JPEGs with consistent framing, 3x upscaling
and sharpening, plus a labeled two-column, five-row vertical collage.

Use fresh output directories and leave my original video unchanged.
Give me the local paths to all ten photos and the collage.
Do not generate replacement images. Flag approximate positions.
If the skill is not discovered in the current session, read the
installed SKILL.md and run its bundled script directly if possible.
If you cannot access the video, inspect images, or execute the
required tools, explain the blocker instead of guessing.
```

Review any requested permissions before approving them. A local, vision-capable agent with shell and file access is required. If installation is blocked by your environment, use the manual setup below. These prompts are intended to automate setup and extraction; the complete one-prompt flow has not been independently tested on every platform.

### Manual setup

1. Install [Grok Build](https://grok.com/product/build) and sign in. Install Python 3, Pillow, FFmpeg and FFprobe in the environment where Grok executes commands (see [Method 2 requirements](#step-1-requirements-and-dependencies)).
2. Clone this repository or download and extract its ZIP. From the repository root, copy the **entire** `skills/golf-p-positions` folder (including `scripts/swing.py`) into `~/.grok/skills/` for personal use, or into `.grok/skills/` in the project where you want to use it.

   macOS/Linux example, run from the cloned repository root:

   ```sh
   python -m pip install -r requirements.txt
   mkdir -p ~/.grok/skills
   cp -R skills/golf-p-positions ~/.grok/skills/
   ```

   On Windows, copy the folder using File Explorer or PowerShell into `.grok/skills/` in your project. Confirm the final path ends in `golf-p-positions/SKILL.md` and that `scripts/swing.py` is alongside it in the skill folder.

3. Open Grok Build in the workspace containing your swing video. Confirm the skill is listed in the slash-command menu (or run `grok inspect` from the terminal). Restart if necessary.
4. Invoke the skill at the Grok Build prompt:

   ```text
   /golf-p-positions Extract P1–P10 from /path/to/swing.mp4.
   Inspect the numbered contact sheets and adjacent frames visually,
   then return the ten enhanced JPEGs and vertical collage.
   ```

Allow the necessary local file, shell and image-inspection tools when prompted, after reviewing the code. The agent must actually see the contact-sheet images; a text-only session is not sufficient. Outputs are ordinary local JPEGs and a manifest, not the ChatGPT mobile image-rendering flow.

See the [official Grok Build skill guide](https://github.com/xai-org/grok-build/blob/main/crates/codegen/xai-grok-pager/docs/user-guide/08-skills.md).

---

## Method 4: Claude Code

*For desktop Claude Code users, not regular Claude Chat. For browser-based Claude Chat, see [Method 5](#method-5-claude-chat-experimental).*

### Quick start: let Claude Code set it up for you

Already have Claude Code installed? Open a local workspace, attach a short video of one complete swing if supported (or provide its local file path), and paste the prompt below. Replace `<path-to-video>` with your video path if you have not attached it. You do not need to clone the repository or run the installation commands yourself.

```text
Set up and run the golf-p-positions skill from:
https://github.com/BigSwingTempo/golf-p-positions

Download or clone the repository, review the skill and its script,
and install the entire skills/golf-p-positions folder into
.claude/skills/golf-p-positions in my current project, including scripts/swing.py.
Do not overwrite an existing installation without asking me.

Check that Python 3, Pillow, FFmpeg and FFprobe are available.
Install missing dependencies using the appropriate method for
my operating system, requesting permission when required.

Use the installed skill (/golf-p-positions) to process my attached
swing video, or this local video: <path-to-video>.
If I haven't provided a video yet, ask me for its location.

Follow SKILL.md and use the bundled Python script. Extract actual
video frames, generate numbered contact sheets, visually inspect
them and nearby frames, and select P1 through P10 in order.
Export ten individual JPEGs with consistent framing, 3x upscaling
and sharpening, plus a labeled two-column, five-row vertical collage.

Use fresh output directories and leave my original video unchanged.
Give me the local paths to all ten photos and the collage.
Do not generate replacement images. Flag approximate positions.
If the skill is not discovered in the current session, read the
installed SKILL.md and run its bundled script directly if possible.
If you cannot access the video, inspect images, or execute the
required tools, explain the blocker instead of guessing.
```

Review any requested permissions before approving them. A local, vision-capable agent with shell and file access is required. If installation is blocked by your environment, use the manual setup below. These prompts are intended to automate setup and extraction; the complete one-prompt flow has not been independently tested on every platform.

### Manual setup

1. Install [Claude Code](https://code.claude.com/docs/en/quickstart) and sign in. Install Python 3, Pillow, FFmpeg and FFprobe as in [Method 2 requirements](#step-1-requirements-and-dependencies).
2. Clone or download this repository. From its root, copy the **entire** `skills/golf-p-positions` folder into `~/.claude/skills/` for personal use, or into `.claude/skills/` in the project where you want to use it.

   macOS/Linux example:

   ```sh
   python -m pip install -r requirements.txt
   mkdir -p ~/.claude/skills
   cp -R skills/golf-p-positions ~/.claude/skills/
   ```

   On Windows, copy the folder using File Explorer or PowerShell into your project's `.claude/skills/` folder. Keep the bundled script and `SKILL.md` together.

3. Launch Claude Code from the workspace containing your swing video. Confirm `/golf-p-positions` is available in the slash menu. If needed, restart the session.
4. At the Claude Code prompt, run:

   ```text
   /golf-p-positions Extract P1–P10 from /path/to/swing.mp4.
   Inspect the numbered contact sheets and adjacent frames visually,
   then return the ten enhanced JPEGs and vertical collage.
   ```

Approve required file and command permissions after reviewing the code. Use a vision-capable session, and have Claude open the extracted contact sheets rather than attempt to interpret the video directly. Open the exported JPEGs from the local output directory.

See the [official Claude Code skills documentation](https://code.claude.com/docs/en/skills).

---

## Method 5: Claude Chat (experimental)

*For regular Claude Chat in a browser or app, not Claude Code.* No skill installation or additional download is required for this prompt-only test. It requires video file access, web retrieval, code execution with Python, Pillow, FFmpeg and FFprobe, and visual inspection of extracted frames. Availability varies by session.

Attach a trimmed video containing one complete swing and paste:

```text
Extract P1–P10 from my attached golf swing video using the open-source golf-p-positions workflow.

Retrieve the following two files directly using your web retrieval tools:

Skill instructions:
https://raw.githubusercontent.com/BigSwingTempo/golf-p-positions/main/skills/golf-p-positions/SKILL.md

Python script:
https://raw.githubusercontent.com/BigSwingTempo/golf-p-positions/main/skills/golf-p-positions/scripts/swing.py

Do not attempt to clone the repository or install a skill into a local project directory.

Read both files and transfer the Python script into your code execution environment. If the raw URLs fail, try retrieving the files through GitHub's public API or another available web retrieval method.

Follow the skill instructions to extract actual video frames, visually inspect the numbered contact sheets, identify P1–P10, and export the ten enhanced JPEGs and vertical collage.

Use any available execution and image inspection tools. Provide downloadable files if inline image rendering is unavailable.

Do not write a substitute script or generate replacement images. If something fails, report the exact step and error.
```

This retrieval workaround is experimental and has not yet passed an independent Claude Chat end-to-end test. It addresses the reported failure to clone GitHub from the execution environment. If the source files, video, dependencies or image inspection are unavailable, report the specific blocker; do not substitute generated images. The existing Claude Code workflow is unchanged. As an optional last resort, attach the repository ZIP or source files rather than installing anything locally.

---

## Optional clubface and swing-plane checks

Once you have the ten photos, you can ask for one or both of these checks. Neither runs unless you ask, and the agent first replies with the limitations below and waits for you to confirm. Each one writes a separate folder of annotated copies, and the standard photos stay unchanged:

| Check | What it draws | Labels |
|---|---|---|
| Clubface | A line along the clubface and a body reference line at P2, P4 and P6 | Open, neutral, closed or too close to call |
| Swing plane | The shaft plane and shoulder plane from address, on all ten frames | P2 outside/inside, P3 and P5 steep/on plane/flat or shallow, P4 between the planes or not, P6 steep/shallow |

```
output/
├── P01.jpg … P10.jpg, P1-P10.jpg, selection_manifest.json
├── clubface/   annotated copies and clubface_manifest.json
└── plane/      annotated copies and plane_manifest.json
```

### Limitations to accept first

- **Clubface:** may only work on videos of the highest quality with a high frame rate. On other footage, positions are likely to come back as unreadable or too close to call.
- **Swing plane:** only reliable if the camera stays still from address to finish. Setting up or picking up the camera outside the swing doesn't count. The agent compares something fixed in the frame across the ten positions:
  - **Small movement:** you still get results, with a warning on every image and in the manifest that they may not be accurate.
  - **Large or obvious movement:** a shift of 5% of the club length or more, or something like a pan, stops the plane analysis, and the agent tells you why. The standard photos and the clubface check are not affected.
  - **Nothing fixed in view:** if you're hitting into a plain screen or net, you still get results, with a warning that movement could not be checked.

### Filming for the checks

- **Down the line only:** film from behind the golfer, looking towards the target. Face-on clips are not supported.
- **Tripod:** the plane lines are fixed from the address frame, so a moving camera makes them unreliable. Indoors, keeping a net frame, mat edge or floor line in shot lets it run this check.
- **Behind the ball, at about hand height:** from here the swing plane shows as a straight line. A camera behind the hands or near the ground shifts the clubhead most at P2 and P6.
- **The highest quality and frame rate your camera offers:** this matters most for the clubface check, because the clubhead is small and blurs easily. Blurred or hidden positions are reported as not readable rather than guessed.

### How to ask

Paste this into the same conversation after the ten photos have been exported, keeping only the checks you want. The agent will reply with the limitations and start only after you say yes:

```text
Using the golf-p-positions skill and the frames you already selected, also run
the optional clubface check (--clubface) and the optional swing-plane check
(--plane). Follow SKILL.md: first tell me the limitations of each check and wait
for me to confirm. Then check this is down-the-line footage, warn me or stop
as SKILL.md says if the camera moves during the swing, read every point from the zoom
grid, and mark a position unreadable rather than guess. Export into a new, empty
output folder, open every annotated image to check the lines, and report each
result as a 2D visual check, including any camera-position caveats.
```

The agent marks points on the frames and the script calculates every angle, distance and label. A label is given only when the whole estimated error range is on one side of a boundary; otherwise the result is "too close to call". These are 2D visual checks, not true 3D measurements or coaching advice: see [Limitations](#limitations).

---

## Advanced: Run the scripts manually

From the repository root:

```sh
python skills/golf-p-positions/scripts/swing.py prepare swing.mp4 work
```

Inspect the numbered contact sheets in `work/`. The agent (or a human) must identify the ten checkpoints and write the selected **1-based** frame indices to `work/selections.json`. The selections must contain P1 through P10 in chronological order. See [SKILL.md](skills/golf-p-positions/SKILL.md) for the definitions and JSON schema.

```sh
python skills/golf-p-positions/scripts/swing.py export work work/selections.json output
```

Use fresh working/output directories for each run. Optional flags include `--crop LEFT TOP RIGHT BOTTOM`, `--scale`, `--grid-tile-width`, and `--square-grid`. Use a common crop only when the golfer and club remain visible in all ten frames.

### Optional clubface check (down-the-line footage)

This is off by default: a standard run produces only the ten images, the collage and the selection manifest. To also draw the clubface line and label it open, neutral or closed, first read point coordinates from an enlarged frame with a pixel grid:

```sh
python skills/golf-p-positions/scripts/swing.py zoom work 20 work/zoom/p2-head.png --box 230 330 330 430
```

Record the points in `annotations.json` (see [SKILL.md](skills/golf-p-positions/SKILL.md#optional-clubface-check---clubface) for the format), then export with `--clubface` into a new, empty folder. The clean images are written as usual, and the annotated copies go in `output/clubface/`:

```sh
python skills/golf-p-positions/scripts/swing.py export work work/selections.json output --clubface work/annotations.json
```

| Position | Compared with | Result |
|---|---|---|
| P2, P6 | Spine | Open, neutral, closed or too close to call |
| P4 | Lead forearm | Open, neutral, closed or too close to call |
| P1, P3, P5, P7 | None | Not measurable from this view |
| P8–P10 | None | No label |

The neutral band defaults to ±3° and can be changed by adding `--neutral-tolerance`. A position is called only when its whole estimated error range is on one side of the neutral boundary. Use a clip of at least 1080p with a fast shutter: on a head about 25 pixels across, the error alone is about ±3°, so a neutral result is out of reach.

### Optional swing-plane check (down-the-line footage)

Also off by default. Mark four points at address (ball, butt end of the grip, base of the neck and the toes), record a camera movement check, and mark a few points at P2–P6 in `plane.json` (see [SKILL.md](skills/golf-p-positions/SKILL.md#optional-swing-plane-check---plane) for the format), then export with `--plane` into a new, empty folder. The annotated copies go in `output/plane/`, separate from any `clubface` folder:

```sh
python skills/golf-p-positions/scripts/swing.py export work work/selections.json output --plane work/plane.json
```

The shaft plane (ball through the butt end) and shoulder plane (ball through the base of the neck) are fixed at address and drawn on all ten frames.

| Position | Marked | Result |
|---|---|---|
| P2 | Clubhead | Outside, on plane or inside the shaft plane |
| P3, P5 | Two points on the shaft | Butt points inside the toes (steep), between toes and ball (on plane), or beyond the ball (flat at P3, shallow at P5) |
| P4 | Hands | Above the shoulder plane, between the planes, or below the shaft plane |
| P6 | Clubhead | Steep, on plane or shallow against the shaft plane |
| P7–P10 | None | Lines only |

The shaft is far longer in the image than the clubhead, so these marks are much less sensitive to pixel error than the clubface check. The camera must be on a tripod: the lines are fixed in pixels from address. They show the plane edge-on only from behind the ball, on the target line, at about hand height. From elsewhere, points nearer the camera shift, the clubhead at P2 and P6 most of all. `--plane-tolerance` sets the on-plane band in percent of club length (default 5).

The script does not detect camera movement itself. It uses the shift you record between P1 and P10: up to 2 source pixels passes, more adds a warning to every plane image and the manifest, and 5% of the club length or more aborts the plane analysis, leaving only `plane/plane_manifest.json` with the reason.

### Running both checks

Both checks can run in one export. `--point-error` sets the assumed marking precision in source pixels for both (default 1); raise it for blurry clips to see whether a label still holds:

```sh
python skills/golf-p-positions/scripts/swing.py export work work/selections.json output --clubface work/annotations.json --plane work/plane.json
```

If any mark in either file is invalid, the export stops before writing anything.

### Run the tests

```sh
python -m unittest discover tests
```

---

## How the workflow works

1. Decode the video into numbered frames with FFmpeg.
2. Generate contact sheets with Python and Pillow.
3. Have the agent inspect the images and select the closest frame to each checkpoint, P1–P10.
4. Validate the selected indices and apply consistent framing.
5. Upscale each image 3× in each dimension using Lanczos resampling and apply moderate sharpening.
6. Export ten individual JPEGs, a vertical labeled collage, and a selection manifest.

![Engineering workflow](docs/workflow.svg)

The optional viewpoint-normalization experiment shown in the diagram is **not included** in the skill.

## Outputs

- `P01.jpg` through `P10.jpg` — individual enhanced photos
- `P1-P10.jpg` — labeled two-column, five-row collage
- `selection_manifest.json` — frame indices, timestamps when available, and output dimensions

Only if you add `--clubface`, a `clubface` folder is also created, with annotated copies of all eleven images and `clubface_manifest.json`, which records each position's result and the settings used. Likewise, only `--plane` creates a `plane` folder, with annotated copies and `plane_manifest.json`, or just the manifest if the camera check aborts the analysis. With both flags, the two folders sit side by side in the output directory.

## Limitations

- This is a proof of concept, not a validated biomechanical measurement system. Visual frame selection may be wrong, particularly near impact or when the club is blurred or obscured.
- It does not automatically trim a long recording or distinguish practice swings. Trim the recording to a single swing first.
- Upscaling increases pixel count, not the original captured detail.
- The clubface check is a 2D visual comparison from hand-marked points, not a true 3D face angle or a coaching verdict. Its error estimate covers marking precision only, so a misplaced point can still give a confident, wrong result. P3 and P5 are not measured because, when the shaft lies nearly flat to the camera, turning the face barely moves the line in the image and the direction can reverse. It has not been validated against a launch monitor or motion capture.
- The swing-plane check is likewise a 2D comparison from hand-marked points against lines fixed at address. It relies on a marked comparison of one fixed feature rather than automatic movement detection, and is sensitive to camera position, especially for the clubhead at P2 and P6. It has not been validated against motion capture.
- This preserves the captured camera angle; it does not perform 3D reconstruction or viewpoint correction.
- The tall collage may be cropped in X's timeline preview. Open the image to view the complete sequence.
- Use videos you have permission to process and share. The example images are extracted frames; the original source video is not included.

The deterministic pipeline has been tested on the original 58-frame experiment and a subsequent real-clip test with validated JPEGs and offline source packaging. The revised ChatGPT prompt passed one external user-reported regression test; Claude Chat remains experimental. Independent model accuracy on new clips and across camera angles has not been benchmarked.

## Feedback

If you try it, share your results with Big Swing Tempo or open an issue. Please do not upload footage without permission.

## License

Released under the [MIT License](LICENSE). You may use, modify and redistribute the software, including commercially, provided the copyright and license notices are retained. The license does not grant rights to third-party swing videos or images.
