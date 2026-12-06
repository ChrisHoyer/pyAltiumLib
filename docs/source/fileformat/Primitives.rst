Primitives and Records
***********************

.. _PCBPrimitives:

PCB Primitives
=====================

.. _PCBPrimitive01:

ID 1 - Arc
-------------------

Represents a footprint arc primitive. Contains only one :ref:`Block` with the following data:

.. list-table:: 
   :header-rows: 1
   :widths: auto

   * - **Name**
     - **Size (Bytes)**
     - **Datatype**
     - **Comment**
   * - Primitive Header
     - 13
     - :ref:`PCBPrimitveHeader`
     - 
   * - Location
     - 8
     - :ref:`PCBCoordinate`
     - 
   * - Radius
     - 4
     - :ref:`Int32`
     - 
   * - StartAngle
     - 8
     - :ref:`Double`
     - 
   * - EndAngle
     - 8
     - :ref:`Double`
     - 
   * - Width
     - 4
     - :ref:`Int32`
     -
   * - *Unknown*
     - 2
     - :ref:`Byte`
     - Offset 45-46
   * - SolderMaskExpansion
     - 4
     - :ref:`Int32`
     - Offset 47; *unverified* (always 0 in the test data)
   * - *Unknown*
     - 1
     - :ref:`Byte`
     - Offset 51
   * - V7 Layer
     - 4
     - :ref:`PCBV7LayerId`
     - Offset 52
   * - KeepoutRestrictions
     - 1
     - :ref:`Byte`
     - Offset 56; *unverified* (always 0 in the test data)

Fields after Width are missing in blocks written by older Altium versions. Altium-saved arcs in the test data are 60 bytes long.


.. _PCBPrimitive02:

ID 2 - Pad
-------------------

Represents a footprint pad primitive. Structured as:

#. Designator as :ref:`PCBStringBlock`
#. *Unknown* as :ref:`Block`
#. *Unknown* constant :code:`|&|0` as :ref:`PCBStringBlock`
#. *Unknown* as :ref:`Block`
#. First :ref:`Block` on information
#. Second :ref:`Block` on information

First block on information:

.. list-table:: 
   :header-rows: 1
   :widths: auto

   * - **Name**
     - **Size (Byte)**
     - **Datatype**
     - **Comment**
   * - Primitive Header
     - 13
     - :ref:`PCBPrimitveHeader`
     - 
   * - Location
     - 8
     - :ref:`PCBCoordinate`
     - 
   * - SizeTop
     - 8
     - :ref:`PCBCoordinate`
     - 
   * - SizeMiddle
     - 8
     - :ref:`PCBCoordinate`
     - 
   * - SizeBottom
     - 8
     - :ref:`PCBCoordinate`
     - 
   * - HoleSize
     - 4
     - :ref:`Int32`
     - 
   * - ShapeTop
     - 1
     - :ref:`PCBPadShape`
     - 
   * - ShapeMiddle
     - 1
     - :ref:`PCBPadShape`
     - 
   * - ShapeBottom
     - 1
     - :ref:`PCBPadShape`
     - 
   * - Rotation
     - 8
     - :ref:`Double`
     - 
   * - IsPlated
     - 1
     - :ref:`Boolean`
     - Offset 60
   * - *Unknown*
     - 1
     - :ref:`Byte`
     - Offset 61
   * - StackMode
     - 1
     - :ref:`PCBStackMode`
     - Offset 62
   * - *Reserved*
     - 4
     - :ref:`Byte`
     - Offset 63-66
   * - PlaneConnectStyle
     - 1
     - :ref:`PCBPlaneConnectStyle`
     - Offset 67; *unverified*
   * - ReliefConductorWidth
     - 4
     - :ref:`Int32`
     - Offset 68
   * - ReliefEntries
     - 2
     - :ref:`Int16`
     - Offset 72; default 4
   * - ReliefAirGap
     - 4
     - :ref:`Int32`
     - Offset 74
   * - PowerPlaneReliefExpansion
     - 4
     - :ref:`Int32`
     - Offset 78
   * - PowerPlaneClearance
     - 4
     - :ref:`Int32`
     - Offset 82
   * - PasteMaskExpansion
     - 4
     - :ref:`Int32`
     - Offset 86
   * - SolderMaskExpansion
     - 4
     - :ref:`Int32`
     - Offset 90
   * - *Cache validity*
     - 7
     - :ref:`Byte`
     - Offset 94-100
   * - PasteMaskMode
     - 1
     - :ref:`PCBMaskExpansionMode`
     - Offset 101
   * - SolderMaskMode
     - 1
     - :ref:`PCBMaskExpansionMode`
     - Offset 102
   * - *Reserved / cache*
     - 7
     - :ref:`Byte`
     - Offset 103-109
   * - JumperId
     - 2
     - :ref:`Int16`
     - Offset 110
   * - *Unknown*
     - 2
     - :ref:`Byte`
     - Offset 112-113
   * - V7 Layer
     - 4
     - :ref:`PCBV7LayerId`
     - Offset 114
   * - *Unknown*
     - 8
     - :ref:`Byte`
     - Offset 118-125
   * - Identity GUIDs
     - 2 * 16
     - :ref:`Byte`
     - Offset 126-141 and 142-157
   * - *Unknown*
     - 4
     - :ref:`Byte`
     - Offset 158-161
   * - HolePositiveTolerance
     - 4
     - :ref:`Int32`
     - Offset 162; :code:`0x7FFFFFFF` = not set
   * - HoleNegativeTolerance
     - 4
     - :ref:`Int32`
     - Offset 166; :code:`0x7FFFFFFF` = not set

Offsets 68, 72, 74, 78, 82, 86, 90, 101, 102, 110, 162 and 166 are verified against Altium's export. Altium-saved pads in the test data have a first block of 202 bytes; older files write shorter blocks.

