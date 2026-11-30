# LowLevel Labs daily Shorts — runbook

Every day: write 10 new 60-second embedded-systems Shorts, render them, and publish them
**publicly** on the **LowLevelLabs** YouTube channel (`@lowlevellabsdev`, channel id
`UCEB7BoLU5Wx8J6wqorA0z7g`). Same format every time: dark navy + orange brand, animated
text, code, and **block diagrams**, narrated by the Kokoro voice **am_michael** (US male, speed 1.1),
soft generated music ducked under the voice, 1080×1920, 52–62 s each.

## 0. Setup (fresh workspace)
```bash
git clone --depth 1 -b shorts-pipeline https://github.com/Hardik7503/lowlevellabs-site ~/site
# The pipeline lives ONLY on the shorts-pipeline branch. Never push to or merge into main (that is the live website).
pip install --break-system-packages -q kokoro-onnx soundfile numpy pillow
export KOKORO_DIR=~/tts        # make_short.py downloads the model here on first run (~350 MB, from GitHub)
fc-list | grep -q Inter-Bold || echo "Inter font missing: pip/npm install it or apt-get install fonts-inter"
which ffmpeg
```

## 1. Pick 10 topics
Take the first 10 entries in `topics.md` whose slug is **not** in `posted.json`. If fewer than 10 remain,
add new topics to `topics.md` first (embedded C, MCU internals, protocols, RTOS, embedded Linux,
hardware basics, interview questions). Never repeat a posted slug.

## 2. Write one spec per topic → `specs/<YYYY-MM-DD>/<slug>.json`
Copy the structure of `specs/example-dma.json`. Rules:
- **6–8 beats**; the "Follow LowLevel Labs" outro is appended automatically.
- **Narration (`say`) totals 105–125 words** across the beats (excluding the outro). That lands at 52–62 s.
  Write it to be spoken: short sentences, spell out acronyms that a TTS would mangle
  (`I S R`, `Free R T O S`, `P L L`, `B S S`), numbers as words when it reads better.
- Beat 1 is a **hook** (big `h`, under 5 s). Then explain, then a practical rule / fix / gotcha.
- **At least 2 beats use a `blocks` diagram** (and `"packets": true` on one of them so data visibly flows).
- **Accuracy first.** Only state things you are sure are true; if a detail varies by chip, say "on Cortex-M" /
  "on STM32" etc. Never invent statistics. Keep it generic: only public chips/vendors as examples, nothing about
  any employer, customer or confidential project.
- `title` ≤ 100 chars, ends with `#embedded #shorts`-style tags. `description`: 2–3 plain sentences,
  then `Full deep-dive: https://lowlevellabs.in`, then 6–8 hashtags.

### Elements (each beat: `{"say": "...", "els": [ ... ]}`)
| t | fields | notes |
|---|---|---|
| `kicker` | text | small orange label at the top of the beat |
| `h` | text, size (default 84; 70–100) | big headline. `*word*` = orange highlight |
| `p` | text, size (default 50) | paragraph |
| `code` | lines[], size, title, per, bad[], good[] | max line length: size 36 → 39 chars, 34 → 41, 32 → 44, 30 → 47. `bad`/`good` = line indexes to tint red/green |
| `bullets` | items[], mark (`•` `✓` `✗`), size | 2–4 items |
| `blocks` | rows[[...]], edges[[from,to,label]], hot[], packets, bh, hgap, vgap | box name `"DMA|controller"` = label + small subtitle; edges reference the full name. 1–3 boxes per row, 1–4 rows |
| `flow` | items[] (`"label|sub"`), hot[], bh, per | vertical step list with arrows (good for sequences, 3–6 steps) |
| `pair` | left[label,sub], right[label,sub], arrow, broken | two boxes and an arrow (`broken:1` = red) |
| `at` | any element | seconds after beat start when it appears (default 0.25 + 0.55·index) |

Each beat must fit between y≈290 and 1500 px — the renderer raises an error if a beat is too tall or a code line too wide.
Usually: kicker + one big element + one short paragraph.

## 3. Preview, then render
```bash
cd ~/site/tools/shorts
python3 make_short.py specs/DATE/SLUG.json /tmp/out --preview   # contact sheet; LOOK at it (Read the png)
python3 make_short.py specs/DATE/SLUG.json /tmp/out             # ~100 s each; prints {"seconds":..,"ok":..}
```
Fix and re-render anything over 62 s or under 50 s (trim/extend narration). Look at every preview sheet:
no overlapping text, diagrams readable, nothing cut off.

## 4. Host the videos for the browser
The upload runs in the owner's Claude desktop **built-in browser**, which fetches the files from GitHub raw.
Push an orphan branch named `shorts-YYYY-MM-DD` containing only today's MP4s (plain push, never force):
```bash
D=$(date +%F); cd /tmp && rm -rf up && mkdir up && cd up && git init -q && cp /tmp/out/*.mp4 . && git add . \
 && git -c user.name=Claude -c user.email=noreply@anthropic.com commit -qm "Shorts for upload $D" \
 && git push https://github.com/Hardik7503/lowlevellabs-site HEAD:refs/heads/shorts-$D
```

## 5. Upload (built-in browser on the owner's computer)
1. Open `https://studio.youtube.com/channel/UCEB7BoLU5Wx8J6wqorA0z7g/videos/upload?d=ud`.
   Confirm the page is the **LowLevelLabs** channel (not "hardik"). If it is the wrong channel, switch via
   `https://www.youtube.com/channel_switcher` → LowLevelLabs first. If signed out, stop and report.
2. Set the tab viewport to 1400×900 (resize_window) so dialogs fit; reset to `desktop` at the end.
3. For each video: navigate to the upload URL again, paste `upload.js` into javascript_tool, then
   `await up('shorts-YYYY-MM-DD', 'SLUG.mp4', TITLE, DESCRIPTION)`. One video per navigation.
4. After all uploads open `https://studio.youtube.com/channel/UCEB7BoLU5Wx8J6wqorA0z7g/videos/short` and
   check every new Short shows **Public**. A row showing **Draft** → click "Edit draft", choose
   "No, it's not made for kids", Next ×3, Public, Publish.
5. If YouTube says the daily upload limit is reached, stop, keep the rest for tomorrow (don't add them to posted.json).

## 6. Record and report
Append `{"date","slug","url"}` for each **published** Short to `posted.json`, commit the specs + posted.json and
push to the **shorts-pipeline** branch (`git push origin HEAD:shorts-pipeline`, never main), and send the owner a short message: the 10 titles with links, anything
skipped and why.
