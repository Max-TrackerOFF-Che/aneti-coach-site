Відео етапів: nabir.mp4, sushka.mp4, pidgotovka.mp4, scena.mp4 (MP4 H.264, без звуку, 540 px завширшки, +faststart).
До кожного: постер <name>.webp (перший кадр) і розмитий фон <name>-blur.webp (54x96).

Як підготувати нове відео (ffmpeg):
  ffmpeg -i in.mp4 -an -vf "scale=540:-2" -c:v libx264 -profile:v high -preset slow -crf 27 -pix_fmt yuv420p -movflags +faststart name.mp4
  ffmpeg -ss 0.6 -i name.mp4 -frames:v 1 -c:v libwebp -quality 72 name.webp
  ffmpeg -i name.webp -vf "scale=54:96,gblur=sigma=3" -c:v libwebp -quality 60 name-blur.webp

recipe-oat-cocoa.mp4 — відео-рецепт зі звуком (480x854), постер recipe-oat-cocoa.webp.