Second block on information:

.. list-table:: 
   :header-rows: 1
   :widths: auto

   * - **Name**
     - **Size (Bytes)**
     - **Datatype**
     - **Comment**
   * - Pad X Size of Middle Layers
     - 29 * 4
     - :ref:`Int32`
     - Needs to be combined into array of :code:`SizeMiddleLayers`
   * - Pad Y Size of Middle Layers
     - 29 * 4
     - :ref:`Int32`
     - Needs to be combined into array of :code:`SizeMiddleLayers`
   * - SizeMiddleLayers
     - 
     - :ref:`PCBCoordinate`
     - Merge of previous fields
   * - ShapeLayers
     - 29 * 1
     - :ref:`PCBPadShape`
     -
   * - *Unknown*
     - 1
     - :ref:`Byte`
     - 
   * - HoleShape
     - 1
     - :ref:`PCBHoleShape`
     - 
   * - HoleSlotLength
     - 4
     - :ref:`Int32`
     - 
   * - HoleRotation
     - 8
     - :ref:`Double`
     - 
   * - Offset X from Hole Center
     - 32 * 4
     - :ref:`Int32`
     - Needs to be combined into array of :code:`OffsetsFromHoleCenter`
   * - Offset Y from Hole Center
     - 32 * 4
     - :ref:`Int32`
     - Needs to be combined into array of :code:`OffsetsFromHoleCenter`
   * - OffsetsFromHoleCenter
     - 
     - :ref:`PCBCoordinate`
     - Merge of previous fields
   * - HasRoundedRect
     - 1
     - :ref:`Boolean`
     - 
   * - Shape Layers
     - 32 * 1
     - :ref:`Byte`
     - Use only if :code:`HasRoundedRect`, otherwise ignore
   * - CornerRadiusPercentage
     - 32 * 1
     - :ref:`Byte`
     -

These fields add up to 596 bytes. When :code:`HasRoundedRect` is set, the effective shapes are Shape Layers [0] for top, [1] for middle and [31] for bottom (or the top shape when StackMode is 0).

After the 596 bytes, full-stack pads can have a tail:

#. 32 bytes reserved
#. Entry count as :ref:`UInt32`
#. Entry stride in bytes as :ref:`UInt32`
#. For each entry (15 bytes, skip :code:`stride - 15` extra bytes):

   #. Layer code as :ref:`Byte`
   #. 4 flags as :ref:`Byte`
   #. Size X as :ref:`Int32`
   #. Size Y as :ref:`Int32`
   #. Corner radius percentage as :ref:`Byte`
   #. Trailing :ref:`Byte`

pyAltiumLib does not read this tail.

.. _PCBPrimitive03:

ID 3 - Via
-----------------

Represents a footprint via primitive. Contains only one :ref:`Block` with the following data:

.. list-table:: 
   :header-rows: 1
   :widths: auto

   * - **Name**
     - **Size (Bytes)**
     - **Datatype**
     - **Comment**
   * - Primitive Header
     - 13
     - :ref:`PCBPrimitveHeader`
     - 
   * - Location
     - 8
     - :ref:`PCBCoordinate`
     - 
   * - Diameter
     - 4
     - :ref:`Int32`
     - 
   * - HoleSize
     - 4
     - :ref:`Int32`
     - 
   * - FromLayer
     - 1
     - :ref:`Byte`
     - 
   * - ToLayer
     - 1
     - :ref:`Byte`
     - 
   * - PlaneConnectStyle
     - 1
     - :ref:`PCBPlaneConnectStyle`
     - Offset 31; *unverified*
   * - ThermalReliefAirGapWidth
     - 4
     - :ref:`Int32`
     - Offset 32
   * - ThermalReliefConductors
     - 1
     - :ref:`Byte`
     - Offset 36; relief entries
   * - *Unknown*
     - 1
     - :ref:`Byte`
     - Offset 37
   * - ReliefConductorWidth
     - 4
     - :ref:`Int32`
     - Offset 38
   * - PowerPlaneReliefExpansion
     - 4
     - :ref:`Int32`
     - Offset 42
   * - PowerPlaneClearance
     - 4
     - :ref:`Int32`
     - Offset 46
   * - PasteMaskExpansion
     - 4
     - :ref:`Int32`
     - Offset 50
   * - SolderMaskExpansion
     - 4
     - :ref:`Int32`
     - Offset 54; front side
   * - *Unknown*
     - 3
     - :ref:`Byte`
     - Offset 58-60
   * - *Cache word*
     - 4
     - :ref:`UInt32`
     - Offset 61
   * - *Unknown*
     - 1
     - :ref:`Byte`
     - Offset 65
   * - SolderMaskMode
     - 1
     - :ref:`PCBMaskExpansionMode`
     - Offset 66
   * - *Unknown*
     - 7
     - :ref:`Byte`
     - Offset 67-73
   * - DiameterStackMode
     - 1
     - :ref:`PCBStackMode`
     - Offset 74
   * - Diameter
     - 32 * 4
     - :ref:`Int32`
     - Offset 75-202; one diameter per layer
   * - *Unknown*
     - 39
     - :ref:`Byte`
     - Offset 203-241
   * - SolderMaskExpansionBack
     - 4
     - :ref:`Int32`
     - Offset 242
   * - *Unknown*
     - 12
     - :ref:`Byte`
     - Offset 246-257
   * - SolderMaskExpansionFromHoleEdge
     - 1
     - :ref:`Boolean`
     - Offset 258
   * - Identity GUIDs
     - 2 * 16
     - :ref:`Byte`
     - Offset 259-274 and 275-290
   * - HolePositiveTolerance
     - 4
     - :ref:`Int32`
     - Offset 291; :code:`0x7FFFFFFF` = not set
   * - HoleNegativeTolerance
     - 4
     - :ref:`Int32`
     - Offset 295; :code:`0x7FFFFFFF` = not set
   * - *Unknown*
     - 13
     - :ref:`Byte`
     - Offset 299-311
   * - DrillLayerPairType
     - 1
     - :ref:`Byte`
     - Offset 312
   * - *Unknown*
     - 8
     - :ref:`Byte`
     - Offset 313-320

