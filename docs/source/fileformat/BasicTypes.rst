Data Types
***************

Common Data Types
==================

.. _Block:

Block
-----
A `Block` represents a data structure that contains the length of the block and the data of the block itself. The data can be in different formats, e.g. string or byte or a composite. The first 4 bytes are a little-endian size word: its low 24 bits (:code:`size & 0x00FFFFFF`) hold the length of the block, the high byte is a flag.

.. _ParameterCollection:

Parameter Collection
-----------------------
A `Parameter Collection` represents a :ref:`Block` containing separated parameters as data, each 0x00 terminated. The encoding used is mostly Windows-1252 / ANSI.

Each parameter in the collection is separated using :code:`|`. The key and value of each parameter are separated by an :code:`=` symbol.

**Text encodings:** non-ASCII text is stored a second time in another encoding:

- Schematic records and the schematic :code:`FileHeader` store it as UTF-8 under the same key prefixed by :code:`%UTF8%`, e.g. :code:`CompDescr0=...` and :code:`%UTF8%CompDescr0=...`.
- PCB parameter blocks mark it with :code:`|UNICODE=EXISTS` and store it under :code:`UNICODE__<KEY>=` as comma-separated decimal UTF-16 code units.
- PCB texts store it in the :code:`<footprint>/WideStrings` stream: a parameter block of :code:`ENCODEDTEXT<i>=` values in the same code-unit form. The text's WideStringsIndex points to entry i.

pyAltiumLib currently reads only the Windows-1252 value.


**Example of a Parameter Collection:**

.. code-block:: text
    
    48 00 00 00 7C 46 49 4C 45 4E 41 4D 45 3D 43 3A
    5C 4C 69 62 72 61 72 79 5C 44 65 73 69 67 6E 5C
    52 65 73 69 73 74 6F 72 73 2E 24 24 24 7C 44 41
    54 45 3D 30 39 2E 31 32 2E 32 30 32 34 7C 54 49
    4D 45 3D 31 30 3A 34 34 3A 32 34 00

- **Block Length (4 bytes):** This represents the total block length, which `72` in decimal. 

- **Data (72 bytes):**

.. code-block:: text
    
    |FILENAME=C:\Library\Design\Resistors.$$$|DATE=09.12.2024|TIME=10:44:24

.. _Color:

Color
-------
Color as defined in GDI+ structures.



.. _UInt32:

Unsigned Integer (32-bit)
-------------------------
Represents a 32-bit unsigned integer.

**Schematic Record:** Default value if property is missing seems to be :code:`0`.

.. _Int32:

Signed Integer (32-bit)
-------------------------
Represents a 32-bit signed integer.

**Schematic Record:** Default value if property is missing seems to be :code:`0`.

.. _Int16:

Signed Integer (16-bit)
-------------------------
Represents a 16-bit signed integer.

**Schematic Record:** Default value if property is missing seems to be :code:`0`.

.. _Double:

Double
-------------------------
Represents a 64-bit floating-point number. Typically three decimal places.

**Schematic Record:** property omitted if property is missing.

.. _Boolean:

Boolean
-------------------------
Represents a boolean value (True or False).

**Schematic Record:** Either :code:`T` for true or :code:`F` for false. When false, the property is often omitted, rather than explicitly set to false.

.. _Byte:

Byte
-------------------------
Represents a single byte (8 bits).

.. _String:

String
-------------------------
Represents a ASCII string.

PCB Data Types
==================

.. _PCBPrimitveHeader:

PCB Primitive Header
-----------------------
A fixed primitive header with a size of 13 :ref:`Byte` that contains layer (1 byte size) and additional flags (2 :ref:`Byte` size), followed by 10 :ref:`Byte` of indices.

**Example of a PCB Primitive Header:**

.. code-block:: text

    01 0C 00 FF FF FF FF FF FF FF FF FF FF

- **Layer (1 bytes):** This represents the layer used for this primitive. It can only name Mechanical 1-16; see :ref:`PCBV7LayerId` for Mechanical 17-32.

- **Flag (2 byte):**

    - bit<0>: *Unknown2*
    - bit<1>: *Unknown2*
    - bit<2>: Unlocked
    - bit<3>: *Unknown8*, set on every primitive Altium saves
    - bit<4>: *Unknown16*
    - bit<5>: TentingTop
    - bit<6>: TentingBottom
    - bit<7>: FabricationTop
    - bit<8>: FabricationBottom
    - bit<9>: KeepOut

