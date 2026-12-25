<p align="center"><img src="docs/images/icon.png" width="96" alt="Speed Media 2"></p>

<h1 align="center">Speed Media 2</h1>

<p align="center">Playback speed from 0.25x to 4x on YouTube and YouTube Music, remembered per channel, plus a few layout fixes. Light, local and with no network access.</p>

<p align="center">

[![build](https://github.com/magnogoulart/speed-media-2/actions/workflows/build.yml/badge.svg)](https://github.com/magnogoulart/speed-media-2/actions/workflows/build.yml) ![version](https://img.shields.io/badge/version-2.1.2-blue) ![license](https://img.shields.io/badge/license-all%20rights%20reserved-lightgrey) ![data collection](https://img.shields.io/badge/data%20collection-none-brightgreen)

[Leia em português](README.pt-BR.md)

</p>

## Install

| Browser | Store |
| --- | --- |
| Firefox | [addons.mozilla.org](https://addons.mozilla.org/firefox/addon/speed-media-2/) (in review) |
| Chrome | Chrome Web Store (coming soon) |
| Edge | Edge Add-ons (coming soon) |

![Speed Media 2](docs/images/screenshot.png)

## Features

- Speed from 0.25x to 4x: quick buttons from 0.5x to 4x and a fine slider in 0.05 steps. Audio keeps its pitch.
- Per-channel speed: on a video, click "Remember Nx for this channel". Saved channels are listed in the Channels tab.
- Separate speed for YouTube Music.
- Live streams start at 1x and never get the saved speed applied automatically.
- Open videos in normal, theater, full window (YouTube header kept) or full screen on the first click.
- Hide Shorts everywhere; Shorts links open in the regular player, with speed control.
- Distraction-free options: hide the home feed, related videos, comments, live chat and end cards.
- Videos in tabs opened in the background wait until you look at the tab; playlists keep playing normally.
- Answers "Are you still watching?" automatically.

## Keyboard shortcuts

| Keys | Action |
| --- | --- |
| `Alt+. / Alt+,` | next / previous speed |
| `Alt+Shift+. / Alt+Shift+,` | +0.1x / -0.1x |
| `Alt+0` | toggle 1x and the last speed |
| `hold Alt+B` | double speed while held (max 4x) |
| `Alt+P` | picture-in-picture (Chrome and Edge) |
| `Alt+L` | loop the video |

Shortcuts can be changed in `chrome://extensions/shortcuts`, `edge://extensions/shortcuts` or, in Firefox, `about:addons` > gear > Manage Extension Shortcuts.

## Privacy and permissions

No data collection, no server, no analytics and no network requests made by the extension. It runs only on youtube.com, music.youtube.com, m.youtube.com.

| Permission | Why |
| --- | --- |
| `storage` | keeps your settings and saved channels on your device |

Full policy: [PRIVACY.md](PRIVACY.md)

## How it works

- No background script at all. The popup only loads when you click the icon.
- Event-driven content script: it reacts to media events (captured at the document level), YouTube's internal navigation event, tab visibility and the keyboard. No polling timers and no observer on the whole page.
- Live detection watches only the `class` attribute of the player element (`ytp-live`), with infinite duration as a fallback.
- The speed in effect is resolved by context: live stream > saved channel > YouTube Music > YouTube default.
- Layout options are plain CSS switched on and off by classes on `<html>`.
- The popup asks the active tab for its context with `tabs.sendMessage`, so the extension does not need the `tabs` permission.

## Build from source

Requires Python 3.10+ and Pillow.

```
pip install pillow
python3 build.py
```

Output in `dist/`: `speed-media-2.zip` (Chrome and Edge) and `speed-media-2-firefox.zip` (Firefox). To try it unpacked, load `dist/speed-media-2` in `chrome://extensions` with Developer mode on.

## Tests

76 end-to-end checks run in headless Chromium against mocked pages, with Playwright.

```
pip install playwright pillow
python3 -m playwright install chromium
python3 build.py
sh tests/run_all.sh
```

Set `CHROME_PATH` to use another Chromium build. Branded Google Chrome 137+ no longer loads unpacked extensions from the command line, so use Chromium or Chrome for Testing.

| Test | Covers |
| --- | --- |
| `tests/vyt_test.py` | speed shortcuts, 4x ceiling, YouTube Music kept separate, other sites untouched |
| `tests/speed11_test.py` | Shorts, theater, full window, full screen on first click |
| `tests/speed12_test.py` | per-channel speed, shortcuts, boost, popup effects |
| `tests/live_test.py` | live streams start at 1x |

## Project structure

```
src/            extension code (content script, popup, CSS)
fx/             small shared UI effects module (popup only)
build.py        builds dist/ for Chrome/Edge and Firefox
tests/          end-to-end tests with mocked YouTube pages
docs/           LEIA-ME.md shipped inside the package, store images
```

## Releases

Each GitHub Release tagged `vX.Y.Z` (the same version as the manifest) gets the store packages attached automatically by GitHub Actions. See [CHANGELOG.md](CHANGELOG.md).

## License

Copyright (c) 2026 Magno Goulart. All rights reserved. The source is public so anyone can check what the extension does; it may not be copied or redistributed. See [LICENSE](LICENSE).

## Contact

speedmedia2@magnogl.com · [issues](https://github.com/magnogoulart/speed-media-2/issues)
