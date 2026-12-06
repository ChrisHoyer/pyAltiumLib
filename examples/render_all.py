"""
Render every Altium library in a folder to SVG and build one HTML overview page.

Input (the data folder)
    All .SchLib, .PcbLib and .IntLib files in the data folder, including subfolders. The default is
    examples/data next to this script; another folder can be given as the first argument.
    Other files in the folder are listed in the sidebar but not read.

Output (examples/results)
    - One SVG per part, 400 x 400 px, in a folder tree that mirrors the data folder:
      results/<subfolders>/<library name>/<part name>.svg
    - results/index.html, the overview page to open in a browser:
        * left: the tree of the data folder; libraries that could be read are links
        * right, for the selected library:
            - "Records": every part with a table of its records, the record type with its record ID,
              e.g. "SchPin (2)", and all parsed attributes; IntLib parts also show their source (SchLib/PcbLib)
            - "Preview": the drawing of every part
                * PCB footprints: one checkbox per used layer (Top Layer, Top Solder, Mechanical 13, ...)
                  to show or hide it
                * multi-part schematic symbols: radio buttons A, B, C ... / All to show one sub-part
            - a parse or drawing error is shown in red in place of the preview
    The console prints one line per library with the number of parts and failed parts.

Usage
    python examples/render_all.py                      # reads examples/data
    python examples/render_all.py path/to/libraries    # reads another folder

The script imports pyaltiumlib from the src folder of this repository, not an installed package.
"""
import html
import re
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))  # use the local source, not an installed package

import pyaltiumlib
import svgwrite

DATA = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE / "data"
RESULTS = HERE / "results"
SIZE = 400


def safe_name(name):
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name).strip() or "_"


# PCB records don't store their record id; mirror of the RecordID dispatch in pcblib/footprint.py
PCB_RECORD_IDS = {"PcbArc": 1, "PcbPad": 2, "PcbVia": 3, "PcbTrack": 4, "PcbString": 5,
                  "PcbFill": 6, "PcbRegion": 11, "PcbComponentBody": 12}


def record_row(record):
    """("Type (id)", [(attribute, value as text)]) of one record; skips back-references to the part."""
    name = type(record).__name__
    record_id = getattr(record, "record", PCB_RECORD_IDS.get(name, "?"))
    attrs = [(k, str(v)) for k, v in vars(record).items()
             if k not in ("Symbol", "Footprint", "rawdata") and not k.startswith("_")]
    return f"{name} ({record_id})", attrs


def render_library(path):
    """Render all parts of one library. Returns (part entries, error text or None)."""
    # mirror the data/ folder structure so equal names in different subfolders don't collide
    rel = path.relative_to(DATA)
    out_dir = RESULTS.joinpath(*map(safe_name, rel.parent.parts), safe_name(path.stem))
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        lib = pyaltiumlib.read(str(path))
    except Exception:
        return [], traceback.format_exc()

    entries = []
    for part in lib.Parts:
        svg_file = out_dir / f"{safe_name(part.Name)}.svg"
        entry = {"name": part.Name, "description": part.Description or "",
                 # an IntLib part comes from an embedded SchLib or PcbLib
                 "source": type(part.LibFile).__name__ if lib.LibType == "Integrated" else "",
                 "records": [record_row(r) for r in part.Records], "svg": None, "layers": [], "parts": [], "error": None}
        try:
            dwg = svgwrite.Drawing(str(svg_file), size=(SIZE, SIZE))
            part.draw_svg(dwg, SIZE, SIZE)
            dwg.save()
            # inlined into the page so layers can be hidden; pattern ids must be unique in one document
            entry["svg"] = dwg.tostring().replace("keepout_pattern", f"keepout_pattern_{id(entry)}")
            # PCB parts draw every layer into its own <g id="...">, schematic symbols every sub-part (Part_A, ...)
            colors = {l.svg_layer: l.color.to_hex() for l in getattr(part.LibFile, "Layers", [])}
            groups = [g["id"] for g in part._graphic_layers.values() if g.elements]
            entry["layers"] = [(g, colors[g]) for g in groups if g in colors]
            parts = [g for g in groups if g.startswith("Part_")]
            entry["parts"] = parts if len(parts) > 1 else []
        except Exception:
            entry["error"] = traceback.format_exc()
        entries.append(entry)
    return entries, None