Altium-saved vias in the test data have a block of 321 bytes. Offsets 32, 36, 38, 42, 46, 50, 54, 74, 75, 242, 258, 291 and 295 are verified against Altium's export.

.. _PCBPrimitive04:

ID 4 - Track
----------------

Represents a footprint track primitive. Contains only one :ref:`Block` with the following data:

.. list-table:: 
   :header-rows: 1
   :widths: auto

   * - **Name**
     - **Size (Bytes)**
     - **Datatype**
     - **Comment**
   * - Primitive Header
     - 13
     - :ref:`PCBPrimitveHeader`
     - 
   * - Start
     - 8
     - :ref:`PCBCoordinate`
     - X/Y PCBCoordinate
   * - End
     - 8
     - :ref:`PCBCoordinate`
     - X/Y PCBCoordinate
   * - Width
     - 4
     - :ref:`Int32`
     -
   * - *Unknown*
     - 2
     - :ref:`Byte`
     - Offset 33-34
   * - SolderMaskExpansion
     - 4
     - :ref:`Int32`
     - Offset 35; *unverified*
   * - *Unknown*
     - 2
     - :ref:`Byte`
     - Offset 39-40
   * - V7 Layer
     - 4
     - :ref:`PCBV7LayerId`
     - Offset 41
   * - KeepoutRestrictions
     - 1
     - :ref:`Byte`
     - Offset 45; *unverified*

Fields after Width are missing in blocks written by older Altium versions. Altium-saved tracks in the test data are 49 bytes long.


.. _PCBPrimitive05:

ID 5 - String
-----------------

Represents a footprint string primitive. Structured as:

#. Information as :ref:`Block`
#. ASCII text as :ref:`PCBStringBlock`

If the variable :code:`WideStringsIndex` is set, read WideStrings

The :code:`FontInvertedRect*` values are only used if :code:`FontInvertedRect` or :code:`IsFrame` (e.g. multi-line
text) is set; otherwise they may hold stale values, and :code:`Corner` is the bottom left corner of the text,
rotated by :code:`Rotation` around it.

The information are structured as follows:

.. list-table:: 
   :header-rows: 1
   :widths: auto

   * - **Name**
     - **Size (Bytes)**
     - **Datatype**
     - **Comment**
   * - Primitive Header
     - 13
     - :ref:`PCBPrimitveHeader`
     - 
   * - Corner
     - 8
     - :ref:`PCBCoordinate`
     - 
   * - Height
     - 4
     - :ref:`Int32`
     - 
   * - FontId
     - 2
     - :ref:`PCBFontId`
     - Offset 25
   * - Rotation
     - 8
     - :ref:`Double`
     - Offset 27
   * - Mirrored
     - 1
     - :ref:`Boolean`
     - Offset 35
   * - StrokeWidth
     - 4
     - :ref:`Int32`
     - Offset 36
   * - IsComment
     - 1
     - :ref:`Boolean`
     - Offset 40
   * - IsDesignator
     - 1
     - :ref:`Boolean`
     - Offset 41
   * - CharSet
     - 1
     - :ref:`Byte`
     - Offset 42
   * - TextKind
     - 1
     - :ref:`PCBTextKind`
     - Offset 43; 0 for barcodes, see offset 160
   * - FontBold
     - 1
     - :ref:`Boolean`
     - Offset 44
   * - FontItalic
     - 1
     - :ref:`Boolean`
     - Offset 45
   * - FontName
     - 64
     - UTF-16LE text
     - Offset 46-109; NUL-terminated
   * - FontInverted
     - 1
     - :ref:`Boolean`
     - Offset 110
   * - FontInvertedBorder
     - 4
     - :ref:`Int32`
     - Offset 111
   * - WideStringsIndex
     - 4
     - :ref:`Int32`
     - Offset 115; entry of the WideStrings stream
   * - UnionIndex
     - 4
     - :ref:`Int32`
     - Offset 119
   * - FontInvertedRect
     - 1
     - :ref:`Boolean`
     - Offset 123
   * - FontInvertedRectWidth
     - 4
     - :ref:`Int32`
     - Offset 124
   * - FontInvertedRectHeight
     - 4
     - :ref:`Int32`
     - Offset 128
   * - FontInvertedRectJustification
     - 1
     - :ref:`PCBTextJustification`
     - Offset 132
   * - FontInvertedRectTextOffset
     - 4
     - :ref:`Int32`
     - Offset 133
   * - BarcodeFullWidth
     - 4
     - :ref:`Int32`
     - Offset 137
   * - BarcodeFullHeight
     - 4
     - :ref:`Int32`
     - Offset 141
   * - BarcodeXMargin
     - 4
     - :ref:`Int32`
     - Offset 145
   * - BarcodeYMargin
     - 4
     - :ref:`Int32`
     - Offset 149
   * - BarcodeMinWidth
     - 4
     - :ref:`Int32`
     - Offset 153
   * - BarcodeKind
     - 1
     - :ref:`PCBBarcodeKind`
     - Offset 157
   * - BarcodeRenderMode
     - 1
     - :ref:`Byte`
     - Offset 158
   * - BarcodeInverted
     - 1
     - :ref:`Boolean`
     - Offset 159
   * - TextKind
     - 1
     - :ref:`PCBTextKind`
     - Offset 160; authoritative
   * - BarcodeFontName
     - 64
     - UTF-16LE text
     - Offset 161-224; NUL-terminated
   * - BarcodeShowText
     - 1
     - :ref:`Boolean`
     - Offset 225
   * - V7 Layer
     - 4
     - :ref:`PCBV7LayerId`
     - Offset 226
   * - IsFrame
     - 1
     - :ref:`Boolean`
     - Offset 230
   * - IsOffsetBorder
     - 1
     - :ref:`Boolean`
     - Offset 231
   * - *Unknown*
     - 8
     - :ref:`Byte`
     - Offset 232-239
   * - IsJustificationValid
     - 1
     - :ref:`Boolean`
     - Offset 240
   * - AdvanceSnapping
     - 1
     - :ref:`Boolean`
     - Offset 241
   * - *Unknown*
     - 2
     - :ref:`Byte`
     - Offset 242-243
   * - SnapPointX
     - 4
     - :ref:`Int32`
     - Offset 244
   * - SnapPointY
     - 4
     - :ref:`Int32`
     - Offset 248

