# Spare Accent

Thirty one-minute lessons in American pronunciation for Indian English speakers: a site to practise on, and a vertical video per day for Instagram Reels and YouTube Shorts. The site also has sentences to fix (`/speaking`), role-plays (`/conversations`), casual talk (`/casual`) and a beginner page in Kannada (`/kannada`).

## Change a lesson

Edit `scripts/lessons.py`, then for day 5:

```sh
python3 scripts/lessons.py      # lessons.json
pnpm voice 5                    # speak it (Kokoro, runs locally, free)
pnpm check-voice 5              # Whisper listens back and lists mismatches
pnpm stills 5                   # caption cards
pnpm video 5                    # studio/out/male/day-05.mp4 and public/media/m/5/
pnpm captions                   # studio/captions.md
```

Commands make the male voice. Put `VOICE=f` in front of the voice, check-voice and video commands for the female one, and run both when a lesson changes.

Listen to every clip before posting. Whisper catches wrong words, not a slightly wrong vowel. To correct a pronunciation, set `say_word` or `say_line` with phonemes, as day 16 does.

## Change the speaking and conversation pages

Edit `src/data/speaking.json`, then for sentence 4 run `uv run scripts/speaking.py speaking 4` with `VOICE=m` and again with `VOICE=f`. `pnpm check-voice speaking` listens back. Conversations work the same way with `src/data/talk.json` and `talk` in place of `speaking`, and so do `kannada` and `casual`. Have a Kannada speaker read any change to `kannada.json`.

## Post

Videos are in `studio/out/` (not in git), text to paste in `studio/captions.md`. Schedule a week at a time in Instagram and YouTube Studio, with the AI-generated content label on.

When the accounts exist, put their full URLs in `src/data/site.json`. The Follow buttons appear on the next deploy.

## Share pictures

`node scripts/images.mjs` makes the preview picture for every page. Run it after changing a lesson’s name or word.

## Search

Titles and descriptions are in each page, structured data in `src/layouts/Base.astro` and the pages, the home page questions in `src/data/faq.json`, and the summary for AI assistants at `/llms.txt`.

## Site

`pnpm dev` to run it, `node scripts/test.mjs <url>` to test it, `vercel deploy --prod` to ship it. There is no backend: progress is in localStorage, recordings stay in the tab, reminders are calendar entries.
