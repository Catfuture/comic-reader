# Manhwa Reader V5.0

Static HTML/CSS/JS reader. No backend. Only publish images you have permission to distribute; GitHub Pages is normally public.

## Local
Add images under `data/<comic>/<chapter>/page_001.jpg` (unpadded or mixed padding also accepted). Add `cover.jpg` in comic folder. Run `python generate_data.py --dry-run`, then `python generate_data.py` and `python -m http.server 8000`. Open http://localhost:8000.

Generator preserves existing titles, descriptions, genres and chapter titles. Gaps, duplicate numeric pages and incompatible image names exclude the affected chapter. It does not validate image contents. Back up metadata before regenerating. Reader uses exact filenames in `pages` and loads images near the viewport only for the selected chapter. Reading progress is local to a browser and stored by page, not exact pixel. No real comic images are included.

## Deploy
Create a GitHub repository (public for GitHub Free Pages), commit the project contents to main. In Settings > Pages choose GitHub Actions as Source. Run Deploy Manhwa Reader from Actions (or push to main). The workflow regenerates metadata in the build artifact, not in the source branch, and publishes only HTML, CSS, JS and data. Commit locally generated JSON too to preserve metadata edits and keep local and online data consistent. The workflow stops if the published files reach 1,000,000,000 bytes. Check warnings in Actions logs. The sample catalog has no actual chapter images; add authorized images before deployment.

URL: https://USERNAME.github.io/manhwa-reader/ (replace USERNAME and repo name).

For future updates: add images, generate JSON locally, git add data, commit and push. GitHub Pages limits: https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits

## V6.0 – PIN gate
Default PIN: 123456. Change `const PIN` in `js/auth.js` to a six-digit string. All three HTML pages start locked and load their respective application script only after unlocking. Session storage retains access during navigation and reload in the same tab; use the Lock button to end the session. No reading progress is deleted. This is a client-side UI gate only: PIN, metadata and images are publicly accessible on GitHub Pages, including by direct URL. For real privacy, use authenticated hosting that protects every asset. The existing Pages workflow includes the new CSS and JS automatically.
