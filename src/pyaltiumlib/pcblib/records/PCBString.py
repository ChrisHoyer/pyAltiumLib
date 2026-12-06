from pyaltiumlib.pcblib.records.base import GenericPCBRecord
from pyaltiumlib.datatypes import BinaryReader, Coordinate, CoordinatePoint
from pyaltiumlib.datatypes import PCBTextJustification, PCBTextKind

from typing import Tuple

# Configure logging
import logging
logger = logging.getLogger(__name__)

class PcbString(GenericPCBRecord):
    """
    Implementation of a pcb record
    See also :ref:`PCBPrimitive05` details on this PCB records. This record can be drawn.
    
    :param class parent: Parent symbol object 
    :param Dict data: Dictionary containing raw record data
    """

    def __init__(self, parent, stream):
        super().__init__(parent)

        try:
            block = BinaryReader.from_stream(stream)
            string = BinaryReader.from_stream(stream)

           # Read Block 
            if block.has_content():
                self.read_common( block.read(13) )
                self.corner1 = block.read_bin_coord()
                self.height = Coordinate.parse_bin( block.read(4) ) 
                self.font_id = block.read_int16()
                self.stroke_font = self.font_id  # old name, kept for compatibility
                self.rotation = block.read_double()
                self.mirrored = bool(block.read_byte())
                self.stroke_width = Coordinate.parse_bin( block.read(4) )

                # fixed layout, see PCBPrimitive05; fields missing in older files stay None
                data = block.data
                if block.length() >= 123:
                    self.is_comment = bool(data[40])
                    self.is_designator = bool(data[41])
                    self.font_bold = data[44:45]
                    self.font_italic = data[45:46]
                    block.offset = 46
                    self.font_name = block.read_unicode_text(length=64)
                    self.font_inverted = data[110:111]
                    self.font_inverted_border = self._unpack_at(data, 111, "<I")
                    self.widestring_index = self._unpack_at(data, 115, "<I")
                    self.union_index = self._unpack_at(data, 119, "<I")
                    self.font_inverted_rect = bool(data[123])

                    # byte 43 is 0 for barcodes, byte 160 then holds the real kind
                    kind = self._unpack_at(data, 160, "B", data[43])
                    self.text_kind = PCBTextKind(kind)
                else:
                    # short records carry no font information
                    self.text_kind = PCBTextKind(0)
                    self.font_name = ""
                    self.font_inverted_rect = False

                self.font_inverted_rect_width = self._coord_at(data, 124)
                self.font_inverted_rect_height = self._coord_at(data, 128)
                justification = self._unpack_at(data, 132, "B")
                self.font_inverted_rect_justification = (None if justification is None
                                                         else PCBTextJustification(justification))
                self.font_inverted_rect_text_offset = self._unpack_at(data, 133, "<I")

                self.barcode_full_width = self._coord_at(data, 137)
                self.barcode_full_height = self._coord_at(data, 141)
                self.barcode_margin_lr = self._unpack_at(data, 145, "<I")  # raw units
                self.barcode_margin_tb = self._unpack_at(data, 149, "<I")  # raw units
                self.barcode_min_width = self._coord_at(data, 153)
                self.barcode_kind = self._unpack_at(data, 157, "B")
                self.barcode_render_mode = self._unpack_at(data, 158, "B")
                self.barcode_inverted = self._unpack_at(data, 159, "B")
                self.barcode_font_name = None
                if len(data) >= 225:
                    block.offset = 161
                    self.barcode_font_name = block.read_unicode_text(length=64)
                self.barcode_show_text = self._unpack_at(data, 225, "B")

                self._apply_v7_layer(data, 226)

                self.is_frame = self._unpack_at(data, 230, "B")
                self.is_offset_border = self._unpack_at(data, 231, "B")
                self.is_justification_valid = self._unpack_at(data, 240, "B")
                self.advance_snapping = self._unpack_at(data, 241, "B")
                self.snap_point_x = self._coord_at(data, 244)
                self.snap_point_y = self._coord_at(data, 248)

            if string.has_content():
                self.text = string.read_string_block()
                
            if self.layer > 0: self.is_drawable = True
                
        except Exception as e:
            logger.error(f"Failed to parse PCB record: {str(e)}")