- **Indices (10 bytes):** :code:`0xFFFF` means "none". In a PcbLib all 10 bytes are :code:`0xFF`; in a PcbDoc they hold real indices.

    - bytes 3-4: net index as 16-bit unsigned integer
    - bytes 5-6: polygon index as 16-bit unsigned integer
    - bytes 7-8: component index as 16-bit unsigned integer
    - bytes 9-12: reserved as :ref:`UInt32`

.. _PCBStringBlock:

PCB String Block
-----------------------
A `String Block` represents a :ref:`Block` containing data structure that contains a length of the block, the length of the string and the string itself in the data. The encoding used is mostly Windows-1252 / ANSI. 

**Example of a String Block:**

.. code-block:: text

    0E 00 00 00 0D 52 45 53 20 30 32 30 31 2F 30 36 30 33

- **Block Length (4 bytes):** This represents the total block length, which `14` in decimal.

- **String Length (1 byte):** This indicates the length of the string, which is `13` in decimal.

- **Data (13 bytes):** This is the actual string data: `"RES 0201/0603"`.

.. _PCBCoordinate:

PCB Coordinate Point
-----------------------
A pair of (x, y)-coordinate using two :ref:`Int32`. The coordinate is stored in fixed decimal units of 1/10,000 mil, e.g. 12345 = 1.2345 mil. A single length (e.g. a width) uses one :ref:`Int32` in the same unit.

**Example of a PCB Coordinate Point:**

.. code-block:: text

    2F 0C FE FF 00 00 00 00

- **X-Coordinate (4 bytes):** -12.7953 mil  

- **Y-Coordinate (4 bytes):** 0.0 mil  

.. _PCBPadShape:

PCB Pad Shape
-----------------------
Defining the shape of the Pad on the PCB using :ref:`Byte`

- `0x01`: Round
- `0x02`: Rectangular
- `0x03`: Octagonal
- `0x09`: Rounded Rectangle

.. _PCBStackMode:

PCB Stack Mode
-----------------------
Defining the stack mode on the PCB using :ref:`Byte`

- `0x01`: Simple
- `0x02`: TopMiddleBottom
- `0x03`: FullStack

.. _PCBHoleShape:

PCB Hole Shape
-----------------------
Defining the hole shape of the Pad on the PCB using :ref:`Byte`

- `0x00`: Round
- `0x01`: Square
- `0x02`: Slot

.. _PCBTextKind:

PCB Text Kind
-----------------------
Defining the kind of the PCB text using :ref:`Byte`. It is stored twice in the text block, at offset 43 and at 160. For barcode texts byte 43 is :code:`0` and byte 160 holds the real kind, so byte 160 is authoritative when the block has it.

- `0x00`: Stroke
- `0x01`: TrueType
- `0x02`: BarCode

.. _PCBFontId:

.. _PCBTextStrokeFont:

PCB Font ID
-----------------------
Index into the font table as :ref:`Int16` (formerly documented as "PCB Text Stroke Font", a 0/1/2 enum). Altium-saved test texts store 0-7 here, matching Altium's :code:`fontID`.

*Unverified (AltiumSharp only):* the built-in stroke fonts are 1 = Default, 2 = Sans Serif, 3 = Serif. Open point.

.. _PCBTextJustification:

PCB Text Justification
-----------------------
Defining the justification of the PCB text using :ref:`Byte`

- `0x00`: Manual
- `0x01`: BottomRight
- `0x02`: MiddleRight
- `0x03`: TopRight
- `0x04`: BottomCenter
- `0x05`: MiddleCenter
- `0x06`: TopCenter
- `0x07`: BottomLeft
- `0x08`: MiddleLeft
- `0x09`: TopLeft

*Open point:* AltiumSharp uses a different order: 1 LeftTop, 2 LeftCenter, 3 LeftBottom, 4 CenterTop, 5 CenterCenter, 6 CenterBottom, 7 RightTop, 8 RightCenter, 9 RightBottom. That is the table above rotated by 180°, and it matches the column-by-column order of Altium's UI documentation. The test files only contain value 3, so neither order is verified.

.. _PCBV7LayerId:

