# mediainnovation.eu

The website of Indrek Ibrus, Professor of Media Innovation at Tallinn University.

The pages are plain HTML, hosted on GitHub Pages. Don't edit the `.html` files in this folder: they are built from `source/`.

- `source/pages/` holds the text of each page
- `source/publications.json` holds the publication list. Add an entry there and it appears on the site, in Harvard style
- `source/art.py` draws the theme pictures
- `assets/` holds the styles, script, fonts and icon

To rebuild the site after a change: `python3 source/build.py` (no other software needed).
