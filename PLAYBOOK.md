# Japan Avenue: making one Short

Goal of each run: ONE new vertical video (1080x1920, 20-35 s) about a true Japan story, posted PUBLIC on the YouTube channel "Japan avenue" (channel id UCaUfCIFq7DuzjRf96gGVU5A). The owner, Wilder, asked for 2 a day, public, without reviewing them first. He views this from a phone: keep messages short and plain.

Always pass Zapier YouTube connection_id `022243d6-3b61-895a-83f8-24ae5794c1ba` (Japan avenue) on every YouTube call: a second channel is also connected.

## Steps
0. Goal: 5,000 views per Short. Story-style videos started 2026-12-20; compare their views and comments with the older fact videos. Pull view and like counts for the last 10 uploads (Zapier YouTube GET videos?part=statistics with connection_id above). Pick a new topic close to the top performers (so far: trains and rules/politeness, animals with jobs, odd places). Skip kinds that did worst.
1. Read `topics.md`. Never repeat a topic. Also check recent uploads on the channel.
2. Pick a true, relatable everyday-life-in-Japan topic (money, work, school, dating, family, rules, manners, odd customs) and tell it as a short funny story from the viewer's point of view ("you ..."). The shock-fact videos plateaued at ~1,000 views with almost no comments; the story style is the new approach. Needs: (a) a hook in the first spoken sentence, (b) a conflict where viewers can pick a side, (c) a twist or awkward payoff near the end, (d) a closing "A or B?" question so people comment. Avoid topics that are just a stat read aloud. Avoid disasters and deaths, politics, crime, and claims about private people. Do not copy another creator's characters, jokes or scripts.
   Title style: a plain, specific line like "In Japan you owe your whole office a gift after a trip".
3. Verify every claim with web search: at least two independent sources you actually opened. If you cannot, pick another topic.
4. Videos are 3D ANIME style (owner's request, 2026-12-28). `bash maker/setup.sh`, then copy `maker/story3d.py` to a work folder outside this repo and run it with `PYTHONPATH=<repo>/maker python3 story3d.py`. It is the finished omiyage example: write NEW scenes and lines for your topic. The engine is `maker/anime3d.py` + `maker/raster.c` (3D characters, cel shading, outlines, moving camera, voice, sound, captions); use it as is. Do not go back to the old 2D `story.py`. Original characters and drawings only; no logos, real faces or copyrighted characters or other shows' designs.
5. Recurring cast, in every video: KEN (spiky purple hair, orange shirt, the "you" character), BOSS (bald, grey side hair, teal suit, yellow tie), and coworkers via `coworker(shirt, hair, eye, style)` with style "bob" or "spike". `cast.draw()` faces: ok, wow, sweat, sad, mad, smug, happy; arms: down, up, hold, cross, point, wave. Build each set from `sc.box`, `sc.ball` and `tube`/`cone` meshes. 6-7 scenes, 25-30 s, a fresh setting and gag each time, `banner()` for key facts, a `stamp()`, a final A/B scene, a slow camera move in every scene. Vary the narrator voice (`sid` 1, 3, 5, 6, 9) and respell hard Japanese words with `say=`.
6. Run with `--stills` first and look at check.png and fix overlaps, covered faces or cut-off text, then run without `--stills` (about 7 minutes: run it in the background or with a 10 minute timeout). Transcribe a.wav with the Whisper model in /tmp/models and compare it with the script; respell names that come out wrong.
7. If anything fails a check and you cannot fix it, post nothing and say why.

## Posting
- Put only the finished mp4 (unique name, e.g. 2026-12-17-am.mp4) on an orphan branch `upload`, force-pushed so the repo stays small. Never force-push main.
- Upload with Zapier, YouTube `upload_video`: video = https://raw.githubusercontent.com/wilderdamann-droid/japan-avenue-videos/upload/<file>, privacy_status "private", made_for_kids false, a clear title, a 2-3 sentence description ending with #shorts #japan, a few tags.
- Wait until processingStatus is "succeeded", then update part=status to privacyStatus "public".
- Then add date, topic, title, video id and sources to `topics.md` on main and push.
- If the upload may have succeeded, check the channel before retrying, so nothing posts twice.

Never put personal information or keys in this repo: it is public.