def build_tree(folder, ids):
    """Sidebar tree of all files under folder; rendered libraries link to their section."""
    items = []
    for p in sorted(folder.iterdir(), key=lambda p: (p.is_file(), p.name.lower())):
        name = html.escape(p.name)
        if p.is_dir():
            items.append(f"<li><details open><summary>{name}</summary>{build_tree(p, ids)}</details></li>")
        elif p in ids:
            items.append(f'<li><a href="#{ids[p]}">{name}</a></li>')
        else:
            items.append(f'<li class="other">{name}</li>')
    return f"<ul>{''.join(items)}</ul>"


def build_section(sec_id, path, entries, error):
    """Records of every part (collapsible), then the part previews."""
    records, cards = [], []
    for n, e in enumerate(entries):
        rows = "".join(
            f"<tr><td>{i}</td><td>{html.escape(kind)}</td><td>"
            + " ".join(f"<span><b>{html.escape(k)}</b>={html.escape(v)}</span>" for k, v in attrs)
            + "</td></tr>"
            for i, (kind, attrs) in enumerate(e["records"]))
        source = f' &middot; {e["source"]}' if e["source"] else ""
        records.append(f'<details{" open" if len(entries) == 1 else ""}><summary>{html.escape(e["name"])}{source} '
                       f'<small>({len(e["records"])} records)</small></summary>'
                       f'<table><tr><th>#</th><th>Type</th><th>Content</th></tr>{rows}</table></details>')
        if e["error"]:
            body = f'<pre class="error">{html.escape(e["error"])}</pre>'
        else:
            body = e["svg"]
            if e["parts"]:
                # sub-part selector: shows one Part_X group of the drawing (value "" = all parts)
                options = [(p, p[5:]) for p in sorted(e["parts"])] + [("", "All")]
                body = ('<div class="parts"><b>Part:</b> ' + "".join(
                    f'<label><input type="radio" name="{sec_id}_{n}" value="{value}"{" checked" if i == 0 else ""}>{label}</label>'
                    for i, (value, label) in enumerate(options)) + "</div>" + body)
        cards.append(f'<figure>{body}<figcaption><b>{html.escape(e["name"])}</b>'
                     f'<br>{html.escape(e["description"])}</figcaption></figure>')
    if error:
        cards.append(f'<pre class="error">{html.escape(error)}</pre>')

    # one checkbox per layer used by any part of this library, in drawing order
    layers = dict(item for e in entries for item in e["layers"])
    layer_filter = "".join(
        f'<label><input type="checkbox" checked data-layer="{html.escape(name)}">'
        f'<i style="background:{color}"></i>{html.escape(name.replace("_", " "))}</label>'
        for name, color in layers.items())
    if layer_filter:
        layer_filter = f'<div class="layers"><b>Layers:</b> {layer_filter}</div>'

    return (f'<section id="{sec_id}"><h2>{html.escape(path.relative_to(DATA).as_posix())} '
            f'<small>({len(entries)} parts)</small></h2>'
            f'<h3>Records</h3><div class="records">{"".join(records) or "<p>No records.</p>"}</div>'
            f'<h3>Preview</h3>{layer_filter}<div class="grid">{"".join(cards)}</div></section>')


def build_page(libraries):
    ids = {path: f"lib{i}" for i, (path, _, _) in enumerate(libraries)}
    sections = "".join(build_section(ids[path], path, entries, error) for path, entries, error in libraries)
    total = sum(len(entries) for _, entries, _ in libraries)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>pyAltiumLib render results</title>