Altium-saved texts in the test data have a block of 252 bytes; older files write shorter blocks, so every field after StrokeWidth may be missing. Barcode margins at 145/149 are verified (200000 in every test text); there are no barcode margins at 78/82, which lie inside FontName.

.. _PCBPrimitive06:

ID 6 - Fill
-------------------

Represents a footprint fill primitive. Contains only one :ref:`Block` with the following data:

.. list-table:: 
   :header-rows: 1
   :widths: auto

   * - **Name**
     - **Size (Bytes)**
     - **Datatype**
     - **Comment**
   * - Primitive Header
     - 13
     - :ref:`PCBPrimitveHeader`
     - 
   * - Corner1
     - 8
     - :ref:`PCBCoordinate`
     - 
   * - Corner2
     - 8
     - :ref:`PCBCoordinate`
     - 
   * - Rotation
     - 8
     - :ref:`Double`
     -
   * - SolderMaskExpansion
     - 4
     - :ref:`Int32`
     - Offset 37; *unverified*
   * - *Unknown*
     - 1
     - :ref:`Byte`
     - Offset 41
   * - V7 Layer
     - 4
     - :ref:`PCBV7LayerId`
     - Offset 42
   * - KeepoutRestrictions
     - 1
     - :ref:`Byte`
     - Offset 46; *unverified*

Fields after Rotation are missing in blocks written by older Altium versions. Altium-saved fills in the test data are 50 bytes long.


.. _PCBPrimitive11:

ID 11 - Region
-------------------

Represents a footprint region primitive. Contains only one :ref:`Block` with the following data:

.. list-table:: 
   :header-rows: 1
   :widths: auto

   * - **Name**
     - **Size (Bytes)**
     - **Datatype**
     - **Comment**
   * - Primitive Header
     - 13
     - :ref:`PCBPrimitveHeader`
     - 
   * - *Reserved*
     - 1
     - :ref:`Byte`
     - Offset 13
   * - HoleCount
     - 2
     - 16-bit unsigned integer
     - Offset 14
   * - *Reserved*
     - 2
     - :ref:`Byte`
     - Offset 16-17
   * - Parameters
     -
     - :ref:`ParameterCollection`
     -
   * - outlineSize
     - 4
     - :ref:`UInt32`
     - Number of outline points
   * - Outline X Point
     - 8
     - :ref:`Double`
     - Needs to be combined into array of :code:`Outline`
   * - Outline Y Point
     - 8
     - :ref:`Double`
     - Needs to be combined into array of :code:`Outline`
   * - Outline
     - n * 8
     - :ref:`PCBCoordinate`
     -
   * - Holes
     -
     -
     - :code:`HoleCount` contours, each a vertex count as :ref:`UInt32` followed by that many (x, y) pairs of :ref:`Double`

Verified with a region with 2 holes, whose contours consume the block exactly. Keys of the parameters:

- :code:`V7_LAYER`, :code:`NAME`, :code:`KIND`
- :code:`SUBPOLYINDEX`, :code:`UNIONINDEX`
- :code:`ARCRESOLUTION`, :code:`ISSHAPEBASED`, :code:`CAVITYHEIGHT`
- :code:`KEEPOUTRESTRICTIONS`

.. _PCBPrimitive12:

ID 12 - Component Body
-----------------------

Represents a footprint 3D component body. Contains only one :ref:`Block`, framed like a region (verified for all 20 bodies in the Altium-saved test libraries):

#. :ref:`PCBPrimitveHeader`, e.g. :code:`45 0C 00` followed by 10 × :code:`FF` (layer 69 = Mechanical 13)
#. 5 reserved bytes (zeros)
#. Parameters as :ref:`ParameterCollection` (:ref:`UInt32` length and a NUL-terminated string)
#. Vertex count as :ref:`UInt32`
#. Vertices as (x, y) pairs of :ref:`Double`

The parameters include:

.. list-table::
   :header-rows: 1
   :widths: auto

   * - **Parameter**
     - **Comment**
   * - V7_LAYER
     - Mechanical layer: ``MECHANICAL{N}`` where N is 1-32. This is the authoritative layer field.
   * - NAME
     - Body name (may be empty)
   * - KIND
     - Body kind (0 = generic)
   * - OVERALLHEIGHT
     - Total height including body and standoff, as a dimension string (e.g. ``39.3701mil``)
   * - STANDOFFHEIGHT
     - Standoff height above board surface
   * - BODYCOLOR3D
     - 3D body colour as a packed RGB integer
   * - BODYOPACITY3D
     - Opacity (0.0-1.0)
   * - MODEL.NAME
     - Embedded 3D model filename (e.g. ``HMC712LP3CE.stp``)
   * - MODEL.EMBED
     - ``TRUE`` if the 3D model binary is embedded in the file
   * - MODEL.CHECKSUM
     - CRC of the embedded model
   * - SUBPOLYINDEX, UNIONINDEX
     - Polygon and union index
   * - ARCRESOLUTION
     - Appears twice in the same block
   * - ISSHAPEBASED, CAVITYHEIGHT
     -
   * - BODYPROJECTION
     -
   * - IDENTIFIER
     - Comma-separated character codes
   * - TEXTURE, TEXTURECENTERX/Y, TEXTURESIZEX/Y, TEXTUREROTATION
     - Texture settings
   * - MODELID
     -
   * - MODEL.2D.X, MODEL.2D.Y, MODEL.2D.ROTATION
     - 2-D placement of the model
   * - MODEL.3D.ROTX, MODEL.3D.ROTY, MODEL.3D.ROTZ, MODEL.3D.DZ
     - 3-D rotation and height offset of the model
   * - MODEL.MODELTYPE, MODEL.MODELSOURCE
     -
   * - MODEL.EXTRUDED.MINZ, MODEL.EXTRUDED.MAXZ
     - Height range of an extruded body
   * - MODEL.SNAPCOUNT, MODEL.S<i>X/Y/Z
     - Snap points of the model

