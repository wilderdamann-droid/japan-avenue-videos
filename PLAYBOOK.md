# Japan Avenue: making one Short

Goal of each run: ONE new vertical video (1080x1920, 20-35 s) about a true Japan story, posted PUBLIC on the YouTube channel "Japan avenue" (channel id UCaUfCIFq7DuzjRf96gGVU5A). The owner, Wilder, asked for 3 a day, public, without reviewing them first. He views this from a phone: keep messages short and plain.

Always pass Zapier YouTube connection_id `022243d6-3b61-895a-83f8-24ae5794c1ba` (Japan avenue) on every YouTube call: a second channel is also connected.

## Steps
1. Read `topics.md`. Never repeat a topic. Also check recent uploads on the channel.
2. Pick a surprising, light, true story (culture, food, inventions, records, nature, odd history). Avoid disasters and deaths, politics, crime, and claims about private people.
3. Verify every claim with web search: at least two independent sources you actually opened. If you cannot, pick another topic.
4. `bash maker/setup.sh`, then copy `maker/reel.py` to a work folder outside this repo. It is the finished train reel: keep the engine (audio, captions, rendering) and write NEW scenes, script and sound cues for your topic. Original drawings only; no logos, real faces or copyrighted characters.
5. Hook in the first 2 seconds, end on a question. Vary layout, colors and narrator from the previous video (`sid` 1, 3, 5, 6, 9 are good voices).
6. Run it. Look at check.png and fix overlaps or cut-off text. Transcribe a.wav with the Whisper model in /tmp/models and compare it with the script; respell names that come out wrong.
7. If anything fails a check and you cannot fix it, post nothing and say why.

## Posting
- Put only the finished mp4 (unique name, e.g. 2026-12-17-am.mp4) on an orphan branch `upload`, force-pushed so the repo stays small. Never force-push main.
- Upload with Zapier, YouTube `upload_video`: video = https://raw.githubusercontent.com/wilderdamann-droid/japan-avenue-videos/upload/<file>, privacy_status "private", made_for_kids false, a clear title, a 2-3 sentence description ending with #shorts #japan, a few tags.
- Wait until processingStatus is "succeeded", then update part=status to privacyStatus "public".
- Then add date, topic, title, video id and sources to `topics.md` on main and push.
- If the upload may have succeeded, check the channel before retrying, so nothing posts twice.

Never put personal information or keys in this repo: it is public.
