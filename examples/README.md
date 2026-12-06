# Examples

## render_all.py

Reads every Altium library in a folder, draws every part as SVG and builds one HTML page to browse the
results. It is useful to check what pyAltiumLib reads from your own libraries and how it draws them.

### Data

Put your libraries into `examples/data` (create the folder), or pass another folder as argument.
Subfolders are searched as well.

- Read: `.SchLib`, `.PcbLib` and `.IntLib` files
- Listed in the sidebar but not read: all other files

`examples/data` is ignored by git, so your libraries are not committed by accident.

### Run

From the repository root:

```
python examples/render_all.py                      # reads examples/data
python examples/render_all.py path/to/libraries    # reads another folder
```

The script uses pyAltiumLib from `src/` of this repository, so changes in the source are visible right away.
It needs `olefile` and `svgwrite` (`pip install olefile svgwrite`).

The console prints one line per library:

```
FTDI SSOP-16.PcbLib: 1 parts
WE-HCF (rev26a)/WE-HCF.SchLib: 54 parts
WE-HCF (rev26a).IntLib: 59 parts
Overview: D:\...\examples\results\index.html
```

A library with problems adds `, 2 failed` to its line.

### Results

Everything is written to `examples/results` (also ignored by git):

```
examples/results/
├── index.html                          overview page, open it in a browser
└── <subfolders>/<library name>/        same folder tree as the data folder
    └── <part name>.svg                 one drawing per part, 400 x 400 px
```

`index.html` has two areas:

- **Sidebar (left):** the tree of the data folder. Libraries that could be read are links; other files are grey.
- **Library view (right)**, after clicking a library:
  - **Records:** one collapsible table per part. Each row is one record with its type and record ID,
    for example `SchPin (2)` or `PcbPad (2)`, and all parsed attributes. Parts from an IntLib also show
    whether they come from the embedded SchLib or PcbLib.
  - **Preview:** the drawing of every part with its name and description.
    - PCB footprints: a row of checkboxes, one per used layer (Top Layer, Top Solder, Top Paste,
      Mechanical 13, ...), to show or hide that layer in all footprints of the library.
    - Multi-part schematic symbols: radio buttons `A`, `B`, ... and `All` above the drawing to show a
      single sub-part.
    - If a part cannot be read or drawn, the error is shown in red in place of the drawing.
