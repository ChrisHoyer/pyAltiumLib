Installation & Usage Guide
**************************

Installation
============

To install `pyaltiumlib`, use the following command:

.. code-block:: bash

    pip install pyaltiumlib

Requirements
--------------

`pyaltiumlib` requires **Python 3.10 or newer**.

Dependencies
--------------

**External libraries** are installed automatically by :code:`pip install pyaltiumlib`:

- `olefile` (>= 0.47) - for reading OLE files (the container format of Altium library files)
- `svgwrite` (>= 1.4.3) - for rendering schematic and PCB drawings; you create the :code:`svgwrite.Drawing` that is passed to :code:`draw_svg`

**Python standard library** modules come with Python and need no installation:
`os`, `io`, `math`, `struct`, `zlib`, `typing`, `logging`

**Optional, for development only:**

- Building the documentation: Sphinx and the Read the Docs theme, see :code:`docs/requirements.txt`


Usage
======

Reading an Altium Library File  
---------------------------------

Load a `.schlib`, `.pcblib` or `.intlib` file and retrieve the list of components.

.. code-block:: python

    import pyaltiumlib

    # Define the file path to the library
    filepath = "Libfile.schlib"

    # Load the library file
    LibFile = pyaltiumlib.read(filepath)

    # Retrieve metadata
    metadata = LibFile.read_meta()

    # Get a list of all components
    all_parts = LibFile.list_parts()

Or reading directly the binary io stream

.. code-block:: python

    import pyaltiumlib
    import io

    # Fetch the binary stream of the file
    libfile_bytes = ....
    libfile_obj = io.BytesIO(libfile_bytes)

    # Load the library file
    # filepath is still required to identify and identicate the correct file
	# its enough the set filepath to the filename e.g. "SchematicLib.schlib"
    LibFile = pyaltiumlib.read(filepath, libfile_obj)

    # Retrieve metadata
    metadata = LibFile.read_meta()

    # Get a list of all components
    all_parts = LibFile.list_parts()

Example using the Würth WPME CDIP (Capacitive Digital Isolator Powered) library.

.. code-block:: python

    import pyaltiumlib

    # A .IntLib can be read directly as well; it then holds symbols and footprints
    filepath = "WPME-CDIP.schlib"

    # Load the library file
    LibFile = pyaltiumlib.read(filepath)

    # Retrieve metadata
    metadata_lib = LibFile.read_meta()

The variable 'metadata_lib' contains the following:

.. code-block:: bash

    {'LibType': 'Schematic',
    'LibHeader': 'Protel for Windows - Schematic Library Editor Binary File Version 5.0',
    'FilePath': 'C:\\ .... \WPME-CDIP.SchLib',
    'FileName': 'WPME-CDIP.SchLib',
    'ComponentCount': '6',
    'Parts': '[ ..... ]'
    }


.. code-block:: python

    # Get a list of all components
    all_parts = LibFile.list_parts()

    # Fetch a the component 18024015401L
    Component = LibFile.get_part( '18024015401L' )

    metadata_comp = Component.read_meta()
    if "Description" in metadata_comp: print(f"Description: {metadata_comp['Description']}" )
    if "Designator" in metadata_comp: print(f"Designator: {metadata_comp['Designator']}" )
    if "Parameter" in metadata_comp: print(f"Parameter: {metadata_comp['Parameter']}" )

The some printed meta data output of the component '18024015401L' looks like this

.. code-block:: bash

    Description: WPME-CDIP Capacitive Digital Isolator Powered, SOIC-16WB, 4/0 Channel, 5000V, Output Low
    Designator: U?
    Parameter: {
        'Manufacturer Part Number': '18024015401L',
        'Category': 'Digital Isolator',
        'Match Code': 'WPME-CDIP',
        'ComponentLink1Description': 'Website Link',
        'ComponentLink1URL': 'https://www.we-online.com/redexpert/article/18024015401L?ad',
        'ComponentLink2Description': 'Datasheet Link',
        'ComponentLink2URL': 'https://www.we-online.com/redexpert/spec/18024015401L?ad',
        'Manufacturer': 'Wurth Elektronik',
        'Mount': 'Surface Mount',
        'Operating Temperature Max': '125°C',
        'Operating Temperature Min': '-40°C',
        'Packaging': 'Tape and Reel',
        'Case/Size Code': 'SOIC-16WB',
        'Length': '10.3mm',
        'Width': '7.5mm',
        'Height': '2.5mm',
        'Channel Configuration': '4/0',
        'Common Mode Transient Immunity': '150kV/us',
        'Data Rate': '100Mbps',
        'Default Output': 'Low',
        'Isolation Voltage': '5000V (RMS)',
        'Operating Supply Voltage Min': '3.15V',
        'Operating Supply Voltage Max': '5.5V',
        'Propagation Delay': '10ns',
        'Comment': '4/0 Channel, 5000V, Output Low'
    }

Rendering Components as SVG  
---------------------------------

