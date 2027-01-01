# Put the eels back in Ely

A community campaign site for the River Great Ouse in Ely. The site uses GitHub Pages' built-in Jekyll support; no custom workflow or JavaScript framework is needed.

## Edit the site

The words on the inside pages live in `content/`: `about.md`, `history.md`, `how-we-got-here.md`, `eels.md`, `help.md`, `news.md`, `evidence.md` and `progress.md`. Edit them directly on GitHub using ordinary Markdown. Keep the first `#` heading and use `##` for sections. News entries should have dated `##` headings, newest first; the first two also appear on the home page. The home-page introduction and cards are in `index.html`.

For links between pages, use Jekyll's `relative_url` filter, for example `[Help]({{ '/help/' | relative_url }})`; this also works under the GitHub Pages project path. The site layout is in `_layouts/` and styling is in `assets/css/style.css`. The hero illustration is an original AI-generated illustration, not a photograph.

When a campaign email address is ready, put it in the `campaign_email` setting in `_config.yml`, between the quotes. A contact link will then appear on the help page. Leave it empty until then.

## GitHub Pages

In repository Settings → Pages, select **Deploy from a branch**, then the branch and `/ (root)` folder. The site is configured for `https://samdporter.github.io/put-the-eels-back-in-ely/`. If the repository name or account changes, update `baseurl` and `url` in `_config.yml`.

For an exact local build, install the GitHub Pages gem and run `jekyll serve --baseurl /put-the-eels-back-in-ely`. Alternatively, `python scripts/build-preview.py` makes a local approximation with Python 3 and Pandoc; run `python -m http.server --directory preview` and visit `http://localhost:8000/put-the-eels-back-in-ely/`. Rebuild the preview after editing. GitHub Pages itself does not need this script or Pandoc.

Evidence and progress are published at `/evidence/` and `/progress/`. Their source data is kept in `data/`; preserve source links, dates, and any limitations when updating the pages or datasets. Tables scroll horizontally on small screens.

The catchment map is at `/map/`. Its page, styles, scripts, and geographic data are maintained in `map.html`, `assets/css/map.css`, `assets/js/`, and `assets/data/`. Keep the geographic source and licence information with the data when updating it.