**Layer encoding:** ``V7_LAYER=MECHANICAL{N}`` maps to pyAltiumLib internal layer IDs as follows:
N ≤ 16 → ID = 56 + N (IDs 57-72); N = 17-32 → ID = 66 + N (IDs 83-98).
``V7_LAYER`` is authoritative for Mechanical 17-32, which the 1-byte layer of the header cannot name.
Other primitives name these layers with a :ref:`PCBV7LayerId` field instead.


.. _SchPrimitives:

Schematic Records
=====================

**Fonts:** a :code:`FontId` in a schematic record refers to the font table in the :code:`FileHeader` (:code:`FONTIDCOUNT`, :code:`FONTNAME<i>`, :code:`SIZE<i>`, :code:`BOLD<i>`, :code:`ITALIC<i>`, :code:`UNDERLINE<i>`), numbered from 1. See the :code:`FileHeader` of the schematic library in the file structure.

.. _SchPrimitive01:

ID 1 - Component
-------------------
Set up schematic component part. Other objects, such as lines, pins and labels exist, which are “owned” by the component. The component object seems to occur before any of its child objects.

The parameters of this record are given a :ref:`SchRecord`. This collection includes the default parameters :ref:`SchCommonParameter` and the following parameters:

.. list-table:: 
   :header-rows: 1

   * - **Parameter**
     - **Datatype**
     - **Comment**
   * - LibReference
     - :ref:`String`
     - Symbol Name
   * - ComponentDescription
     - :ref:`String`
     - *optional* Symbol Description
   * - PartCount
     - :ref:`Int32`
     - Number of separated parts within component + 1
   * - AllPinCount
     - :ref:`Int32`
     - Number of Pins
   * - DisplayModeCount
     - :ref:`Int32`
     - Number of alternative symbols for part
   * - CurrentPartId
     - :ref:`Int32`
     -
   * - DisplayMode
     - :ref:`Int32`
     -
   * - Orientation
     - :ref:`Int32`
     -
   * - DesignItemId
     - :ref:`String`
     -
   * - ComponentKind
     - :ref:`Int32`
     -
   * - SourceLibraryName
     - :ref:`String`
     -
   * - LibraryPath
     - :ref:`String`
     -
   * - PartIdLocked
     - :ref:`Boolean`
     -
   * - DesignatorLocked
     - :ref:`Boolean`
     -
   * - PinsMoveable
     - :ref:`Boolean`
     -
   * - PinColor
     - :ref:`Color`
     -
   * - OverideColors
     - :ref:`Boolean`
     - Spelled with one R in the files
   * - ShowHiddenPins
     - :ref:`Boolean`
     -
   * - ShowHiddenFields
     - :ref:`Boolean`
     -
   * - VaultGUID, ItemGUID, RevisionGUID
     - :ref:`String`
     - Links to a managed component

.. _SchPrimitive02:

ID 2 - Pin
-------------------
Component pin, including line, name and number.

The parameters of this record are given a :ref:`SchRecord` of the binary type :ref:`SchBinaryPin`. Some additional parameters are stored in separate streams beside the component's :code:`Data` stream, see :ref:`SchPinSideStreams`. The pin has the following parameters:

.. list-table:: 
   :header-rows: 1

   * - **Parameter**
     - **Datatype**
     - **Comment**
   * - Symbol_InnerEdge
     - :ref:`SchPinSymbol`
     - see ID 3 - IEEE Symbol
   * - Symbol_OuterEdge
     - :ref:`SchPinSymbol`
     - see ID 3 - IEEE Symbol
   * - Symbol_Inside
     - :ref:`SchPinSymbol`
     - see ID 3 - IEEE Symbol
   * - Symbol_Outside
     - :ref:`SchPinSymbol`
     - see ID 3 - IEEE Symbol
   * - Symbol_LineWidth
     - :ref:`SchLineWidth`
     -
   * - Name
     - :ref:`String`
     -
   * - Designator
     - :ref:`String`
     - 
   * - Description
     - :ref:`String`
     - 
   * - FormalType
     - :ref:`Byte`
     -
   * - Electrical
     - :ref:`SchPinElectricalType`
     -
   * - PinConglomerate
     - :ref:`SchPinFlags`
     -
   * - PinLength; PinLength_Frac
     - :ref:`SchCoordinate`
     -
   * - SwapIdPin, SwapIdPart
     - :ref:`String`
     -
   * - DefaultValue
     - :ref:`String`
     -

.. _SchPinSideStreams:

Pin side streams
^^^^^^^^^^^^^^^^^^^

*Unverified (AltiumSharp only); pyAltiumLib does not read these streams yet.* Up to 10 streams beside the component's :code:`Data` stream hold pin data that does not fit into the :ref:`SchBinaryPin` record. Each stream is:

