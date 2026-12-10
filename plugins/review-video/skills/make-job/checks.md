# Checks (pictures, clips, the cut)

Look at the **whole frame** every time: the full product from top to bottom with everything beside or hanging below it,
large enough that small parts show. Zoom only as extra crops that together cover the whole product, never one crop of
part of it (a strap hanging below a lid was missed that way). Compare with the lock photos and the lock card.

## Styles
- `review` (default): 4 scenes (5 with 4 s shots), a fictional presenter talks (SKILL.md step 4). One bright, tidy room.
- `pov`: 4 shots, hands only (no face, no person in frame), nothing said; the product looks premium. Dark or cool
  background so its colours stand out (dark vertical wood-slat wall and dark wood table, charcoal or deep navy, cool
  grey stone; a dark product gets a slightly lighter cool tone). Soft directional light, a soft rim light on the outer
  edges only, shallow depth of field, steady camera. The same woman's hands (neat natural manicure, cream knit sleeve)
  in every shot. Shots: 1 a hand picks the product up by its body toward the camera; 2 held upright by one hand round
  its body, turned slowly to show the front and logo; 3 hand-free macro of the main claimed detail, the product still,
  nothing moving, slow push-in; 4 hero: set down in the centre, the hand slides away, slow push-in. With 4 s shots,
  5 shots: a hand-free macro of a second claimed detail (or the same detail from another side) goes before the hero.
  **Hands off the mechanisms:** hands touch only the body; never a lid, cap, button, straw, handle, loop or strap,
  and those parts stay closed and still.
- `unboxing`: 4 scenes, hands only, no talking: open the package, a claimed detail close-up, the product held up or
  used (no face), a styled hero shot.
- **Natural hands** (pov, unboxing): one hand per shot by default, the arm coming up from the bottom edge as the
  viewer's own, a real grip (thumb on one side, fingers wrapped round the back, the weight in the hand). Two hands only
  when the action needs them, as one person's arms from the bottom edge. Never arms from the left and right edges, a
  flat hand with straight fingers, a hovering hand or fingertips only.

## Pictures (before any clip)
- The product matches the lock set: shape, size in the hand, colours, logo text and position, every part; nothing
  added (straps, buttons, rings, text, stickers), no glow or light strip at the lid seam.
- Every part is the material and finish on the lock card, the lid above all (matte plastic stays matte plastic, never
  metal, glass, glossy or see-through; a clear straw stays clear), and the same in every picture of the job.
- One or a few things wrong and the rest right → fix it with the image editor (flow.md "Fixing a picture"), don't make
  a new picture.
- The side the scene needs faces the camera.
- A natural grip: five fingers, held where a person really would.
- review: the same face, hair and clothes in every frame, a fictional person (not someone recognisable). pov: no face,
  the same hands and sleeve, a dark or cool background.
- No text anywhere in the picture.

## Clips
Check each clip as soon as it is downloaded, before the next one is made (SKILL.md step 7 says how to fix it).
Make the sheet (`rv.py sheet <slug>`, then Read `out/clips.jpg`: row N = clipN, one frame every 0.5 s) and look at
full frames where something seems off (`rv.py frames <slug> clipN.mp4 <seconds>…`, then Read them).
- Speech (review, and a template with `"voice": true`): `rv.py speech <slug> <N>` must print OK (≥ 0.85 of the
  line's words in order) for a clip with a line; clips without one are skipped. FAIL → a new clip (an edit can't fix
  words). `rv.py speech <slug> all` checks every clip again before the cut.
- Product: same shape, size, colours and logo all the way through; no added or missing parts; no melting, bending or
  flicker; no glowing line or gap at the lid seam; nothing added anywhere.
- Material: every part keeps the lock card's material and finish in every frame of every clip; the lid is the same
  in clip 1 and clip 4. A lid that turns shiny, metallic, see-through or another colour, even for a moment, is a fault.
- Interaction: five fingers, a real grip, no fingers through the product, no floating; a moving part moves the real way
  and only when the action says so; the product doesn't jump between hands; pov: no hand on a mechanism.
- review: the same face throughout; pov: no face or person, the same hands and sleeve, the background stays dark.
- No text.

What Veo 3.1 - Lite does wrong most (seen 2026-12-07):
- **After the line is said** the presenter keeps going with an action nobody asked for (opens the lid) and the product
  may drop out of frame at the very end. Keep only the stretch up to the end of the line.
- **Start and end frames that differ** (two different takes) make a ghosting dissolve in the middle of the clip. That
  stretch is never kept; the end frame must be the same shot.
- It drifts most late in a clip and during movement.

## Clean cut (`cut.json`)
- Step through each clip on the sheet against the lock photos and keep its clean stretch, usually 2-5 s. Never
  keep a second where a detail is added, missing or changed, even a small one, a part's material or finish included.
- The stretch always holds what the scene needs: its whole action, its whole line, a template shot's moment. Only the
  end after that is cut. A fault inside it was edited or remade in step 7; one still there → back to step 7 for that
  clip, never a shorter stretch that leaves the moment out.
- review, and a template with `"voice": true`: never cut inside a spoken line. `rv.py speech` prints each clip's speech start and end (rounded to whole
  segments): start the stretch ~0.2 s before the speech start and end it ~0.3 s after the speech end, then check on the
  sheet that the end isn't inside the next movement. A flawed second during speech → regenerate that clip.
- pov: cut on movement, hero shot last. unboxing: 0.7-1.6 s shots, hero shot last.
- 4 s shots (`"shot": 4`): keep 3.5-4.5 s of each clip, usually from its start (Veo drifts late in a clip); a line is
  whole inside it.
- Length after `rv.py join`: review 22-30 s, pov 20-30 s, unboxing 14-20 s, or plan.json "length" (template, 4 s
  shots) (it warns when outside). Too short → extra
  shots (flow.md), never a flawed second.
- Read a few frames of the joined video (`rv.py frames <slug> out/<slug>-review.mp4 <seconds>`) to see the cuts.