Render each component as an SVG and save them in the `img_sch` directory.

.. code-block:: python

    import svgwrite

    # Iterate over all components and generate SVG images
    for partname in all_parts:

        # Retrieve the component
        Component = LibFile.get_part(partname)

        # Create an SVG drawing
        dwg = svgwrite.Drawing(f"img_sch/{partname}.svg", size=(400, 400))

        # Draw the component within a 400x400 px canvas
        Component.draw_svg(dwg, 400, 400)

        # Save the generated SVG file
        dwg.save()

Layers of PCB components
^^^^^^^^^^^^^^^^^^^^^^^^^

A footprint is drawn layer by layer, like in Altium Designer. Each PCB layer becomes its own SVG group,
named after the layer with spaces replaced by underscores, e.g. :code:`<g id="Top_Layer">`,
:code:`<g id="Top_Solder">` or :code:`<g id="Mechanical_13">`. The groups are stacked in a fixed drawing
order and use Altium's default layer colors.

A single record can draw onto several layers:

- **Pads** draw their copper, their solder mask opening (unless tented) and, for SMD pads, their solder paste.
  Through-hole pads add the hole on :code:`Pad_Holes`.
- **Vias** draw copper and solder mask on the top and bottom side, and their hole.
- **Tracks, arcs, fills, texts and regions** draw only on their own layer.

The mask and paste openings use the expansion stored in the pad or via when it is set manually. Otherwise
pyAltiumLib assumes 4 mil per side for the solder mask and no expansion for the paste, because the design rule
values are not stored in the library.

Since each layer is its own group, single layers can be hidden with a stylesheet before saving:

.. code-block:: python

    Component.draw_svg(dwg, 400, 400)

    # hide paste and solder mask of the top side
    dwg.embed_stylesheet("#Top_Paste, #Top_Solder { display: none; }")
    dwg.save()

The argument :code:`layer_kinds` of :code:`draw_svg` limits which mechanical layers are drawn, by their kind
(e.g. :code:`layer_kinds=["TopCourtyard", "TopAssembly"]`, see :ref:`PCBLayerKind`). Layers without an
assigned kind, such as copper, mask and overlay, are always drawn.

Sub-parts of schematic symbols
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Schematic symbols are grouped the same way, by sub-part: :code:`<g id="Part_A">`, :code:`<g id="Part_B">`, ...
and :code:`<g id="Common">` for records shared by every part, such as the designator. Without
:code:`part_id` all sub-parts are drawn on top of each other, each in its own group, so single parts can be
hidden with a stylesheet as above. With :code:`part_id` only that sub-part (1 = A, 2 = B, ...) and the common
records are drawn, and the drawing is scaled to fit that part:

.. code-block:: python

    # Show all parts on top of each other but in separate groups
    Component.draw_svg(dwg, 400, 400)

    # Show only part B
    Component.draw_svg(dwg, 400, 400, part_id=2)

Example
-------

Example using the Würth WPME CDIP (Capacitive Digital Isolator Powered) library. 
The rendered footprint and schematic symbol look like this:

+--------------------------------------------+---------------------------------------------+
| .. image:: example/18024015401L.svg        | .. image:: example/WPME-CDIP_SOIC-16WB.svg  |
|    :width: 400                             |    :width: 400                              |
+--------------------------------------------+---------------------------------------------+

The symbol of the LM358 dual operational amplifier is split into two sub-parts: part A is the first
amplifier with the supply pins, part B the second amplifier. Drawn without :code:`part_id`, every sub-part lands in its own group, so the parts can be
switched by showing or hiding the groups:

.. code-block:: python

    Component = LibFile.get_part("LM358")

    dwg = svgwrite.Drawing("LM358.svg", size=(400, 400))
    Component.draw_svg(dwg, 400, 400)

    # show only part A
    dwg.embed_stylesheet("#Part_B { display: none; }")
    dwg.save()

Select a sub-part:

.. raw:: html

   <p class="part-select" style="display: flex; gap: 1.2em; align-items: center;"><b>Part:</b>
     <label style="margin: 0;"><input type="radio" name="lm358-part" value="Part_A" checked> A</label>
     <label style="margin: 0;"><input type="radio" name="lm358-part" value="Part_B"> B</label>
     <label style="margin: 0;"><input type="radio" name="lm358-part" value=""> All</label>
   </p>

.. raw:: html
   :file: example/LM358.svg

.. raw:: html

   <script>
     // show only the selected Part_X group of the symbol above (all if the value is empty)
     (function () {
       const svg = document.getElementById("Part_A").ownerSVGElement;
       function show(value) {
         svg.querySelectorAll('g[id^="Part_"]')
            .forEach(g => g.style.display = !value || g.id === value ? "" : "none");
       }
       document.querySelectorAll('input[name="lm358-part"]')
               .forEach(r => r.addEventListener("change", () => show(r.value)));
       show("Part_A");
     })();
   </script>