#. Header as :ref:`ParameterCollection` (:ref:`UInt32` length and a NUL-terminated string)
#. Per pin entry:

   #. Size as :ref:`UInt32`
   #. :code:`0xD0` as :ref:`Byte`
   #. Pin index among the component's pins as Pascal string
   #. Length as :ref:`UInt32`
   #. zlib-compressed data

In this list, a UTF-16 entry is a :ref:`UInt32` byte length followed by the text, and a :code:`|` inside a value is written as :code:`¦`. The streams, in the order they are applied:

- :code:`PinFrac`: 3 × :ref:`Int32` (x fraction, y fraction, length fraction)
- :code:`PinDesc`: :ref:`UInt32` length and ASCII text, the description beyond 254 characters
- :code:`PinMiscData`: UTF-16 :code:`|PAIRSWAPID=`
- :code:`PinTextData`: binary; for the name, then the designator: a settings :ref:`Byte` (bit 0 custom position, bit 1 rotation anchor, bits 2-3 quarter turns, bit 4 custom font), then a margin as :ref:`Int32` if bit 0 is set, then a font ID as :ref:`Int16` and a :ref:`Color` as :ref:`Int32` if bit 4 is set
- :code:`PinWideText`: UTF-16 :code:`|DESC=|NAME=|DESIG=|SWAPID=|SWAPIDPART=|DEFVALUE=`, used when text is non-ASCII or has 254 characters or more
- :code:`PinSymbolLineWidth`: UTF-16 :code:`|SYMBOL_LINEWIDTH=`
- :code:`PinPackageLength`, :code:`PinPropagationDelay`, :code:`PinVerticalMarginData`
- :code:`PinFunctionData`: :code:`PinDefinedFunctionsCount` / :code:`PinDefinedFunction<i>`, :code:`PinSelectedFunctionsCount` / :code:`PinSelectedFunction<i>`

.. _SchPrimitive03:

ID 3 - IEEE Symbol
-------------------
Located near some component pins (see ID 2 - Pin)

The parameters of this record are given a :ref:`SchRecord`. This collection includes the default parameters :ref:`SchCommonParameter` and the following parameters:

.. list-table:: 
   :header-rows: 1

   * - **Parameter**
     - **Datatype**
     - **Comment**
   * - Symbol
     - :ref:`SchPinSymbol`
     - 
   * - IsMirrored
     - :ref:`Boolean`
     - 
   * - LineWidth
     - :ref:`SchLineWidth`
     -
   * - ScaleFactor
     - :ref:`SchCoordinate`
     - Has a :code:`_FRAC` key
   * - Mirror
     - :ref:`Boolean`
     -
   * - Orientation
     - :ref:`SchTextOrientation`
     -

.. _SchPrimitive04:

ID 4 - Label
-------------------
Text Note

The parameters of this record are given a :ref:`SchRecord`. This collection includes the default parameters :ref:`SchCommonParameter` and the following parameters:

.. list-table:: 
   :header-rows: 1

   * - **Parameter**
     - **Datatype**
     - **Comment**
   * - Orientation
     - :ref:`SchTextOrientation`
     - 
   * - Justification
     - :ref:`SchTextJustification`
     - 
   * - FontId
     - :ref:`Int32`
     -
   * - Text
     - :ref:`String`
     -
   * - IsMirrored
     - :ref:`Boolean`
     -
   * - IsHidden
     - :ref:`Boolean`
     -

.. _SchPrimitive05:

ID 5 - Bezier
-------------------
Bezier curve for component symbol. Similar structure as ID 6 - Polyline.

The parameters of this record are given a :ref:`SchRecord`. This collection includes the default parameters :ref:`SchCommonParameter` and the following parameters:

.. list-table:: 
   :header-rows: 1

   * - **Parameter**
     - **Datatype**
     - **Comment**
   * - LineStyle
     - :ref:`SchLineStyle`
     - 
   * - LineWidth
     - :ref:`SchLineWidth`
     - 
   * - IsSolid
     - :ref:`Boolean`
     - 
   * - LocationCount
     - :ref:`Int32`
     - Number of vertices
   * - X; X_Frac; Y; Y_Frac
     - :ref:`SchCoordinatePoint`
     - 
   * - Transparent
     - :ref:`Boolean`
     - 

.. _SchPrimitive06:

ID 6 - Polyline
-------------------
Polyline for component symbol. Similar structure as ID 5 - Bezier.

The parameters of this record are given a :ref:`SchRecord`. This collection includes the default parameters :ref:`SchCommonParameter` and the following parameters:

.. list-table:: 
   :header-rows: 1

   * - **Parameter**
     - **Datatype**
     - **Comment**
   * - LineStyle
     - :ref:`SchLineStyle`
     - 
   * - LineWidth
     - :ref:`SchLineWidth`
     - 
   * - IsSolid
     - :ref:`Boolean`
     - 
   * - LocationCount
     - :ref:`Int32`
     - Number of vertices
   * - X; X_Frac; Y; Y_Frac
     - :ref:`SchCoordinatePoint`
     - 
   * - Transparent
     - :ref:`Boolean`
     - 
   * - StartLineShape
     - :ref:`SchLineShape`
     - 
   * - EndLineShape
     - :ref:`SchLineShape`
     - 
   * - LineShapeSize
     - :ref:`Int32`
     - 

.. _SchPrimitive07:

ID 7 - Polygon
-------------------
Polygon for component symbol. Similar structure as ID 6 - Polyline.

The parameters of this record are given a :ref:`SchRecord`. This collection includes the default parameters :ref:`SchCommonParameter` and the following parameters:

.. list-table:: 
   :header-rows: 1

   * - **Parameter**
     - **Datatype**
     - **Comment**
   * - LineWidth
     - :ref:`SchLineWidth`
     - 
   * - IsSolid
     - :ref:`Boolean`
     - 
   * - LocationCount
     - :ref:`Int32`
     - Number of vertices
   * - X; X_Frac; Y; Y_Frac
     - :ref:`SchCoordinatePoint`
     - 
   * - Transparent
     - :ref:`Boolean`
     - 

