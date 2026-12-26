---
name: make-town-video
description: Make a finished vertical "In this town..." Roblox-style story Short from an idea or a script, start to finish (script, characters, staging, voice, checks, render). Use when the user says "make a video", gives an "in this town / in this world" idea, pastes a script, or says "render it". Talks to the user like a beginner and does all the commands for them.
---

# Make a town story video

The user talks; you do the work. Keep them posted in short, friendly lines ("Writing the script...", "Now drawing
the video, this part takes a while"). Never show them JSON or code unless they ask.

## 0. Ready?

If `settings.json` is missing or a command says something isn't installed, use the `setup` skill first.

## 1. The story

- **They pasted a script:** use it word for word. Only change it if they ask. If a line names something the engine
  can't show (see step 3), tell them which line and suggest a small rewording.
- **They gave an idea:** write the script with the `town-story-scripts` skill. Show them the script (just the text,
  plus the title) and ask "Want me to make this, or change anything?" Wait for a yes.
- **They have nothing:** use `town-story-scripts` to pitch 3 ideas and let them pick.
- **Length:** for a first video suggest 45-60 seconds (renders faster). Default otherwise ~90 s.
- Pick a short folder name: lowercase, underscores (`nose_grows`).

## 2. Start it

```
python make_video.py new <name> --text "<the whole script>"
python make_video.py cast
```

That makes `bounce/clips/<name>/` with `script.txt` and a starter `plan.json` (one beat per sentence).
Look at `assets/cast_lineup.jpg` to choose who plays whom. Ask the user only if they care ("Want to pick the
characters, or should I?"). Need someone who doesn't exist (a coach, a robot kid)? Use the `new-character` skill.

## 3. Stage it: write plan.json

Before the first video in a session, read:
1. `bounce/STORY_PIPELINE.md` (all rules: hooks, sets, props, verbs, checks): the whole file, **starting with
   section 0f** (the house style and everything added in Dec 2026).
2. The docstring at the top of `bounce/tools/plan_story.py` (the plan.json format and every verb).
3. `examples/demo/plan.json` (a small working example).

Then fill in every beat. Start from the **house style** (STORY_PIPELINE 0f) unless the user wants something else:
`"camera": "cine"`, `"motion": "smooth"` (calm, film-like movement: never the old snappy springs),
`"faces": "roblox"`, `"captions": "punch"` + `"caption_y": 0.27` (or `"none"` if they don't want text),
`"audio": "voice"`, `"sway": false`, `"belly": false`, and `"look": "cine_day"` on every beat. No lip sync, no
pop-up signs, no ping sounds unless they ask. If the user has a main character (e.g. Capboy, the narrator "me"),
cast them and give them their worn items (`hold` `wear_cap_back`) in every beat they are in.
For a long or tricky video, write the plan with a small `make_plan.py` in the clip folder (helpers for places,
shots and repeated actions) so fixes are one-line edits and you can rebuild plan.json any time.
- `"cast"`: role -> character name (`{"leo": "red", "mia": "mia"}`).
- Each beat: `"set"` (the place the line names: school_front, school_hall, cafeteria, bedroom, driveway, park,
  playground, dining_room, doctor_office, north_pole, baseplate, ...), `"place"` (where everyone stands:
  `[x, y, yaw]`, yaw 0 faces the camera), `"do"` (actions on words: `"at": "w3"` = the 4th word of that beat).
- **Beat 1 is the hook:** the rule happening with big motion from the first frame (run, fall, crash, crowd...).
- Every object, place and action a line names must be on screen (props, `hold`, verbs). See STORY_PIPELINE.
- Shots are automatic. Add `"shots"` only to fix a problem. Sizes are `wide`, `medium`, `close`, `xclose`.
- Busy places get extras automatically; `"life": [walkers, groups]` changes it (`[0, 0]` = nobody).
- If no set fits a place in the script, you can build one (STORY_PIPELINE "Making and keeping new sets"), or pick
  the closest set. Tell the user which.

## 4. Voice

```
python make_video.py voice <name> --target <seconds>
```

Uses the voice in settings.json (free Microsoft voice by default; falls back to free Kokoro if that fails).
`--target` is the length they wanted. If the user recorded their own voice, put it at
`bounce/clips/<name>/audio/vo_raw.mp3` first; it always wins (a video file of a black screen with their voice:
`ffmpeg -i their.mp4 -vn vo_raw.mp3`). `--redo` makes a fresh voice after a script change.

**Recordings:** the words are then timed with faster-whisper (`py -3.12 -m pip install faster-whisper` once).
Read the output: `whisper: matched N of M` should be nearly all. If it prints **THE RECORDING DOES NOT MATCH THE
SCRIPT**, show the user the lines (script vs heard) and ask which to follow. Never guess. Following the recording
= replace script.txt with what they said, then voice again. Tell them any word you weren't sure of.

## 5. Check and fix (repeat until 0 problems)

```
python make_video.py check <name>
```

Fix **every** problem it lists in plan.json, then run it again. INSIDE on a giant can be a false alarm (the
check uses a box around the body): render one test frame of that shot and look before moving things. What the tags mean and how to fix each is in
STORY_PIPELINE section 5 (PICTURE, BACK, BLOCK, INSIDE, EDGE, TINY, CLIP, HOOK). Typical fixes: turn people to face
the camera, move them apart, give a shot a different `az` or size, fewer extras (`life`).

## 6. Preview and look

Tell the user: "Making a quick preview so I can check how it looks (a minute or two)."

```
python make_video.py preview <name>
```

Before a preview, render single test frames of the tricky shots (STORY_PIPELINE 0f "Rendering") and look at
them: it is much faster than a full preview round. Then **look at the contact sheets yourself**: `bounce/clips/<name>/sheet_01.jpg`, `sheet_02.jpg`, ... (one row = a
few seconds). Check: the right place for each line, faces visible, nobody tiny or cut off, no camera inside a wall,
the hook moves, nothing in front of the lens (a goalpost, a wall, a blurry railing), the giant sitting/standing
the way the line says. Fix what's wrong in plan.json, then check + preview again. One or two rounds is normal.
Re-render only the shots you changed: `--segs 3,7,13`.

You can offer the preview to the user too: `bounce/clips/<name>/out.mp4` (small, quick quality).

## 7. Final

Tell the user: "Now drawing the full-quality video. This is the slow part." Give a real estimate: with the
realistic cine look a ~55 s video takes about 2.5-3.5 hours (about 4 minutes per shot, then ~35 minutes to finish
the colour and sound). Keep the computer awake (ask, or use the app's keep-awake), and give progress updates from
the log: count the `ok` lines in `bounce/clips/<name>/final_render.log`.
For a frame rate other than the default, set `TSE_FPS=30` (or 40/60) before the command.

```
python make_video.py final <name>
```

Run it in the background if you can. It uses 2 jobs (4 crashed); a shot that crashes is retried once by itself.
If it still says FAILED, redo just that shot with `--segs N --jobs 1`. If the computer struggles, set
`"render_jobs": 1` in settings.json. If the user sends fixes while it renders, stop it first when the fix changes
most shots (an outfit, the look); otherwise let it finish and redo only the changed shots.

## 8. Done!

- Tell them the file: `bounce/clips/<name>/out.mp4` (1080x1920, ready for YouTube Shorts / TikTok). Open the
  folder for them if you can.
- Say what you checked (the pictures) and what you could not (you can't hear it): ask them to listen to the voice.
- Write `bounce/clips/<name>/youtube_details.txt`: 3 title options, a description, tags, and the credits for
  every CC BY model used (e.g. the FLO_wav "Baseball Cap" on Capboy; see assets/sketchfab/CREDITS.txt).
- **Music (optional):** without a music file, a soft background bed is made automatically. For real music: free
  instrumental tracks from the YouTube Audio Library (studio.youtube.com -> Audio library) or pixabay.com/music.
  Save it as `bounce/clips/<name>/audio/music.mp3` (no singing!), then run `python make_video.py post <name>` (a
  few seconds; it only redoes the sound and captions).
- Want changes? Small sound/caption changes: `post`. Picture changes: edit plan.json, `check`, then `final` again.
