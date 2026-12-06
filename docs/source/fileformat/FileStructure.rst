File Structure
***************

This documentation provides an overview of the structure, data organization and components of the Altium file formats `.pcblib` (PCB library), `.schlib` (schematic library) and `.intlib` (integrated library). This guide combines information from several open-source repositories:

- `Altium-Schematic-Parser <https://github.com/a3ng7n/Altium-Schematic-Parser>`_
- `Altium Library Parsing <https://github.com/fierst/AltiumLibParser>`_
- `Altium schematic file format <https://github.com/vadmium/python-altium/blob/master/format.md>`_
- `AltiumParser <https://github.com/bugadani/AltiumParser>`_
- `python-altium <https://github.com/matthiasbock/python-altium>`_
- `AltiumSharp <https://github.com/issus/AltiumSharp>`_


These resources provide insights into the format used, which is essential for developing tools. The file formats are based on the Microsoft OLE (Object Linking and Embedding) standard, which organizes data (streams) into hierarchical containers. Not all containers or records are known yet, so this list and the associated documentation may be incomplete.

**File Structure**

.. raw:: html
    :file: ./LibraryFile_Container.drawio.html

The basic structure is organized in containers. Each library file contains several subcontainers with the component as a footprint or symbol. Each component is composed of so-called records. These records contain the visible structures such as rectangles, polygons and lines. The records for footprints are binary data. Schematic records are mostly parameter collections.

Schematic Library (.schlib)
===============================

The `.schlib` file format stores schematic symbols. It is based on OLE (Object Linking and Embedding) format, a compound document standard from Microsoft. 

::

   <file.schlib>/
   ├── FileHeader
   ├── Storage
   ├── <symbol>/
   │   ├── PinFrac
   │   ├── PinSymbolLineWidth
   │   ├── PinWideText
   │   ├── PinTextData
   │   ├── PinFunctionData
   │   └── Data
   └── ...

Streams
-----------------------

- Structure of :code:`FileHeader`:
   #. Library header as :ref:`ParameterCollection` with the following parameters:

.. list-table::
   :header-rows: 1

   * - **Parameter**
     - **Datatype**
     - **Comment**
   * - HEADER
     - :ref:`String`
     - File type, e.g. :code:`Protel for Windows - Schematic Library Editor Binary File Version 5.0`
   * - CompCount
     - :ref:`Int32`
     - Number of symbols
   * - LibRef<n>
     - :ref:`String`
     - Name of symbol n (n = 0 ... CompCount-1), equals the name of its container
   * - CompDescr<n>
     - :ref:`String`
     - *optional* Description of symbol n
   * - PartCount<n>
     - :ref:`Int32`
     - Number of parts of symbol n + 1
   * - FontIdCount
     - :ref:`Int32`
     - Number of fonts
   * - FontName<n>
     - :ref:`String`
     - Name of font n (n = 1 ... FontIdCount); records refer to it by :code:`FontId`
   * - Size<n>
     - :ref:`Int32`
     - Size of font n
   * - Bold<n>, Italic<n>, Underline<n>, Strikeout<n>
     - :ref:`Boolean`
     - *optional* Style of font n
   * - AreaColor
     - :ref:`Color`
     - Background color

Further parameters describe the sheet and grid of the library editor (e.g. :code:`SheetStyle`, :code:`SnapGridSize`, :code:`VisibleGridSize`) and are not needed to read the symbols.

- Structure of :code:`Storage`:
   #. Header as :ref:`ParameterCollection` with :code:`HEADER=Icon storage`
   #. Embedded images used by image records, if any. *Not documented yet*: the sample files contain no images.

Container <symbol>
-----------------------

A container for each individual symbol. The naming of this container has some limitations due to the compound document standard. The maximum text length is 31, container names longer than 31 will be truncated. Also, if a :code:`/` is used in the name, it will be replaced by a :code:`_`.

- Structure of :code:`<symbol>/Data`:
   #. List of Records/Primitives until the end of the stream (no end marker)

      #. Records/Primitive as :ref:`SchRecord`, see :ref:`SchPrimitives`


*Work in Progess*:

Optional structures: only available if symbol has specific element of structure.

- Structure of :code:`<symbol>/PinFrac`:

- Structure of :code:`<symbol>/PinSymbolLineWidth`:

- Structure of :code:`<symbol>/PinWideText`:

- Structure of :code:`<symbol>/PinTextData`:

- Structure of :code:`<symbol>/PinFunctionData`:

PCB Library (.pcblib)
=====================

The `.pcblib` file format stores PCB footprints. It is based on OLE (Object Linking and Embedding) format, a compound document standard from Microsoft. 

The format follows a structured hierarchy, with several storage containers and data blocks. Below is an overview of the typical structure:

::

   <file.pcblib>/
   ├── FileHeader
   ├── FileVersionInfo/
   │   ├── Header
   │   └── Data
   ├── Library/
   │   ├── ComponentParamsTOC/
   │   │   ├── Header
   │   │   └── Data
   │   ├── LayerKindMapping/
   │   │   ├── Header
   │   │   └── Data
   │   ├── Models/
   │   │   ├── Header
   │   │   ├── Data
   │   │   ├── <Embedded 3D Model>
   │   │   └── ...
   │   ├── ModelsNoEmbed/
   │   │   ├── Header
   │   │   └── Data
   │   ├── PadViaLibrary/
   │   │   ├── Header
   │   │   └── Data
   │   ├── Textures/
   │   │   ├── Header
   │   │   └── Data
   │   ├── Header
   │   ├── Data
   │   └── EmbeddedFonts
   ├── <footprint>/
   │   ├── PrimitiveGuids/
   │   │   ├── Header
   │   │   └── Data
   │   ├── UniqueIDPrimitiveInformation/
   │   │   ├── Header
   │   │   └── Data
   │   ├── Header
   │   ├── Data
   │   ├── Parameters
   │   └── WideStrings
   └── ...

