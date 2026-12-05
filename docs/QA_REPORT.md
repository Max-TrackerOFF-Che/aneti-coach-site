# QA report: optimisation branch

Date: 2026-12-05. Branch: `optimization`. Nothing has been merged into `main` or deployed.

## How it was tested

- **Browser:** Chromium only, headless Google Chrome, through Playwright for Python.
- **Emulation only:** viewport, touch and the mobile flag were emulated. **No real devices were tested.**
- **Firefox and WebKit (Safari):** NOT TESTED. Installing them is blocked by the environment's network policy (`cdn.playwright.dev` returns 403). To run them locally:

  ```
  playwright install firefox webkit
  python3 tests/site_check.py --browser webkit --out qa/webkit
  ```

- **Viewports:** all 28 from the brief. There are also 4 extra runs: reduced motion at 1440×900 and 390×844, and no JS at 390×844 and 1440×900.
- **Commands:**

  ```
  python3 tests/site_check.py --root . --out qa/after --label after --exe /usr/bin/google-chrome
  python3 tests/summarize.py qa/after/results.json qa/before/results.json
  ```

- **Lighthouse:** 12.8.2, against a local `python3 -m http.server`, not GitHub Pages. These are lab numbers from one run, not real-user Core Web Vitals.

## Lighthouse (local, one run)

| Profile | Perf | A11y | Best pr. | SEO | FCP | LCP | TBT | CLS | SI |
|---|---|---|---|---|---|---|---|---|---|
| mobile | 96 | 100 | 100 | 100 | 1.2 s | 2.7 s | 0 ms | 0 | 1.3 s |
| desktop | 100 | 100 | 100 | 100 | 0.3 s | 0.6 s | 0 ms | 0 | 0.5 s |

What Lighthouse still flags:

- Cache TTL. GitHub Pages sets roughly 10 minutes, and that can't be changed from the repo.
- "image delivery": it estimates about 67 KB could still be saved on the hero portrait and the video posters.

We have no Lighthouse run for `main`. It wasn't run before the changes, so there are no "before" numbers.

## After (branch `optimization`)

| Viewport | Mode | No h-overflow | Hero CTA visible | Face visible, uncovered | 1×H1 | Menu (open/trap/Esc/restore/outside/link) | Hash + Back | Stage tabs/video | No placeholders | No JS errors / 404 | Targets <24 / <44 px | rAF/s idle |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 320x568 | native | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 2 | 0 |
| 360x640 | native | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 2 | 0 |
| 360x800 | native | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 2 | 0 |
| 375x667 | native | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 2 | 0 |
| 375x812 | native | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 2 | 0 |
| 390x844 | native | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 2 | 0 |
| 393x852 | native | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 2 | 0 |
| 402x874 | native | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 2 | 0 |
| 412x915 | native | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 2 | 0 |
| 414x896 | native | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 2 | 0 |
| 428x926 | native | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 2 | 0 |
| 430x932 | native | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 2 | 0 |
| 440x956 | native | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 2 | 0 |
| 480x960 | native | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 2 | 0 |
| 600x960 | native | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 2 | 0 |
| 768x1024 | native | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 2 | 0 |
| 820x1180 | native | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 2 | 0 |
| 1024x1366 | native | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 8 | 0 |
| 1280x720 | depth | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 12 | 60 |
| 1366x768 | depth | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 12 | 60 |
| 1440x900 | depth | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 12 | 61 |
| 1536x864 | depth | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 12 | 61 |
| 1920x1080 | depth | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 12 | 60 |
| 2560x1440 | depth | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 12 | 27 |
| 3440x1440 | depth | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 12 | 21 |
| 667x375 | native | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 2 | 0 |
| 844x390 | native | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 2 | 0 |
| 932x430 | native | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 / 2 | 0 |
| 1440x900 reduced | native | PASS | PASS | PASS | PASS | n/a | n/a | n/a | PASS | PASS | 0 / 8 | 0 |
| 390x844 reduced | native | PASS | PASS | PASS | PASS | n/a | n/a | n/a | PASS | PASS | 0 / 2 | 0 |
| 390x844 no-JS | native | PASS | PASS | PASS | PASS | n/a | n/a | n/a | PASS | PASS | 0 / 2 |  |
| 1440x900 no-JS | native | PASS | PASS | PASS | PASS | n/a | n/a | n/a | PASS | PASS | 0 / 8 |  |

## Before (`main`)

