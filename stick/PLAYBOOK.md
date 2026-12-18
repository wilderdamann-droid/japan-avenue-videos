# Stick man fights: making one Short

Goal of each run: ONE new vertical stick fight (no voice, no subtitles), posted PUBLIC on the YouTube channel "Stick man fights". The owner, Wilder, asked for 2 a day, public, without reviewing them first. He reads on a phone: keep messages short and plain.

Channel check: Zapier YouTube connection_id `02828847-6719-817f-b820-c164ae6a5d04`, channel id `UCFcLnlazxpaZ3h-1sj2cSJQ`. Pass that connection_id on EVERY Zapier YouTube call. The default connection is a different channel (Japan avenue). Before uploading, run `find_channel` with that connection_id and confirm the channel id. If it does not match, post nothing and say so.

## Steps
1. Read `stick/log.md`. Pick a new random SEED (not in the log).
2. `pip install --break-system-packages -q skia-python numpy pillow`
3. (The new look, random arenas, thick sword-free fighters and new colour pairs, is now the default in gen.py. No sword: never call a fighter a katana fighter in titles.) Copy the `stick` folder outside the repo, then `NEWLOOK=1 NEWCOL=1 python3 gen.py SEED preview` (prints the powers). If the set of powers and winner matches one of the last 6 log rows, try another seed.
4. `NEWLOOK=1 NEWCOL=1 python3 gen.py SEED` makes `fight_SEED.mp4`, `check.png`, `info.json` (about 1 minute).
5. Look at check.png. If it is broken (blank, fighters missing), try one other seed. If still broken, post nothing and say why.

## Tournament series (this is what makes people subscribe)
The channel is one running tournament with a reigning champion colour. The finisher is a beam clash, and the BN colour (second colour) always wins it, so the champion is always the BN colour.
- Read the last log row to get the current champion colour and win streak (no rows, or champion not in the colour list: start with `gold`, streak 0).
- Decide the result: if SEED % 10 < 3 the challenger wins (new champion, streak 1), otherwise the champion wins (streak +1). Set env `CHAMP=<champion>` and, only for a challenger win, `CHALL_WINS=1`, in front of the gen.py commands (the loser is then the champion colour, the winner is a new random colour). Colour names: lime, magenta, gold, teal, red, blue, pink, violet, orange.
- Log the row with the NEW champion and streak: `date | seed | powers | winner | title | video id | champion=<colour> streak=<n>`.
- Title: `Champion Gold (3 wins) vs Teal #shorts` or `New Champion! Teal beats Gold #shorts`. Description: one sentence on what happened, then "Who should fight the champion next? Comment a colour!" then the hashtags.
- Skip the old rule about a different title style each time; keep this format so people recognise the series.

## Posting
- Put only the finished mp4 (unique name, e.g. stick-SEED.mp4) on an orphan branch `upload-stick`, force-pushed. Never force-push main. Do not touch the `upload` branch.
- Zapier YouTube `upload_video` (with the connection_id above): video = https://raw.githubusercontent.com/wilderdamann-droid/japan-avenue-videos/upload-stick/<file>, privacy_status "private", made_for_kids false, a short punchy title built from what actually happens (hero colour, one power, the winner), a different title style than recent ones, a 1-2 sentence description ending with #shorts #stickman #animation, a few tags. Do not mention other creators or their series.
- Wait until processingStatus is "succeeded", then update part=status to privacyStatus "public" (same connection_id).
- Append `date | seed | powers | winner | title | video id` to `stick/log.md` on main, `git pull --rebase`, push.
- If the upload may have succeeded, check the channel before retrying, so nothing posts twice.

Never put personal information or keys in this repo: it is public.