<style>
  body {{ font-family: system-ui, sans-serif; margin: 0; height: 100vh; display: grid;
         grid-template-columns: 300px 1fr; background: #f4f4f4; color: #222; }}
  nav {{ overflow: auto; background: #fff; border-right: 1px solid #ccc; padding: 1rem; font-size: .9rem; }}
  nav h1 {{ font-size: 1.1rem; margin: 0 0 .5rem; }}
  nav ul {{ list-style: none; padding-left: 1rem; margin: .2rem 0; }}
  nav > ul {{ padding-left: 0; }}
  nav li {{ margin: .2rem 0; overflow-wrap: anywhere; }}
  nav summary {{ cursor: pointer; font-weight: 600; }}
  nav .other {{ color: #999; }}
  main {{ overflow: auto; padding: 1rem 2rem; }}
  small {{ color: #666; font-weight: normal; }}
  section {{ display: none; }}
  section:target {{ display: block; }}
  main:has(section:target) .hint {{ display: none; }}
  .records {{ max-height: 45vh; overflow: auto; background: #fff; border: 1px solid #ccc; padding: .5rem; }}
  .records summary {{ cursor: pointer; font-weight: 600; }}
  table {{ border-collapse: collapse; font-size: .8rem; margin: .3rem 0 .8rem; width: 100%; }}
  th, td {{ border-bottom: 1px solid #eee; padding: .2rem .4rem; text-align: left; vertical-align: top; }}
  td:nth-child(2) {{ white-space: nowrap; }}
  td span {{ display: inline-block; margin-right: .8rem; font-family: monospace; overflow-wrap: anywhere; }}
  .grid {{ display: flex; flex-wrap: wrap; gap: 1rem; }}
  figure {{ margin: 0; background: #fff; padding: .5rem; border: 1px solid #ccc; width: {SIZE}px; }}
  figure svg {{ width: {SIZE}px; height: {SIZE}px; display: block; }}
  .layers {{ display: flex; flex-wrap: wrap; gap: .3rem 1rem; margin-bottom: 1rem; font-size: .85rem; }}
  .layers label, .parts label {{ cursor: pointer; white-space: nowrap; }}
  .parts {{ display: flex; gap: .8rem; margin-bottom: .4rem; font-size: .85rem; }}
  .layers i {{ display: inline-block; width: .8em; height: .8em; margin: 0 .3em; border: 1px solid #999; }}
  figcaption {{ margin-top: .5rem; font-size: .9rem; overflow-wrap: anywhere; }}
  .error {{ color: #a00; background: #fee; padding: .5rem; white-space: pre-wrap; font-size: .8rem; }}
</style>
</head>
<body>
<nav>
<h1>pyAltiumLib {html.escape(pyaltiumlib.__version__)}<br>
<small>{len(libraries)} libraries, {total} parts</small></h1>
{build_tree(DATA, ids)}
</nav>
<main>
<p class="hint">{"Select a library in the sidebar." if libraries else f"No libraries found in {html.escape(str(DATA))}."}</p>
{sections}
</main>
<script>
  // part selector: show only the chosen Part_X group of a multi-part symbol (all if value is empty)
  function showPart(radio) {{
    radio.closest("figure").querySelectorAll('svg g[id^="Part_"]')
         .forEach(g => g.style.display = !radio.value || g.id === radio.value ? "" : "none");
  }}
  document.querySelectorAll(".parts input:checked").forEach(showPart);

  // layer filter: show or hide that layer's group in every preview of the same library
  document.addEventListener("change", e => {{
    const radio = e.target.closest(".parts input");
    if (radio) return showPart(radio);
    const box = e.target.closest(".layers input");
    if (!box) return;
    box.closest("section").querySelectorAll(`svg g[id="${{CSS.escape(box.dataset.layer)}}"]`)
       .forEach(g => g.style.display = box.checked ? "" : "none");
  }});
</script>
</body>
</html>
"""


DATA.mkdir(exist_ok=True)
files = sorted(p for p in DATA.rglob("*") if p.is_file() and p.suffix.lower() in (".schlib", ".pcblib", ".intlib"))
if not files:
    print(f"No .SchLib/.PcbLib/.IntLib files in {DATA}")

libraries = []
for path in files:
    entries, error = render_library(path)
    failed = sum(e["error"] is not None for e in entries) + bool(error)
    print(f"{path.relative_to(DATA).as_posix()}: {len(entries)} parts" + (f", {failed} failed" if failed else ""))
    libraries.append((path, entries, error))

index = RESULTS / "index.html"
RESULTS.mkdir(exist_ok=True)
index.write_text(build_page(libraries), encoding="utf-8")
print(f"Overview: {index}")