# =============================================================================
#     Drawing related
# ============================================================================= 

    def get_bounding_box(self) -> Tuple[CoordinatePoint, CoordinatePoint]:
        """
        Generates and returns a bounding box for this record
        
        :return: List with two coordinate entries 
        :rtype: tuple with :ref:`DataTypeCoordinatePoint`
        """
        try:
            if not (self.font_inverted_rect or self.is_frame):
                # Rect width/height/justification are only used by inverted rect and text frame
                # (e.g. multi-line text); otherwise they can be stale. corner1 is then the bottom
                # left corner of the text, which is rotated around it; the width is estimated.
                self.alignment = {
                    "vertical": "text-after-edge",
                    "horizontal": "start",
                    "rotation": -self.rotation,
                    "anchor": self.corner1.copy()
                }

                width = self.height * len(self.text) * 0.6
                corners = [CoordinatePoint(self.corner1.x, self.corner1.y),
                           CoordinatePoint(self.corner1.x + width, self.corner1.y),
                           CoordinatePoint(self.corner1.x + width, self.corner1.y - self.height),
                           CoordinatePoint(self.corner1.x, self.corner1.y - self.height)]
                rotated = [corner.rotate(self.corner1, -self.rotation) for corner in corners]
                xs = [corner.x for corner in rotated]
                ys = [corner.y for corner in rotated]
                return [CoordinatePoint(min(xs), min(ys)), CoordinatePoint(max(xs), max(ys))]

            self.alignment = {
                "vertical": self.font_inverted_rect_justification.get_vertical(),
                "horizontal": self.font_inverted_rect_justification.get_horizontal(),
                "rotation": -self.rotation,
                "anchor": self.corner1.copy()
            }

            left_top = self.corner1.copy()
            right_bot = self.corner1.copy()
            left_top.y -= self.font_inverted_rect_height
            right_bot.x += self.font_inverted_rect_width

            if self.alignment["vertical"] == "text-after-edge":
                self.alignment["anchor"].y -= self.font_inverted_rect_height
                left_top.y -= self.font_inverted_rect_height
                right_bot.y -= self.font_inverted_rect_height
            elif self.alignment["vertical"] == "central":
                self.alignment["anchor"].y -= self.font_inverted_rect_height / 2
            elif self.alignment["vertical"] == "text-before-edge":
                self.alignment["anchor"].y = self.corner1.y
                left_top.y += self.font_inverted_rect_height
                right_bot.y += self.font_inverted_rect_height

            if self.alignment["horizontal"] == "end":
                self.alignment["anchor"].x += self.font_inverted_rect_width
            elif self.alignment["horizontal"] == "middle":
                self.alignment["anchor"].x += self.font_inverted_rect_width / 2
            elif self.alignment["horizontal"] == "start":
                self.alignment["anchor"].x = self.corner1.x

            self.alignment["anchor"] = self.alignment["anchor"].rotate(self.corner1, -self.rotation)
            left_top = left_top.rotate(self.corner1, -self.rotation)
            right_bot = right_bot.rotate(self.corner1, -self.rotation)

            return [left_top, right_bot]
        
        except Exception as e:
            logger.error(f"Error calculating bounding box: {str(e)}")
            return self.corner1, self.corner1

    def draw_svg(self, dwg, offset, zoom) -> None:
        """
        Draw pcb record using svgwrite.
        
        :param graphic dwg: svg drawing object
        :param CoordinatePoint offset: Move drawing by the given offset as :ref:`DataTypeCoordinatePoint`
        :param float zoom: Scaling Factor for all elements  
        """
        try:
            insert = (self.alignment["anchor"] * zoom) + offset
            
            layer = self.get_layer_by_id(self.layer)
            if layer is None:
                logger.error(f"Invalid layer ID: {self.layer}")

            font = self.text_kind.get_font() if self.text_kind == PCBTextKind(0) else self.font_name

            drawing_primitive = dwg.text(
                self.text,
                font_size=int(self.height * zoom),
                font_family=font,
                insert=insert.to_int_tuple(),
                fill=layer.color.to_hex(),
                dominant_baseline=self.alignment["vertical"],
                text_anchor=self.alignment["horizontal"],
                transform=f"rotate({self.alignment['rotation']} {int(insert.x)} {int(insert.y)})"
            )

            self.Footprint._graphic_layers[self.layer].add(drawing_primitive)
        except Exception as e:
            logger.error(f"Failed to draw PCB string: {str(e)}")