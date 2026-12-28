# MoonWalk

Custom firmware for the Sony NW-A55 Walkman digital music player.

## Website

Everything to edit is in [`src/`](src/). The Install, Docs and Support pages are Markdown files in
[`src/content/`](src/content/). The layouts are [Jinja](https://jinja.palletsprojects.com/) templates in
[`src/templates/`](src/templates/). Each page has its own (`overview.html`, `install.html`, `docs.html`, `support.html`),
and all inherit from `base.html` (tabs, heading and footer). A page's heading and description are set in its
template; the Markdown files hold only content. A template shows a Markdown file with
`{% markdown "content/docs.md" %}`, with the path written from `src/`.

In [`src/content/support.md`](src/content/support.md), each `##` heading is a question and the text below it is the answer;
the template lays them out to open when clicked, and holds the rest of that page.
Preview with [uv](https://docs.astral.sh/uv/), which sets up the Python environment the first time:

```
uv run tools/build_site.py
open _site/index.html
```

The Overview
page is [`src/templates/overview.html`](src/templates/overview.html). Styles are in [`src/styles.css`](src/styles.css)
and images in [`src/static/`](src/static/). The preview is built into
`_site/`, which is rebuilt each time, so don't edit anything there. Pushing to `main` publishes the site.

The features on the Overview page are in [`src/content/features.md`](src/content/features.md), in the order they are shown.
[`src/carousel.js`](src/carousel.js) shows them one at a time; `--slide-time` in the stylesheet sets how long each stays.
Each one is a `##` heading, its text, and its screenshot on a line of its own, with the path written from `src/`:

```
## Color Scheme

Choose the color of the home screen icons.

![The Color Scheme list](static/screenshots/device/color-scheme-settings.png)
```

## License

GPL-2.0-or-later, see [`LICENSE`](LICENSE).