| Viewport | Mode | No h-overflow | Hero CTA visible | Face visible, uncovered | 1×H1 | Menu (open/trap/Esc/restore/outside/link) | Hash + Back | Stage tabs/video | No placeholders | No JS errors / 404 | Targets <24 / <44 px | rAF/s idle |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 320x568 | native | PASS | FAIL | PASS | FAIL | FAIL | PASS | FAIL | FAIL | FAIL | 1 / 14 | 60 |
| 360x640 | native | PASS | FAIL | PASS | FAIL | FAIL | PASS | FAIL | FAIL | PASS | 2 / 15 | 60 |
| 360x800 | native | PASS | FAIL | PASS | FAIL | FAIL | PASS | FAIL | FAIL | PASS | 2 / 15 | 60 |
| 375x667 | native | PASS | FAIL | PASS | FAIL | FAIL | PASS | FAIL | FAIL | PASS | 2 / 15 | 60 |
| 375x812 | native | PASS | FAIL | PASS | FAIL | FAIL | PASS | FAIL | FAIL | PASS | 2 / 15 | 60 |
| 390x844 | native | PASS | FAIL | PASS | FAIL | FAIL | PASS | FAIL | FAIL | PASS | 2 / 15 | 60 |
| 393x852 | native | PASS | FAIL | PASS | FAIL | FAIL | PASS | FAIL | FAIL | PASS | 2 / 15 | 60 |
| 402x874 | native | PASS | FAIL | PASS | FAIL | FAIL | PASS | FAIL | FAIL | PASS | 2 / 15 | 60 |
| 412x915 | native | PASS | FAIL | PASS | FAIL | FAIL | PASS | FAIL | FAIL | PASS | 2 / 15 | 60 |
| 414x896 | native | PASS | FAIL | PASS | FAIL | FAIL | PASS | FAIL | FAIL | PASS | 2 / 15 | 60 |
| 428x926 | native | PASS | FAIL | PASS | FAIL | FAIL | PASS | FAIL | FAIL | PASS | 2 / 15 | 61 |
| 430x932 | native | PASS | FAIL | PASS | FAIL | FAIL | PASS | FAIL | FAIL | PASS | 2 / 15 | 61 |
| 440x956 | native | PASS | FAIL | PASS | FAIL | FAIL | PASS | FAIL | FAIL | PASS | 2 / 15 | 60 |
| 480x960 | native | PASS | FAIL | PASS | FAIL | FAIL | PASS | FAIL | FAIL | PASS | 2 / 15 | 61 |
| 600x960 | native | PASS | FAIL | PASS | FAIL | FAIL | PASS | FAIL | FAIL | PASS | 2 / 15 | 60 |
| 768x1024 | native | PASS | PASS | PASS | FAIL | FAIL | PASS | FAIL | FAIL | PASS | 9 / 22 | 60 |
| 820x1180 | native | PASS | PASS | PASS | FAIL | FAIL | PASS | FAIL | FAIL | PASS | 9 / 22 | 60 |
| 1024x1366 | depth (!) | PASS | PASS | PASS | FAIL | FAIL | PASS | FAIL | PASS | PASS | 9 / 28 | 104 |
| 1280x720 | depth | PASS | PASS | FAIL | FAIL | FAIL | PASS | FAIL | PASS | PASS | 9 / 28 | 122 |
| 1366x768 | depth | PASS | PASS | FAIL | FAIL | FAIL | PASS | FAIL | PASS | PASS | 9 / 28 | 122 |
| 1440x900 | depth | PASS | PASS | PASS | FAIL | FAIL | PASS | FAIL | PASS | PASS | 9 / 28 | 118 |
| 1536x864 | depth | PASS | PASS | FAIL | FAIL | FAIL | PASS | FAIL | PASS | PASS | 9 / 28 | 114 |
| 1920x1080 | depth | PASS | PASS | PASS | FAIL | FAIL | PASS | FAIL | PASS | PASS | 9 / 28 | 82 |
| 2560x1440 | depth | PASS | PASS | PASS | FAIL | FAIL | FAIL | FAIL | PASS | PASS | 9 / 28 | 42 |
| 3440x1440 | depth | PASS | PASS | PASS | FAIL | FAIL | FAIL | FAIL | PASS | PASS | 9 / 28 | 32 |
| 667x375 | native | PASS | FAIL | PASS | FAIL | FAIL | PASS | FAIL | FAIL | PASS | 9 / 22 | 60 |
| 844x390 | native | PASS | FAIL | PASS | FAIL | FAIL | PASS | FAIL | FAIL | PASS | 9 / 22 | 60 |
| 932x430 | depth (!) | PASS | PASS | FAIL | FAIL | FAIL | n/a | FAIL | PASS | PASS | 9 / 28 | 120 |
| 1440x900 reduced | native | PASS | PASS | PASS | FAIL | n/a | n/a | n/a | FAIL | PASS | 9 / 22 | 0 |
| 390x844 reduced | native | PASS | FAIL | PASS | FAIL | n/a | n/a | n/a | FAIL | PASS | 2 / 15 | 0 |
| 390x844 no-JS | native | PASS | FAIL | PASS | FAIL | n/a | n/a | n/a | FAIL | PASS | 2 / 15 |  |
| 1440x900 no-JS | native | PASS | PASS | PASS | FAIL | n/a | n/a | n/a | FAIL | PASS | 9 / 22 |  |

