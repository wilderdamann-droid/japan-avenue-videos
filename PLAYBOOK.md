# Japan Avenue: making one Short

Goal of each run: ONE new vertical video (1080x1920, 20-35 s) ANIME story that starts with "What if..." or "In this town...", posted PUBLIC on the YouTube channel "Japan avenue" (channel id UCaUfCIFq7DuzjRf96gGVU5A). The owner, Wilder, asked for 2 a day, public, without reviewing them first. He views this from a phone: keep messages short and plain.

Always pass Zapier YouTube connection_id `022243d6-3b61-895a-83f8-24ae5794c1ba` (Japan avenue) on every YouTube call: a second channel is also connected.

## Steps
Owner's request (2026-12-28): anime story videos, "What if..." or "In this town...". These replace the Japan fact and office stories (no more Ken/Boss skits).

0. Goal: 5,000 views per Short. Pull view, like and comment counts for the last 10 uploads (Zapier YouTube GET videos?part=statistics). Lean toward the kind of premise doing best.
1. Read `topics.md`. Never repeat a premise. Also check recent uploads on the channel.
2. Invent an ORIGINAL premise, alternating "In this town, ..." (a town with one strange rule, mystery or light spooky) and "What if ..." (one impossible change, followed to a twist). Needs: the hook as the first spoken sentence, a named main character, rising tension, a twist, and a closing "A or B" question. No gore, death of real people, self-harm, politics or real people. Do not copy existing shows, creepypastas or other creators.
3. These are fiction. Never present one as a true story. If a "What if" states a real science fact, verify it with two sources you opened, or leave it out.
4. `bash maker/setup.sh`, then copy `maker/story3d.py` to a work folder outside this repo and run it with `PYTHONPATH=<repo>/maker python3 story3d.py`. It is a finished example: write NEW sets, characters, scenes and lines every time. The engine is `maker/anime3d.py` + `maker/raster.c` (3D anime characters, cel shading, night tint via `sc.tint`, camera, voice, music with `mood` "mystery" or "happy", captions). Do not use the old 2D `story.py`.
5. 6-7 scenes, 25-35 s, a slow camera move in every scene, at least one big reveal shot. New main character each time (hair and shirt colours, style "spike"/"bob"/"bald"). Faces: ok, wow, sweat, sad, mad, smug, happy. Arms: down, up, hold, cross, point, wave. Vary the narrator voice (`sid` 1, 3, 5, 6, 9).
6. Run with `--stills` first, look at check.png and fix overlaps, covered faces or cut-off text, then run without `--stills` (about 7 minutes: use a 10 minute timeout). Transcribe a.wav with the Whisper model in /tmp/models and compare it with the script.
7. If anything fails a check and you cannot fix it, post nothing and say why.

## Posting
- Put only the finished mp4 (unique name, e.g. 2026-12-17-am.mp4) on an orphan branch `upload`, force-pushed so the repo stays small. Never force-push main.
- Upload with Zapier, YouTube `upload_video`: video = https://raw.githubusercontent.com/wilderdamann-droid/japan-avenue-videos/upload/<file>, privacy_status "private", made_for_kids false, a clear title, a 2-3 sentence description that says it is a fictional story, ending with #shorts #anime #story, a few tags.
- Wait until processingStatus is "succeeded", then update part=status to privacyStatus "public".
- Then add date, premise, title and video id (plus any sources) to `topics.md` on main and push.
- If the upload may have succeeded, check the channel before retrying, so nothing posts twice.

Never put personal information or keys in this repo: it is public.
