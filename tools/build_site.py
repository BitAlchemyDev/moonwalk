"""Build the website into _site/ from src/: the Jinja templates in templates/, filled from the Markdown in content/.

Usage: uv run tools/build_site.py
"""
import html
import re
import shutil
import sys
from pathlib import Path

import jinja2
import jinja2.ext
import jinja2.nodes
import markdown
from markupsafe import Markup

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
OUT = ROOT / "_site"
PAGES = ["install", "docs", "support"]      # the tabs after Overview, in order
TABS = [("index", "Overview")] + [(name, name.title()) for name in PAGES]


def read(path):
    """A text file under src/."""
    if not (SRC / path).is_file():
        sys.exit(f"there is no file src/{path}")
    return (SRC / path).read_text(encoding="utf-8")


class MarkdownTag(jinja2.ext.Extension):
    """{% markdown "content/docs.md" %} in a template puts that file there, as HTML. The path is written from src/."""
    tags = {"markdown"}

    def parse(self, parser):
        line = next(parser.stream).lineno
        call = self.call_method("_render", [parser.parse_expression()])
        return jinja2.nodes.Output([call]).set_lineno(line)

    def _render(self, path):
        return Markup(markdown.markdown(read(path), extensions=["tables", "toc"]))


def sections(path):
    """The parts of a Markdown file that start with a "##" heading: the heading and the HTML below it."""
    body = markdown.markdown(read(path), extensions=["tables"])
    return [{"title": Markup(title), "text": Markup(text.strip())}
            for title, text in re.findall(r"<h2>(.*?)</h2>(.*?)(?=<h2>|\Z)", body, flags=re.S)]


def features(path):
    """The sections of a Markdown file, with the picture of each taken out of its text."""
    out = []
    for section in sections(path):
        title, text = str(section["title"]), str(section["text"])
        pictures = re.findall(r'<p><img alt="([^"]*)" src="([^"]*)"[^>]*/></p>', text)
        if len(pictures) > 1:
            sys.exit(f"{path}: {title!r} has more than one picture")
        picture = None
        if pictures:
            alt, src = map(html.unescape, pictures[0])
            if not (SRC / src).is_file():
                sys.exit(f"{path}: there is no picture at src/{src}")
            picture = {"src": src, "alt": alt}
        text = re.sub(r"<p><img [^>]*/></p>", "", text).strip()
        out.append({"title": Markup(title), "text": Markup(text), "picture": picture})
    return out


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    # content/ and templates/ go into the generated pages rather than being copied as they are
    shutil.copytree(SRC, OUT, ignore=shutil.ignore_patterns(".DS_Store", "content", "templates"))
    templates = jinja2.Environment(loader=jinja2.FileSystemLoader(SRC / "templates"), autoescape=True,
                                   undefined=jinja2.StrictUndefined, keep_trailing_newline=True,
                                   extensions=[MarkdownTag])

    templates.globals.update(features=features, sections=sections)

    def write(name, template, **values):
        text = templates.get_template(template).render(tabs=TABS, current=name, **values)
        (OUT / f"{name}.html").write_text(text, encoding="utf-8")
        print(f"wrote _site/{name}.html")

    write("index", "overview.html")
    for name in PAGES:
        write(name, f"{name}.html")


if __name__ == "__main__":
    main()