`n/a`: check not applicable (e.g. no menu toggle or stage test in that run). `(!)` after the mode: depth mode differs from the rule (≥1024×720, mouse, no reduced motion).


## Requirements status

| Requirement | Status | Comment |
|---|---|---|
| Separate branch, no merge or deploy | PASS | `optimization` |
| Responsive 320–3440 px, no horizontal scroll | PASS | 28/28 viewports, Chromium emulation |
| Safe areas, viewport-fit=cover, svh/dvh with fallback, zoom not disabled | PASS (code) / NOT TESTED (real iPhone) | No real device available |
| Hero: CTA visible and not covered, face not cropped, landscape layout, H1 | PASS | Checked by tests on every viewport |
| Marquee decorative, with a pause button | PASS | |
| Menu: all sections, trap, inert, Esc, outside click, link click, aria, aria-current, 44 px | PASS | Results is left out of the menu because the section is hidden |
| Back button and hash links | PASS | Native and depth modes |
| No duplicate visible menus | PASS | 1 visible menu on every viewport |
| Depth only at ≥1024×720 with mouse and no reduced motion, native fallback | PASS | 1024×1366 is touch, so it uses native scrolling |
| rAF stops when idle or hidden, a single loop, reduced motion in JS and CSS | PASS | 0 rAF/s on phones and with reduced motion |
| Keys not captured inside interactive elements | PASS | Space on a tab doesn't move the page |
| Content available without JS | PASS | |
| Formats: for whom, what's included, format, button, 3/2/1 columns | PASS | Wording comes from the old draft and needs checking with Anna (CONTENT_TODO) |
| Results: no fake data, section hidden | PASS | |
| Competitions: accessible tabs, 2×2, one video, posters, lazy loading, pause, controls, error state | PASS | The error state was not triggered in a test |
| Recipes: 1 column, lazy video, accessible states, no placeholders | PASS | |
| Contact: links, sticky mobile CTA with safe area | PASS | |
| srcset, mobile background, posters, explicit dimensions | PASS | |
| Video: H.264 optimised, WebM | PARTIAL | H.264 is done (−54%). WebM was not added, because it is optional and H.264 plays everywhere |
| Fonts: Cyrillic only, swap | PASS | Self-hosted woff2 |
| WCAG 2.2 AA | PARTIAL | Lighthouse 100 and automated checks pass. No manual screen-reader audit was done (NVDA/VoiceOver) |
| SEO: meta, OG, favicon, JSON-LD, robots, sitemap | PASS | See the robots.txt note below |
| Draft notes removed, CONTENT_TODO.md | PASS | |
| Tests in Chromium | PASS | |
| Tests in WebKit and Firefox | NOT TESTED | Network policy blocks the download |
| Real devices | NOT TESTED | |

## Open issues

1. **WebKit/Safari and Firefox were not run.** This matters most for iOS: `svh`, `inert`, autoplay and `backdrop-filter`.
2. **`robots.txt` is not read by crawlers here.** On a project GitHub Pages site the file sits at `/aneti-coach-site/robots.txt`, but crawlers only look at the domain root. It will only work with a custom domain. Submit the sitemap through Search Console instead.
3. **The `ig.me/m/aneti_coach` link needs checking on a phone.** It should open Anna's DMs directly.
4. **Some content needs confirming with Anna.** See CONTENT_TODO.md: formats, results, competition dates and the logos on the background.
5. **The 1024×1366 iPad uses native scrolling**, because it is a touch device with no hover. This follows the brief.

## Deploying (after approval)

1. Review the branch: https://github.com/Max-TrackerOFF-Che/aneti-coach-site/compare/main...optimization
2. Merge `optimization` → `main` through a Pull Request.
3. Settings → Pages → Deploy from a branch → `main` / `(root)`. All asset paths are relative, so they work on `/aneti-coach-site/`.
4. After 1–2 minutes, check https://max-trackeroff-che.github.io/aneti-coach-site/ on a real iPhone and Android phone.
