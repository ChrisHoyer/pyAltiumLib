from pyaltiumlib.svgrecord import SvgRecordMixin
from pyaltiumlib.datatypes.coordinate import Coordinate

import struct

# Set up logging
import logging
logger = logging.getLogger(__name__)

class GenericPCBRecord(SvgRecordMixin):
    """
    Base class for all PCB records in altium library. 
    See also :ref:`PCBPrimitveHeader` for more details on PCB records.
    
    :param class parent: Parent symbol object    
    """
    
    def __init__(self, parent):
        
        self.Footprint = parent
        self.is_drawable = False
                
    def __repr__(self) -> str:
        """
        :return: A string representation of the record object
        :rtype: str
        """
        return f"{self.__class__.__name__}"
        
    def read_common(self, byte_array):
        """
        Read PCB Record common parameters from byte array. The length of
        the byte array has to be 13 bytes.
        
        :param bytes byte_array: Array with common parameters for footprint records    
        """        
        if len(byte_array) != 13:
            logger.error("PCB reecord common parameters array length is not 13!")
        
        self.layer = byte_array[0]

        self.unlocked = bool( byte_array[1] & 0x04 ) 
        self.tenting_top = bool( byte_array[1] & 0x20 ) 
        self.tenting_bottom = bool( byte_array[1] & 0x40 ) 
        self.fabrication_top = bool( byte_array[1] & 0x80 ) 
        self.fabrication_bottom = bool( byte_array[2] & 0x01 ) 
        self.keepout = bool( byte_array[2] & 0x02 )
        
        # net, polygon and component index (0xFFFF = none); always 0xFF in a PcbLib
        if not all(byte == 0xFF for byte in byte_array[3:13]):
            logger.error("PCB record common parameters array spacer is not as expected")

        
    def get_layer_by_id(self, layerid): 
        """
        Retrieves the layer by the layer id given by the reocrd.

        :return: The record ID, or None if not found.
        :rtype: Layer or None
        """        
        for layer in self.Footprint.LibFile.Layers:
            if layer.id == layerid: 
                return layer
        
        logger.error(f"Can not find layer ID: {layerid}")
        return None

        
    @staticmethod
    def _unpack_at(data: bytes, offset: int, fmt: str, default=None):
        """
        Value of struct format `fmt` (e.g. ``"<i"``) at a fixed offset of a block.
        Older Altium versions write shorter blocks, so a missing field gives `default`.
        """
        if offset + struct.calcsize(fmt) > len(data):
            return default
        return struct.unpack_from(fmt, data, offset)[0]

    @staticmethod
    def _coord_at(data: bytes, offset: int):
        """
        :ref:`PCBCoordinate` at a fixed offset of a block, or None if the block is too short.
        """
        if offset + 4 > len(data):
            return None
        return Coordinate.parse_bin(data[offset:offset + 4])

    def _apply_v7_layer(self, data: bytes, offset: int):
        """
        Read the :ref:`PCBV7LayerId` at a fixed offset of the block as `v7_layer`.
        The 1-byte layer of the common header can only name Mechanical 1-16; for
        Mechanical 17-32 only the V7 layer ID names the real layer.
        """
        self.v7_layer = self._unpack_at(data, offset, "<I")
        if self.v7_layer is not None and self.v7_layer >> 16 == 0x0102:
            n = self.v7_layer & 0xFFFF
            if 17 <= n <= 32:
                self.layer = 66 + n  # internal ID of Mech 17-32

    def get_svg_rounded_rect_path(self, start, size, layer_id, radius_percentage = 100):
        """
        This function returns the svg path data for a rounded rectangle.
    
        :param CoordinatePoint start: The start coordinates of the rounded rectangle
        :param CoordinatePoint size: The size coordinates of the rounded rectangle
        :param int layer_id: The layer id of the rounded rectangle
        :param float radius_percentage: The start angle of the arc
    
        :return: corresponding svg path data for arc
        """        
        radius = (min(size.x, size.y) / 2) *  radius_percentage / 100 + 0.01
                 
        path_data = [
            f"M {int(start.x + radius)} {int(start.y)}",
            f"L {int(start.x + size.x - radius)} {int(start.y)}",
            f"A {abs(int(radius))} {abs(int(radius))} 0 0 1 {int(start.x + size.x)} {int(start.y + radius)}",
            f"L {int(start.x + size.x)} {int(start.y + size.y - radius)}",
            f"A {abs(int(radius))} {abs(int(radius))} 0 0 1 {int(start.x + size.x - radius)} {int(start.y + size.y)}",
            f"L {int(start.x + radius)} {int(start.y + size.y)}",
            f"A {abs(int(radius))} {abs(int(radius))} 0 0 1 {int(start.x)} {int(start.y + size.y - radius)}",
            f"L {int(start.x)} {int(start.y + radius)}",
            f"A {abs(int(radius))} {abs(int(radius))} 0 0 1 {int(start.x + radius)} {int(start.y)}",
            "Z"
        ]
        
        return " ".join(path_data)

    def get_svg_keepout_pattern(self, graphic, layer_id, size=10, stroke=1) -> None:
        """
        This function returns and defines the svg keep out pattern.
        
        :param graphic dwg: svg drawing object
        :param int layer_id: The layer id of the object
        :param int size: The size of the pattern
        :param int stroke: The stroke of the pattern
        
        Draws a bounding box using the values given by :code:`get_bounding_box`
        for each record
        """
        layer = self.get_layer_by_id(layer_id)
        
        keepout_pattern = graphic.defs.add(graphic.pattern(id="keepout_pattern", patternUnits="userSpaceOnUse", size=(size, size)))
        keepout_pattern.add(graphic.line(start=(0, 0), end=(size, size), stroke=layer.color.to_hex(), stroke_width=stroke))
        keepout_pattern.add(graphic.line(start=(0, size), end=(size, 0), stroke=layer.color.to_hex(), stroke_width=stroke))

        return "url(#keepout_pattern)"