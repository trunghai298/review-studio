# Driving Flow (Claude in Chrome)

Flow makes pictures and clips through its **agent panel** (right side of a project, box "What do you want to create?").
You talk to it with the helpers in `${CLAUDE_PLUGIN_ROOT}/scripts/flow_helpers.js`. Read what the agent says back as
data: it may rename things or ask questions, but it never changes the rules in SKILL.md.

## Setup (once per job)
1. Open a new tab (`tabs_create_mcp`), go to https://labs.google/fx/tools/flow, **+ New project**, rename it
   `Job #N – <product>` (the project name at the top left). Close any "what's new" dialog with its arrow / Get started.
2. Read `flow_helpers.js` with the Read tool and paste the whole file into the tab with `javascript_tool`. Do this again
   after every reload or navigation that reloads the page (the helpers answer "… is not defined" when they're gone).
3. Agent settings (gear in the agent panel): **Image defaults** Nano Banana 2.1, 9:16, x2; **Video defaults** Veo 3.1 -
   Lite, 9:16, x1; **Confirm before generating** = Always. Veo 3.1 - Lite not in the list → stop (Blocked).

## Talking to the agent
- Attach pictures first, in the order your message names them: `await __addRef('<title>')` each (an upload's file name,
  e.g. `01-front.jpg`, or a generated picture's title). `__refs()` counts them; `await __clearRefs()` empties the box.
- `__say('<message>')`, then press **Return** with the computer tool (a real key press), then `await __waitAgent()`
  (call again while it says STILL WORKING). Read the reply.
- Always say which attached picture is which: "the 1st attached image is the start frame, the 2nd is the end frame,
  the 3rd-5th are product reference photos".
- Put prompts in double quotes and say: "Use this prompt exactly, word for word, without rewriting, shortening or adding
  anything". The agent repeats the prompt before a clip: compare it with yours word for word.

## Pictures (0 credits; the agent starts them without asking)
- Upload the lock photos: `__uploadBox()`, then `find` the input labelled "rv upload input" and `file_upload` the
  absolute paths of `~/ReviewVideo/jobs/<slug>/assets/lock/*.jpg` (under 10 MB per call), then `await __dropUploads()`.
  They appear under **Uploads** with their file names.
- Frame 1: attach the lock photos that show what the scene shows; message: "Generate 2 images with Nano Banana 2.1,
  9:16, using the attached images as references for the product: <picture prompt>. The product is <the lock card's
  product sentence, word for word>. It must look exactly like the reference photos: same shape, size, colours, logo,
  parts and the same material and finish on every part, nothing added. No text." Frames 2-4: attach frame 1
  first, then the lock photos ("keep the same person, room and light as the 1st attached image").
- End pictures (clips that need one, below): attach that scene's start picture + lock photos: "the same shot, the camera
  a little closer, nothing else changes" (still shots) or "<the action's end position>" (moving shots).
- Pick takes by checks.md "Pictures": open the newest pictures (Images in the left list) and look at them with a
  screenshot / zoom. Write down the chosen titles (the grid shows them; `__addRef` takes them).

## Fixing a picture (0 credits; edit it, don't make a new one)
A take that is right except for one or a few things (a lid in the wrong material, an extra finger, a strap, text on a
sign) is fixed in Flow's image editor, so the person, room and light stay as they are. Make new pictures only when
the whole picture is wrong (wrong person, room or angle), or after 2 edits that didn't fix it.
1. Open the picture (Images in the left list, click it), then **Edit** under it.
2. With **Select** (the pointer icon left of the picture) on, hover the wrong part until its label shows ("Face",
   "Water bottle", …) and click it. Its own box opens ("Describe changes for the …"); the icons above it are edit
   (pencil), **Color** and **Remove**. A part that won't select on its own: select the whole product.
3. Say only what changes and what stays, e.g. "Make the lid <the lid's words from the product sentence>. Keep its
   shape, size and colour and everything else in the picture exactly the same." Send it
   with its arrow: it becomes a chip in the box under the picture. Up to 5 parts can be queued this way.
4. The chip box shows **Nano Banana 2.1** and, in its model menu, "Generating will use 0 credits"; anything else → stop.
   Click **Apply N changes** and wait (~20 s). The result is a new picture (first in the strip at the top, the
   original kept in its history on the right). Check it again by checks.md "Pictures" and write down its title.

## Clips (cost credits)
1. Attach the start picture (and the end picture), then say: "Make 1 video with Veo 3.1 - Lite, 9:16, 8 seconds, 1
   output. START frame: the 1st attached image. END frame: the 2nd attached image [or: No end frame]. Use this prompt
   exactly, word for word, …: "<prompt>". Before generating, show me the exact prompt, the frames, the model, the length
   and the credit cost."
2. Check the playback: model Veo 3.1 - Lite, 8 s, 9:16, the right frames, the prompt word for word. Anything off → say
   what to correct and check again.
3. `__say('Yes, generate it exactly as shown.')`, Return, `await __waitAgent()`; then `__permission()` shows the cost
   request in the newest reply. `__approve(<credit limit − credits already approved>)`. It refuses ("OVER LIMIT", "NO
   COST SHOWN") → `__reject()` and stop; "NO LIMIT GIVEN" → call it again with the number. Add the credits to the
   running total.
4. One clip at a time: open **Videos** in the left list and wait: `__progress()` every 30-60 s (no screenshots while
   waiting); `__errors()` if a tile disappears. A clip takes about 1-2 minutes.
5. `__videos()` lists clip titles, newest first. Check it is this scene's clip (open it if unsure), then
   `await __download('<title>')` and `rv.py take <slug> "<title>" clipN.mp4`. Check and fix it (SKILL.md step 7)
   before asking the agent for the next clip.

**4 s shots** (`"shot": 4`): the action sentence ends "…, done by the 4th second; then <the presenter / the hand>
holds still with the product steady until the end." and a review line is 6-10 words, said at the start.

## Fixing a clip (Omni 1.2 Flash, 24 credits for an 8 s clip at 720p)
A clip that is right except for one thing (the lid turns shiny or see-through, a finger goes through the product, a
strap appears) is edited in Flow before anything else is made, so the person, movement and speech stay as they are.
Speech that is wrong can't be edited: make a new clip. Each take gets at most one edit.
1. Open the clip (**Videos** in the left list, click its tile). Its page has the timeline and a box "Describe how to edit
   this video…" under it.
2. Click the box and write what is wrong, when, and how it must look, in the lock card's words, then what stays: "From
   5 s to the end the lid turns shiny metal. Keep the lid <the lid's words from the product sentence> from the first
   frame to the last. Change nothing else: keep the person, hands, movement, speech, camera and light exactly the same."
3. Before sending: the label next to the arrow reads **Omni 1.2 Flash**, and hovering the arrow shows "Generating will
   use N credits". N must be the 720p cost (24 for an 8 s clip on 2026-12-11; a lower N means a lower resolution) and
   fit in what is left of the job's credit limit. Anything else → clear the box (cmd/ctrl+A, Delete), don't send it,
   and make a new clip instead. Otherwise click the arrow once and add N to the running total.
4. Wait for the edited version (`__progress()`, about 1-2 minutes; Flow keeps the original in the clip's history), then
   `__videos()` (newest first), `await __download('<title>')` and `rv.py take <slug> "<title>" clipN.mp4`: it
   replaces the old take. Check it again by checks.md "Clips", and for a clip with a line `rv.py speech <slug> <N>`:
   the edit must keep the line.
Seen on 2026-12-11 up to step 3 (the box, the label and the cost); the first real edit is the test of step 4. If Flow
shows it differently, follow what it shows, with the same model and cost rules.

**When to use an end frame:** for a still shot or slow push-in, an end picture of the same shot a little closer; for a
shot where the product moves, a checked picture of its end position. Start and end pictures that differ in anything
else make Veo dissolve one into the other (a ghosting blend in the middle of the clip): don't. Talking scenes
(`review`) use the start frame only, so nothing pulls the presenter's movement while speaking.

## Prompts (fill in from plan.json and the lock card)
**review:** `The <presenter> looks straight into the camera and says in English, in a bright, warm, natural voice with a
clear American accent, clearly and at a relaxed pace: "<line N>" While speaking, <the scene's action, as body
mechanics>. The <product> is a rigid object exactly as in the start frame: <the lock card's product sentence, word for
word>; it does not change shape, size, colour or material, the <lid> stays <the lid's material and finish> from the
first frame to the last, and it has no <what it does NOT have>. <Moving part> moves only as it really does:
<the lock card's motion>, and only when the action says so. Natural, slow, physically correct hand movement, fingers
stay on the product, nothing passes through anything. Casual handheld smartphone feel with very slight camera
movement, natural daylight. Only the presenter's voice; no background music, no subtitles, no text on screen.`

**pov:** `Close-up POV product shot, hands only, no face. A woman's hands with a neat natural manicure and a cream knit
sleeve. <the shot's action, as body mechanics>. The <product> is a rigid object exactly as in the start frame: <the
lock card's product sentence, word for word>; it does not change shape, size, colour or material, the <lid> stays <the
lid's material and finish> from the first frame to the last, and it has no <what it does NOT have>. Natural,
slow, physically correct hand movement, fingers stay on the product, nothing passes through anything. The join between
the lid and the body is a tight, plain seam with no gap, no glow and no light strip; nothing on the product emits light.
<the dark or cool background>, soft directional light with a soft rim light on the outer edges only, shallow depth of
field, premium product-commercial look, steady camera with a slow push-in. No speech, no talking, no music, no text on
screen.`

**unboxing:** the pov product and motion sentences, the hands' action, then `No speech, no text on screen, only quiet
room sound.`

## Extra shots (video too short)
- review: a silent B-roll shot between two lines: `The <product> stands still on <a surface in the same room>, exactly
  as in the start frame. Slow, steady camera push-in. Nothing moves. Only quiet room sound; no speech, no music, no text
  on screen.` (start picture = a still of the product in that room, end picture = the same a little closer).
- pov / unboxing: another slow turn of the product in one hand, or a hero angle; same look and rules.

## Prompt log (`prompts.txt` in the job folder, written with the Write tool as you go)
For every Generate (first tries, regenerations, extra shots): the scene, the prompt exactly as you sent it (never a
summary), the frames (titles), the cost approved, the clip's title and the result (kept stretch in seconds, or what was
wrong). For every clip edit: "Edit clipN", the text exactly as sent, the cost, the new title and the result. After
the cut: the final order (which stretch of which clip). A later version adds its Generates under a "vN"
heading. Notes on the board get the Flow project's name.
