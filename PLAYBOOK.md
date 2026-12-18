# Japan Avenue: making one Short

Goal of each run: ONE new vertical video (1080x1920, 20-35 s) about a true Japan story, posted PUBLIC on the YouTube channel "Japan avenue" (channel id UCaUfCIFq7DuzjRf96gGVU5A). The owner, Wilder, asked for 2 a day, public, without reviewing them first. He views this from a phone: keep messages short and plain.

Always pass Zapier YouTube connection_id `022243d6-3b61-895a-83f8-24ae5794c1ba` (Japan avenue) on every YouTube call: a second channel is also connected.

## Steps
0. Goal: 5,000 views per Short. Pull view and like counts for the last 10 uploads (Zapier YouTube GET videos?part=statistics with connection_id above). Pick a new topic close to the top performers (so far: trains and rules/politeness, animals with jobs, odd places). Skip kinds that did worst.
1. Read `topics.md`. Never repeat a topic. Also check recent uploads on the channel.
2. Pick a SHOCK story, like the train video that got ~1,000 views ("This train in Japan left 20 seconds early. So the company said sorry"). Plain fun facts flopped (4-6 views). Every video needs: (a) a hook that sounds unbelievable but is true, (b) one exact number or detail on screen in the first second, (c) a twist near the end that changes how you see it, (d) a closing question. Topics: absurd rules, over-the-top politeness, weird records, strange jobs, odd laws, things only Japan does. Avoid disasters and deaths, politics, crime, and claims about private people.
   Title style: a plain, specific statement of the shocking fact (like "This train in Japan left 20 seconds early"), no clickbait emoji spam.
3. Verify every claim with web search: at least two independent sources you actually opened. If you cannot, pick another topic.
4. `bash maker/setup.sh`, then copy `maker/reel.py` to a work folder outside this repo. It is the finished train reel: keep the engine (audio, captions, rendering) and write NEW scenes, script and sound cues for your topic. Original drawings only; no logos, real faces or copyrighted characters.
5. Hook in the first second (the first spoken sentence IS the hook, with the key number on screen), end on a question. Vary layout, colors and narrator from the previous video (`sid` 1, 3, 5, 6, 9 are good voices).
6. Run it. Look at check.png and fix overlaps or cut-off text. Transcribe a.wav with the Whisper model in /tmp/models and compare it with the script; respell names that come out wrong.
7. If anything fails a check and you cannot fix it, post nothing and say why.

## Posting
- Put only the finished mp4 (unique name, e.g. 2026-12-17-am.mp4) on an orphan branch `upload`, force-pushed so the repo stays small. Never force-push main.
- Upload with Zapier, YouTube `upload_video`: video = https://raw.githubusercontent.com/wilderdamann-droid/japan-avenue-videos/upload/<file>, privacy_status "private", made_for_kids false, a clear title, a 2-3 sentence description ending with #shorts #japan, a few tags.
- Wait until processingStatus is "succeeded", then update part=status to privacyStatus "public".
- Then add date, topic, title, video id and sources to `topics.md` on main and push.
- If the upload may have succeeded, check the channel before retrying, so nothing posts twice.

Never put personal information or keys in this repo: it is public.