PCB V7 Layer ID
-----------------------
Layer of a primitive as :ref:`UInt32`, stored in addition to the 1-byte layer of the :ref:`PCBPrimitveHeader`.

- :code:`0x01000001`: Top
- :code:`0x0100FFFF`: Bottom
- :code:`0x0103000D`: Keep-Out
- :code:`0x01020000 + N`: Mechanical N

Top, Bottom, Keep-Out and Mechanical 13/15 are verified against Altium files. For Mechanical 17-32 the 1-byte layer falls back to Mechanical 16 (ID 72), and only this field names the real layer (*unverified:* no such primitives in the test data; Altium's own backward-compatibility message in :code:`FileVersionInfo` describes this fallback).

Offsets in the main block: arc 52, track 41, fill 42, text 226, pad (first information block) 114.

.. _PCBPlaneConnectStyle:

PCB Plane Connect Style
-----------------------
Connection of a pad or via to a power plane, using :ref:`Byte`

- `0x00`: Relief
- `0x01`: Direct
- `0x02`: No Connect

*Unverified:* all test files store :code:`0`, while Altium's export of the same pads and vias reports :code:`2`.

.. _PCBMaskExpansionMode:

PCB Mask Expansion Mode
-----------------------
Source of a paste or solder mask expansion, using :ref:`Byte`

- `0x00`: None
- `0x01`: From Rule
- `0x02`: Manual

.. _PCBBarcodeKind:

PCB Barcode Kind
-----------------------
Kind of a barcode text, using :ref:`Byte`

- `0x00`: Code39
- `0x01`: Code128
- `0x02`: QR
- `0x03`: DataMatrix

*Uncertain (AltiumSharp only):* one Altium test file stores :code:`4` for a square 2-D code, which this table does not cover. Open point.

.. _PCBLayerKind:

PCB Layer Kind
-----------------------
Defines the functional purpose of a mechanical layer, as stored in ``Library/LayerKindMapping/Data``, using :ref:`UInt32`

- `0x00`: Unspecified
- `0x01`: TopAssembly
- `0x02`: BottomAssembly
- `0x03`: AssemblyNotes
- `0x04`: BoardOutline
- `0x05`: TopConformalCoating
- `0x06`: BottomConformalCoating
- `0x07`: TopComponentCenter
- `0x08`: BottomComponentCenter
- `0x09`: TopComponentOutline
- `0x0A`: BottomComponentOutline
- `0x0B`: TopCourtyard
- `0x0C`: BottomCourtyard
- `0x0D`: TopDesignator
- `0x0E`: BottomDesignator
- `0x0F`: Dimensions
- `0x10`: DimensionsTop
- `0x11`: DimensionsBottom
- `0x12`: FabNotes
- `0x13`: TopGlue
- `0x14`: BottomGlue
- `0x15`: GoldPlatingTop
- `0x16`: GoldPlatingBottom
- `0x17`: TopComponentValue
- `0x18`: BottomComponentValue
- `0x19`: VCutScoring
- `0x1A`: Top3DBody
- `0x1B`: Bottom3DBody
- `0x1C`: RoutingToolPaths
- `0x1D`: Sheet
- `0x1E`: BoardShape
- `0x2D`: DiePadsTop
- `0x2E`: DiePadsBottom
- `0x2F`: WirebondingTop
- `0x30`: WirebondingBottom

Values 0x10, 0x11, 0x15, 0x16 and 0x2D-0x30 occur in Altium-saved test files; 0x0F, 0x12, 0x1D and 0x1E come from AltiumSharp only.

:topic: Data types Schematic

Schematic Data Types
=====================

.. _SchRecord:

Schematic Record
-----------------------

A `Schematic Record` represents a structure similar to :ref:`Block`. The header is one little-endian :ref:`UInt32`: its low 24 bits hold the length of the data, its high byte holds the record type. There are two different record types identified:

- :code:`0x00` as ASCII type, which can be read using :ref:`ParameterCollection`
- :code:`0x01` as binary type

The binary type is so far only used for schematic pins and is described in :ref:`SchBinaryPin`.

**Example of record headers:**

.. code-block:: text

    81 01 00 00    ASCII record with 0x0181 = 385 bytes of data
    24 00 00 01    binary record (pin) with 0x24 = 36 bytes of data

.. _SchCommonParameter:

Schematic Common Parameter
---------------------------

 Each record has the following set as default parameters in the :ref:`ParameterCollection`:

.. list-table::
   :header-rows: 1

   * - **Parameter**
     - **Datatype**
     - **Description**
   * - Record
     - :ref:`Int32`
     - 
   * - IsNotAccesible
     - :ref:`Boolean`
     - Spelled :code:`ISNOTACCESIBLE` (one S) in the files
   * - IndexInSheet
     - :ref:`Int32`
     -
   * - OwnerIndex
     - :ref:`Int32`
     -
   * - OwnerPartId
     - :ref:`Int32`
     - Part of a multi-part symbol the object belongs to
   * - Disabled
     - :ref:`Boolean`
     -
   * - Dimmed
     - :ref:`Boolean`
     -
   * - OwnerPartDisplayMode
     - :ref:`Int32`
     - Graphical representation of schematic components
   * - GraphicallyLocked
     - :ref:`Boolean`
     - 
   * - UniqueID
     - :ref:`Int32`
     - 

For graphical records, there are additional parameters:

.. list-table::
   :header-rows: 1

   * - **Parameter**
     - **Datatype**
     - **Description**
   * - Location
     - :ref:`SchCoordinate`
     - X/Y Coordinate
   * - Color
     - :ref:`Color`
     - Edge Color
   * - AreaColor
     - :ref:`Color`
     - Fill Color


.. _SchBinaryPin:

Schematic Binary Pin
-----------------------
Schematic binary pin record (record type :code:`0x01`). A Pascal string is one :ref:`Byte` length followed by that many bytes of text. All 1242 pins in the Altium-saved test libraries consume exactly their record length with this layout:

.. list-table::
   :header-rows: 1

   * - Parameter
     - Size (Bytes)
     - Datatype
     - Description
   * - Record
     - 4
     - :ref:`UInt32`
     - Record ID (= 2)
   * - *unknown*
     - 1
     - :ref:`Byte`
     - Always 0
   * - OwnerPartId
     - 2
     - :ref:`Int16`
     -
   * - OwnerPartDisplayMode
     - 1
     - :ref:`Byte`
     - 
   * - Symbol_InnerEdge
     - 1
     - :ref:`Byte`
     - 
   * - Symbol_OuterEdge
     - 1
     - :ref:`Byte`
     - 
   * - Symbol_Inside
     - 1
     - :ref:`Byte`
     - 
   * - Symbol_Outside
     - 1
     - :ref:`Byte`
     - 
   * - Description
     - Variable
     - Pascal string
     -
   * - FormalType
     - 1
     - :ref:`Byte`
     -
   * - Electrical_Type
     - 1
     - :ref:`Byte`
     - 
   * - Rotated
     - 1 (Bit 0)
     - :ref:`Boolean`
     - 
   * - Flipped
     - 1 (Bit 1)
     - :ref:`Boolean`
     - 
   * - Hide
     - 1 (Bit 2)
     - :ref:`Boolean`
     - 
   * - Show_Name
     - 1 (Bit 3)
     - :ref:`Boolean`
     - 
   * - Show_Designator
     - 1 (Bit 4)
     - :ref:`Boolean`
     - 
   * - Graphically_Locked
     - 1 (Bit 6)
     - :ref:`Boolean`
     - 
   * - Length
     - 2
     - :ref:`Int16`
     - 
   * - Location
     - 4
     - 2 × :ref:`Int16`
     - X, Y
   * - Color
     - 4
     - :ref:`Color`
     -
   * - Name
     - Variable
     - Pascal string
     -
   * - Designator
     - Variable
     - Pascal string
     -
   * - SwapIdPin
     - Variable
     - Pascal string
     -
   * - SwapIdPart
     - Variable
     - Pascal string
     - :code:`"part|&|partpin"`, usually :code:`"|&|"`
   * - DefaultValue
     - Variable
     - Pascal string
     -

Text fields hold at most 254 characters. Longer or non-ASCII text overflows into the pin side streams (see :ref:`SchPinSideStreams`). The symbol line width is stored in the :code:`PinSymbolLineWidth` side stream.


.. _SchCoordinate:

Schematic Coordinate
---------------------------
A singular coordinate based on two parameter for each tuple from a :ref:`ParameterCollection`. The parameters from this tuple are :code:`num`, which represents the number, and :code:`frac` represents the fraction. If one of the tuples is not given, the value is zero. Each tuple is calculated to a value in mil using :code:`10 * num + frac / 10000`; equivalently, raw = :code:`num * 100000 + frac` with 10,000 raw per mil

**Example of a Schematic Coordinate:**

.. code-block:: text

    Radius=10|Radius_FRAC=500

- **Coordinate:** 100.05 mil  

.. _SchCoordinatePoint:

Schematic Coordinate Point
---------------------------
A pair of (x, y)-coordinate :ref:`SchCoordinate` based on two parameter for each tuple from a :ref:`ParameterCollection`. The parameters from this tuple are :code:`num`, which represents the number, and :code:`frac` represents the fraction. If one of the tuples is not given, the value is zero. Each tuple is calculated to a value in mil using :code:`10 * num + frac / 10000`; equivalently, raw = :code:`num * 100000 + frac` with 10,000 raw per mil

**Example of a Schematic Coordinate Point:**

.. code-block:: text

    LOCATION.X=10|LOCATION.X_FRAC=500|LOCATION.Y=200

- **X-Coordinate:** 100.05 mil  

- **Y-Coordinate:** 2000.0 mil  

.. _SchLineWidth:

Schematic Line Width
---------------------------
 Defining the line width of schematic elements.

- 0: Smallest
- 1: Small
- 2: Medium
- 3: Large

.. _SchLineStyle:

Schematic Line Style
---------------------------
 Defining the line style of schematic elements. This parameter is given by a :ref:`ParameterCollection` using the key :code:`linestyle` or :code:`linestyleext`.

- 0: Solid (default)
- 1: Dashed
- 2: Dotted
- 3: Dash Dotted

.. _SchLineShape:

Schematic Line Shape
---------------------------
 Defining the line shape of schematic elements. This parameter is given by a :ref:`ParameterCollection` using the key :code:`endlineshape` or :code:`startlineshape`.

- 0: None (default)
- 1: Arrow
- 2: Solid Arrow
- 3: Tail
- 4: Solid Tail
- 5: Circle
- 6: Square

.. _SchPinFlags:

Schematic Pin Flags
---------------------------
 Flags defining some properties of the schematic pin using :ref:`Byte`

- bit<0>: Rotated
- bit<1>: Flipped
- bit<2>: Hide
- bit<3>: Display Name Visible
- bit<4>: Designator Visible
- bit<5>: *unknown*
- bit<6>: Graphically Locked

.. _SchPinElectricalType:

Schematic Pin Electrical Type
------------------------------
 Defining the electrical type of the schematic pin

- 0: Input
- 1: Input/Output
- 2: Output
- 3: Open Collector
- 4: Passive
- 5: High Impedanz (HiZ)
- 6: Open Emitter
- 7: Power

.. _SchPinSymbol:

Schematic Pin Symbol
---------------------------
 Defining the symbol of the schematic pin

- 0: None
- 1: Dot
- 2: Right Left Signal Flow
- 3: Clock
- 4: Active Low Input
- 5: Analog Signal Input
- 6: Not Logic Connection
- 8: Postponed Output
- 9: Open Collector
- 10: High Impedance (HiZ)
- 11: High Current
- 12: Pulse
- 13: Schmitt
- 17: Active Low Output
- 22: Open Collector Pull up
- 23: Open Emitter
- 24: Open Emitter Pull up
- 25: Digital Signal Input
- 30: Shift Left
- 32: Open Output
- 33: Left Right Signal Flow
- 34: Bidirectional Signal Flow

.. _SchTextOrientation:

Schematic Text Orientation
---------------------------
 Defining the orientation of a schematic text. This parameter is given by a :ref:`ParameterCollection` using the key :code:`Orientation`.

- 0: None
- 1: Rotated 90 degrees
- 2: Rotated 180 degrees (Flipped)
- 3: Rotated 270 degrees (Flipped)

.. _SchTextJustification:

Schematic Text Justification
-----------------------------
 Defining the orientation of a schematic text

- 0: BottomLeft
- 1: BottomCenter
- 2: BottomRight
- 3: MiddleLeft
- 4: MiddleCenter
- 5: MiddleRight
- 6: TopLeft
- 7: TopCenter
- 8: TopRight