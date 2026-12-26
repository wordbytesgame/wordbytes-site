# wordbytes-site

The website of WordBytes, a series of short word games for iPhone and iPad: <https://wordbytes.games>. Plain files on
GitHub Pages, with no scripts, no cookies and nothing loaded from other sites.

- `.well-known/apple-app-site-association` lets the app open the links friends send each other, `/link-up#...`. Apple
  wants it at that address over HTTPS, with no redirect. `.nojekyll` makes GitHub Pages serve the folder.
- `link-up.html` is what a friend without the app sees. The puzzle is in the part of the link after `#`, which browsers
  don't send to the site.
- `index.html`, `404.html` and `style.css` are the rest. Pages ask search engines not to list them until the app is out.
- `tools/draw.py` draws the pictures: `uv run --no-project tools/draw.py` (needs Google Chrome).
- `tools/check.sh` checks the live site.

A push to `main` puts the site live. Links already sent keep this domain and the path `/link-up`: neither may change.

All rights reserved.