This list is incomplete and is limited to the essentials for reading and displaying footprints.

Container Library
-----------------------

Contains common elements used in the library as well as a table of contents (TOC)

- Structure of :code:`Library/Header`:
   #. Number of datasets as :ref:`UInt32`

- Structure of :code:`Library/Data`:
   #. Library header as :ref:`ParameterCollection`
   #. Number of footprints as :ref:`UInt32`
   #. Each footprint name as :ref:`PCBStringBlock`

Container Library/ComponentParamsTOC
--------------------------------------

Contains name, description, height and pad count of each footprint.

- Structure of :code:`Library/ComponentParamsTOC/Header`:
   #. Number of datasets as :ref:`UInt32`

- Structure of :code:`Library/ComponentParamsTOC/Data`:
   #. Parameter of each component as :ref:`ParameterCollection`

Container Library/LayerKindMapping
------------------------------------

Maps each mechanical layer to a functional type (Assembly, Courtyard, etc.). This stream uses a
custom binary format.

- Structure of :code:`Library/LayerKindMapping/Data`:
   #. Byte count of the version text as :ref:`UInt32` (value = 8)
   #. Version text as UTF-16LE (``"1.0\0"``)
   #. Signature as :ref:`UInt32`
   #. Entry count as :ref:`UInt32`
   #. For each entry:

      #. Layer ID as :ref:`UInt32` — plain values 57-72 for Mechanical 1-16; ``0x04000000 + N`` for Mechanical N where N = 17-32. This is a different scheme than the :ref:`PCBV7LayerId`.
      #. Kind as :ref:`UInt32` — see :ref:`PCBLayerKind`

Container Library/Models
-------------------------

Contains embedded 3D models, if used in the footprint.

- Structure of :code:`Library/Models/Header`:
   #. Number of embedded models as :ref:`UInt32`

- Structure of :code:`Library/Models/Data`:
   #. Parameter of each embedded model as :ref:`ParameterCollection`

- Structure of :code:`Library/Models/<Embedded 3D Model>`:
   #. Embedded Models are stored as ASCII STEP files but using zlib compression

Container <footprint>
-----------------------

A container for each individual footprint. Each footprint consists of multiple primitives. A primitive is a single drawing element, such as a line, arc, rectangle, or pad. The naming of this container has some limitations due to the compound document standard. The maximum text length is 31, container names longer than 31 will be truncated. Also, if a :code:`/` is used in the name, it will be replaced by a :code:`_`.

- Structure of :code:`<footprint>/Header`:
   #. Number of primitives used in the footprint as :ref:`UInt32`

- Structure of :code:`<footprint>/Data`:
   #. Footprint name as :ref:`PCBStringBlock`
   #. List of Primitives

      #. PrimitiveID as :ref:`Byte`. :code:`0` or the end of the stream ends the list.
      #. Primitive as :ref:`PCBPrimitives`

      The primitives have no common length field. After an unknown PrimitiveID the length of the primitive is unknown, so the rest of the list can not be read.

- Structure of :code:`<footprint>/WideStrings`:
   #. List of encoded text as :ref:`ParameterCollection` with keys :code:`ENCODEDTEXT<i>`

       - Each value is a comma-separated list of decimal integers.
       - Those values are interpreted as UTF-16 code units.
       - The WideStringsIndex of a text (see :ref:`PCBPrimitive05`) points to entry i.

- Structure of :code:`<footprint>/Parameters`:
   #. List of parameters as :ref:`ParameterCollection`
   #. Default parameters:

       - PATTERN
       - HEIGHT
       - DESCRIPTION
       - ITEMGUID
       - REVISIONGUID

Integrated Library (.intlib)
============================

The `.intlib` file format bundles compiled schematic and PCB libraries into one file. It is an OLE container as well, but its streams do not hold records directly: each stream holds one byte :code:`0x02` followed by zlib-compressed data. After decompression, the :code:`.schlib` and :code:`.pcblib` streams are complete `.schlib` and `.pcblib` files as described above.

::

   <file.intlib>/
   ├── SchLib/
   │   ├── 0.schlib
   │   └── ...
   ├── PCBLib/
   │   ├── 0.pcblib
   │   └── ...
   ├── CKT/
   │   ├── 0.ckt
   │   └── ...
   ├── Parameters   .bin
   ├── LibCrossRef.Txt
   └── Version.Txt

Streams
-----------------------

Every stream: one byte :code:`0x02`, then zlib-compressed data. The content after decompression:

- :code:`SchLib/<n>.schlib`: a complete schematic library, see `Schematic Library (.schlib)`_
- :code:`PCBLib/<n>.pcblib`: a complete PCB library, see `PCB Library (.pcblib)`_
- :code:`CKT/<n>.ckt`: simulation (SPICE) models
- :code:`Parameters   .bin`: component parameters (e.g. :code:`Footprint`, :code:`Manufacturer`) as pipe-separated text
- :code:`LibCrossRef.Txt`: cross-references between the components and their source libraries
- :code:`Version.Txt`: version information

pyAltiumLib reads only the :code:`.schlib` and :code:`.pcblib` streams. A symbol is linked to its footprint and simulation model by the records :ref:`SchPrimitive44` to :ref:`SchPrimitive48`.