.. _SchPrimitive08:

ID 8 - Ellipse
-------------------
Ellipse for component symbol. Inherits Circle/Pie properties

The parameters of this record are given a :ref:`SchRecord`. This collection includes the default parameters :ref:`SchCommonParameter` and the following parameters:

.. list-table:: 
   :header-rows: 1

   * - **Parameter**
     - **Datatype**
     - **Comment**
   * - Radius
     - :ref:`SchCoordinate`
     - one coordinate for X-direction
   * - SecondaryRadius
     - :ref:`SchCoordinate`
     - one coordinate for Y-direction
   * - IsSolid
     - :ref:`Boolean`
     - 
   * - Linewidth
     - :ref:`SchLineWidth`
     - 
   * - X; X_Frac; Y; Y_Frac
     - :ref:`SchCoordinate`
     - 
   * - Transparent
     - :ref:`Boolean`
     - 

.. _SchPrimitive09:

ID 9 - Pie
-------------------
Filled circle sector. Like the Arc (ID 12) it has its own start and end angle; it is not fixed to 0-360° (test files contain e.g. :code:`EndAngle=90`).

The parameters of this record are given a :ref:`SchRecord`. This collection includes the default parameters :ref:`SchCommonParameter` and the following parameters:

.. list-table::
   :header-rows: 1

   * - **Parameter**
     - **Datatype**
     - **Comment**
   * - Radius
     - :ref:`SchCoordinate`
     -
   * - StartAngle
     - :ref:`Double`
     - Omitted if 0
   * - EndAngle
     - :ref:`Double`
     -
   * - IsSolid
     - :ref:`Boolean`
     -
   * - AreaColor
     - :ref:`Color`
     -
   * - LineWidth
     - :ref:`SchLineWidth`
     -


.. _SchPrimitive10:

ID 10 - Rounded Rectangle
--------------------------
Similar to Rectangle for component symbol. Corner radius parameters added.

The parameters of this record are given a :ref:`SchRecord`. This collection includes the default parameters :ref:`SchCommonParameter` and the following parameters:

.. list-table:: 
   :header-rows: 1

   * - **Parameter**
     - **Datatype**
     - **Comment**
   * - Corner
     - :ref:`SchCoordinatePoint`
     - Second Coordinate
   * - IsSolid
     - :ref:`Boolean`
     - 
   * - Linewidth
     - :ref:`SchLineWidth`
     - 
   * - Transparent
     - :ref:`Boolean`
     - 
   * - CornerXRadius
     - :ref:`SchCoordinate`
     - 
   * - CornerYRadius
     - :ref:`SchCoordinate`
     -
   * - LineStyle, LineStyleExt
     - :ref:`SchLineStyle`
     -

.. _SchPrimitive11:

ID 11 - Elliptical Arc
-----------------------
Elliptical Arc for component symbol. Inherits Arc properties.

The parameters of this record are given a :ref:`SchRecord`. This collection includes the default parameters :ref:`SchCommonParameter` and the following parameters:

.. list-table:: 
   :header-rows: 1

   * - **Parameter**
     - **Datatype**
     - **Comment**
   * - Radius
     - :ref:`SchCoordinate`
     - one coordinate for X-direction
   * - SecondaryRadius
     - :ref:`SchCoordinate`
     - one coordinate for Y-direction
   * - StartAngle
     - :ref:`Double`
     - 
   * - EndAngle
     - :ref:`Double`
     - 
   * - Linewidth
     - :ref:`SchLineWidth`
     - 
   * - Transparent
     - :ref:`Boolean`
     - 
.. _SchPrimitive12:
  
ID 12 - Arc
-----------------------
Arc for component symbol.

The parameters of this record are given a :ref:`SchRecord`. This collection includes the default parameters :ref:`SchCommonParameter` and the following parameters:

.. list-table:: 
   :header-rows: 1

   * - **Parameter**
     - **Datatype**
     - **Comment**
   * - Radius
     - :ref:`SchCoordinate`
     - one coordinate for X-direction
   * - StartAngle
     - :ref:`Double`
     - 
   * - EndAngle
     - :ref:`Double`
     - 
   * - Linewidth
     - :ref:`SchLineWidth`
     - 
   * - Transparent
     - :ref:`Boolean`
     - 

.. _SchPrimitive13:

ID 13 - Line
-----------------------
Line for component symbol

The parameters of this record are given a :ref:`SchRecord`. This collection includes the default parameters :ref:`SchCommonParameter` and the following parameters:

.. list-table:: 
   :header-rows: 1

   * - **Parameter**
     - **Datatype**
     - **Comment**
   * - Corner
     - :ref:`SchCoordinatePoint`
     - 
   * - LineStyle
     - :ref:`SchLineStyle`
     - 
   * - Linewidth
     - :ref:`SchLineWidth`
     - 

.. _SchPrimitive14:

ID 14 - Rectangle
-----------------------
Rectangle for component symbol.

The parameters of this record are given a :ref:`SchRecord`. This collection includes the default parameters :ref:`SchCommonParameter` and the following parameters:

.. list-table:: 
   :header-rows: 1

   * - **Parameter**
     - **Datatype**
     - **Comment**
   * - Corner
     - :ref:`SchCoordinatePoint`
     - Second Coordinate
   * - IsSolid
     - :ref:`Boolean`
     - 
   * - Linewidth
     - :ref:`SchLineWidth`
     - 
   * - Transparent
     - :ref:`Boolean`
     -
   * - LineStyle, LineStyleExt
     - :ref:`SchLineStyle`
     -

.. _SchPrimitive28:

