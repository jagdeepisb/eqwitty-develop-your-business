"""Build a single offline reading edition from the founder-facing Markdown sources."""
import argparse
import base64
import hashlib
import html
import json
from pathlib import Path
import posixpath
import re

import markdown

ROOT = Path(__file__).resolve().parents[1]
CHAPTERS = {
    "methodology.md": "method", "handbook/decisions.md": "routes",
    "handbook/decision-checks.md": "checks", "examples/pricing-lifecycle.md": "pricing",
    "examples/model-plans.md": "plans", "examples/worked-example.md": "software",
    "templates/decision-record.md": "record", "templates/fieldwork.md": "fieldwork",
    "templates/commercial-handoff.md": "handoff", "templates/decision-review.md": "review",
    "research/sources.md": "sources",
}
FONTS = {
    "Space Grotesk": ("SpaceGrotesk-Bold.ttf", 700, "7209bbb75fc0f5c546a5f5773b0db74ffc6abf04c2148c1105cace5765a96bdb"),
    "DM Sans": ("DMSans-Regular.ttf", 400, "a95a338942aa357145427be7c963ff691f9fe859c3512d9c0483e1914d57a208"),
}


def data_uri(data, mime):
    return "data:" + mime + ";base64," + base64.b64encode(data).decode("ascii")


def style():
    rules = []
    for family, (filename, weight, digest) in FONTS.items():
        data = (ROOT / "assets/fonts" / filename).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError("Bundled font differs from the pinned original")
        rules.append(f"@font-face{{font-family:'{family}';font-weight:{weight};"
                     f"src:url('{data_uri(data,'font/ttf')}') format('truetype');}}")
    return "\n".join(rules) + (ROOT / "publication/design.css").read_text(encoding="utf-8")


def chapter(path, anchor):
    source = (ROOT / path).read_text(encoding="utf-8")

    def link(match):
        label, target = match.groups()
        if target.startswith("https://"):
            return match.group()
        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(path), target))
        if resolved in CHAPTERS:
            return f"[{label}](#{CHAPTERS[resolved]})"
        return label + " (in the source checkout)"

    source = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, source)
    source = re.sub(r"^(#{1,5}) ", r"#\1 ", source, flags=re.M)
    return f'<section id="{anchor}">' + markdown.markdown(source, extensions=["tables","fenced_code"]) + '</section>'


def render():
    entries = json.loads((ROOT/"publication/entries.json").read_text(encoding="utf-8"))
    resource, prompt_entry = entries["resources"], entries["ai_prompts"]
    prompt = (ROOT/prompt_entry["source"]).read_text(encoding="utf-8")
    def banner(mode):
        data = (ROOT/f"assets/banner-{mode}.svg").read_bytes()
        return data_uri(data, "image/svg+xml")
    sections = "".join(chapter(path, anchor) for path,anchor in CHAPTERS.items())
    notices = "\n\n".join((ROOT/"assets/notices"/name).read_text(encoding="utf-8")
                           for name in ("SpaceGrotesk-OFL.txt","DMSans-OFL.txt"))
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(resource['title'])}</title>
<style>{style()}</style></head><body><main>
<picture><source media="(prefers-color-scheme: dark)" srcset="{banner('dark')}">
<img src="{banner('light')}" alt="eqwitty. Better business decisions. An open methodology."></picture>
<h1>{html.escape(resource['title'])}</h1><p>{html.escape(resource['description'])}</p>
<nav aria-label="Sections"><a href="#method">Method</a><a href="#prompt">Copy AI prompt</a>
<a href="#routes">Decisions</a><a href="#checks">Worked checks</a><a href="#record">Workpapers</a>
<a href="#sources">Sources</a></nav>
<section id="prompt"><h2>Founder decision prompt</h2><p>{html.escape(prompt_entry['description'])}</p>
<label for="prompt-text">Complete prompt</label><textarea readonly id="prompt-text" spellcheck="false">{html.escape(prompt)}</textarea>
<div class="prompt-controls"><button type="button" id="copy">Copy prompt</button> <span role="status" id="status"></span></div></section>
{sections}<footer><p>Original teaching materials by Eqwitty contributors, CC BY 4.0. Original code under MIT. Eqwitty branding reserved.</p>
<details><summary>Font attribution and notices</summary><pre>{html.escape(notices)}</pre></details></footer>
</main><script>
document.getElementById('copy').addEventListener('click', async () => {{
 const field = document.getElementById('prompt-text');
 const status = document.getElementById('status');
 try {{ await navigator.clipboard.writeText(field.value); status.textContent = 'Prompt copied.'; }}
 catch {{ field.focus(); field.select(); status.textContent = 'Prompt selected. Use your copy command.'; }}
}});
</script></body></html>"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path,help="New HTML file, existing directory")
    args = parser.parse_args()
    page = render()
    try:
        with args.output.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(page)
    except OSError as error:
        parser.exit(2,str(error) + "\n")
