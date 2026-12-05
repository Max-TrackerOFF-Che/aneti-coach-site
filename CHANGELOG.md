# Changelog

## 2026-12-05 — branch `optimization` (not merged)

### Navigation
- One menu instead of two. The separate mobile drawer and the burger in the hero are gone. The floating burger (`#fnav`) is the only menu.
  - On phones, tablets and short landscape screens it is always visible.
  - On desktop the hero shows the header links, and the burger appears after the first screen. On desktop it still opens on hover.
- The menu includes every section: Початок, Про мене, Формати, Змагання, Рецепти, Instagram, Записатися.
- Opening the menu by click, tap or keyboard makes it modal:
  - focus is trapped inside, `main` is `inert`, and `aria-expanded`/`aria-controls` are set
  - Escape closes it and returns focus to the button
  - it also closes on an outside click or a link click
- The current section is marked with `aria-current`.
- Depth mode: section links update `history`, so the Back button works. Opening a URL with `#section` jumps to that section, and focus moves into it.
- Added a skip link ("Перейти до змісту").

### Hero
- Semantic `<h1>`: "Анна Гончарук — персональна та онлайн-тренерка".
- Mobile layout:
  - the booking button is now visible (before, it was hidden at ≤640px), full width, 52px tall
  - a gradient keeps the text readable
  - the face is never cropped or covered (checked by the tests)
- Compact layout for phones in landscape: portrait on the right, text and button on the left.
- The marquee is `aria-hidden` and has a pause button (`aria-pressed`).
- Sizes use `svh` with a `vh` fallback, safe areas use `env(safe-area-inset-*)`, and the viewport has `viewport-fit=cover`. Zoom is not disabled.
- Portrait uses `srcset` (480/768/1075 px) with `sizes`. It no longer fades in from `opacity:0`, so the browser registers it as LCP.

### Depth mode
- It turns on only when all of these hold: width ≥1024, height ≥720, mouse (`hover:hover` and `pointer:fine`), and no `prefers-reduced-motion`. The decision is made before first paint.
- If a scene would need shrinking below 82%, the site falls back to normal scrolling. Compact depth styles let it fit on 1280×720 and 1366×768.
- Arrow, Page and Space keys are no longer captured inside links, buttons, tabs, video or `summary`, or while the menu is open.
- Tabbing to an element in another scene brings that scene forward. Scenes are no longer `visibility:hidden`, so keyboard users can reach them.
- It reacts to resizes and media-query changes: rotation, plugging in a mouse, reduced motion.

### Animation and performance
- One shared `requestAnimationFrame` loop. It runs only in depth mode and stops when the tab is hidden. Phones and normal scrolling run 0 rAF per second.
- Particles and the JS camera run only in depth mode. On phones the background "breathes" with a CSS animation, which is off under reduced motion.
- Sections fade in with IntersectionObserver. Without JS all content is visible.
- Background: the SVG `<image>` became `<picture>`, with a portrait crop for phones (`img/stage-bg-m.webp`, 8 KB).
- Fonts are self-hosted: Dela Gothic One and Geologica, Cyrillic and Latin subsets only, woff2, `font-display:swap`, with the Cyrillic files preloaded. No requests to Google Fonts.
- Stage videos re-encoded to 540px H.264 CRF 27 with `+faststart` and no audio track: 8.7 MB → 4.0 MB in total. The recipe video is unchanged, because re-encoding it did not make it smaller.

### Sections
- Formats: each service now has "Для кого", "Що входить", "Формат" and its own booking button. Layout is 3 / 2 / 1 columns.
- Results: removed from the site and the menu until real data exists (see CONTENT_TODO.md).
- Competitions:
  - accessible tabs: `tablist`/`tab`/`tabpanel`, roving tabindex, arrow keys plus Home and End; 2×2 on phones, labels wrap without breaking words
  - one `<video>` instead of two; a blurred poster image replaces the duplicate video
  - lazy loading with `preload="none"`, autoplay only while on screen, pause when off screen or the tab is hidden
  - a visible play/pause button and a status for loading and errors
- Recipes:
  - placeholder cards removed
  - one column on narrow screens
  - the video loads only on a button press, then shows native controls
  - error status
  - only one video plays at a time across the whole page
- Contact: address links to Google Maps, Instagram is a link, `<address>` markup.
- Mobile sticky booking button with a safe area. It is hidden on the first screen and in the contact section.
- Removed draft notes and the "Чорновий макет сайту" line. Open questions moved to CONTENT_TODO.md.

### Accessibility
- Buttons use `#187a52` (white text contrast 5.3:1) instead of `#1d8a5e` (4.3:1). The brand green stays as the accent.
- Focus outline is visible on both dark and cream backgrounds.
- Touch targets are at least 24px everywhere and 44px for menus, buttons and tabs.
- `prefers-reduced-motion` is honoured in both CSS and JS.

### SEO
- Added a description, canonical, Open Graph and Twitter tags, `og-image.jpg` (1200×630), favicon (SVG, 32px PNG and apple-touch) and `theme-color`.
- Added Person JSON-LD with verified facts only: name, Instagram, city, gym.
- Added `robots.txt` and `sitemap.xml`.

### Tests
- `tests/site_check.py`: Playwright tests on 28 viewports, plus reduced motion and no-JS runs, with screenshots.
- `tests/summarize.py`: builds the PASS/FAIL matrix.