ID 28 - Text Frame
-----------------------
Text inside a rectangular frame. Not read by pyAltiumLib yet.

The parameters of this record are given a :ref:`SchRecord`. This collection includes the default parameters :ref:`SchCommonParameter` and the following parameters:

.. list-table::
   :header-rows: 1

   * - **Parameter**
     - **Datatype**
     - **Comment**
   * - Location, Corner
     - :ref:`SchCoordinatePoint`
     - Two corners of the frame
   * - LineWidth
     - :ref:`SchLineWidth`
     -
   * - AreaColor, TextColor
     - :ref:`Color`
     -
   * - FontId
     - :ref:`Int32`
     -
   * - IsSolid, ShowBorder, WordWrap, ClipToRect
     - :ref:`Boolean`
     -
   * - Alignment
     - :ref:`Int32`
     -
   * - Text
     - :ref:`String`
     -
   * - TextMargin
     - :ref:`SchCoordinate`
     - Has a :code:`_FRAC` key

.. _SchPrimitive30:

ID 30 - Image
-----------------------
Embedded image. The image bytes are stored in the root :code:`Storage` stream of the library. Not read by pyAltiumLib yet.

.. _SchPrimitive34:

ID 34 - Designator
-----------------------
Designator record for component symbol.

The parameters of this record are given a :ref:`SchRecord`. This collection includes the default parameters :ref:`SchCommonParameter` and the following parameters:

.. list-table:: 
   :header-rows: 1

   * - **Parameter**
     - **Datatype**
     - **Comment**
   * - FontId
     - :ref:`Int32`
     -
   * - Text
     - :ref:`String`
     -
   * - IsMirrored
     - :ref:`Boolean`
     -
   * - IsHidden
     - :ref:`Boolean`
     -
   * - Description, ParamType
     - :ref:`String`
     -
   * - Orientation
     - :ref:`SchTextOrientation`
     -
   * - Justification
     - :ref:`SchTextJustification`
     -
   * - ShowName, HideName, ReadOnlyState, NotAutoPosition
     - :ref:`Boolean`
     -
   * - TextHorzAnchor, TextVertAnchor
     - :ref:`Int32`
     -
   * - IsConfigurable, IsRule, IsSystemParameter
     - :ref:`Boolean`
     -

.. _SchPrimitive41:

ID 41 - Parameter
-----------------------
Parameter record for component symbol.

The parameters of this record are given a :ref:`SchRecord`. This collection includes the default parameters :ref:`SchCommonParameter` and the following parameters:

.. list-table:: 
   :header-rows: 1

   * - **Parameter**
     - **Datatype**
     - **Comment**
   * - FontId
     - :ref:`Int32`
     -
   * - Name
     - :ref:`String`
     -
   * - Text
     - :ref:`String`
     -
   * - IsMirrored
     - :ref:`Boolean`
     -
   * - IsHidden
     - :ref:`Boolean`
     -
   * - Description, ParamType
     - :ref:`String`
     -
   * - Orientation
     - :ref:`SchTextOrientation`
     -
   * - Justification
     - :ref:`SchTextJustification`
     -
   * - ShowName, HideName, ReadOnlyState, NotAutoPosition
     - :ref:`Boolean`
     -
   * - TextHorzAnchor, TextVertAnchor
     - :ref:`Int32`
     -
   * - IsConfigurable, IsRule, IsSystemParameter
     - :ref:`Boolean`
     -

.. _SchPrimitive44:

ID 44 - Implementation List
-----------------------------
Container for the models linked to the component (footprints, simulation models, 3D models). Has no parameters besides :code:`RECORD`. The following :ref:`SchPrimitive45` records refer to it through :code:`OwnerIndex`. This record is not drawn.

.. _SchPrimitive45:

ID 45 - Implementation
-----------------------
A single model linked to the component. Its :code:`OwnerIndex` points to the :ref:`SchPrimitive44`. This record is not drawn; pyAltiumLib collects these records in :code:`SchLibSymbol.Models`.

The parameters of this record are given a :ref:`SchRecord` and include the following parameters:

.. list-table:: 
   :header-rows: 1

   * - **Parameter**
     - **Datatype**
     - **Comment**
   * - OwnerIndex
     - :ref:`Int32`
     - Index of the :ref:`SchPrimitive44` record
   * - IndexInSheet
     - :ref:`Int32`
     -
   * - ModelName
     - :ref:`String`
     - Name of the model, e.g. the footprint name
   * - ModelType
     - :ref:`String`
     - :code:`PCBLIB` (footprint), :code:`SIM` (simulation model) or :code:`PCB3DLIB` (3D model)
   * - Description
     - :ref:`String`
     -
   * - DatafileCount
     - :ref:`Int32`
     - Number of :code:`ModelDatafileEntity<n>` / :code:`ModelDatafileKind<n>` pairs
   * - ModelDatafileEntity<n>
     - :ref:`String`
     - Name of the model inside the data file, e.g. the footprint name in the PcbLib
   * - ModelDatafileKind<n>
     - :ref:`String`
     - Kind of the data file, e.g. :code:`PCBLib`; :code:`UNKNOWN.` for simulation models?
   * - IsCurrent
     - :ref:`Boolean`
     - :code:`T` if this is the selected model of its type
   * - UniqueID
     - :ref:`String`
     -

.. _SchPrimitive46:

ID 46 - Map Definer List
-----------------------------
Container for the pin-to-pad mapping of an :ref:`SchPrimitive45`; :code:`OwnerIndex` points to that implementation.

.. _SchPrimitive47:

ID 47 - Map Definer
-----------------------------
A single pin-to-pad mapping entry inside a :ref:`SchPrimitive46`.

.. _SchPrimitive48:

ID 48 - Implementation Parameter List
---------------------------------------
Container for the model parameters of an :ref:`SchPrimitive45`; :code:`OwnerIndex` points to that implementation.
