from pyaltiumlib.pcblib.records.base import GenericPCBRecord
from pyaltiumlib.datatypes import BinaryReader, Coordinate, CoordinatePoint
from pyaltiumlib.datatypes import PCBPadShape, PCBHoleShape

from typing import Tuple
import struct

# Configure logging
import logging
logger = logging.getLogger(__name__)

class PcbVia(GenericPCBRecord):
    """
    Implementation of a pcb record
    See also :ref:`PCBPrimitive03` details on this PCB records. This record can be drawn.
    
    :param class parent: Parent symbol object 
    :param Dict data: Dictionary containing raw record data
    """
    
    def __init__(self, parent, stream):
        
        super().__init__(parent)        
        
        try:
    
            block = BinaryReader.from_stream( stream )
    
            # Read Block 
            if block.has_content():
                
                self.read_common( block.read(13) )
                
                self.location = block.read_bin_coord()
                self.diameter = Coordinate.parse_bin(block.read(4))
                self.hole_size = Coordinate.parse_bin(block.read(4))
                self.layer_from = block.read_byte()
                self.layer_to = block.read_byte()

                # fixed layout, see PCBPrimitive03; fields missing in older files stay None
                data = block.data
                self.plane_connect_style = self._unpack_at(data, 31, "B")  # unverified offset
                self.thermalreleifairgapwidth = self._unpack_at(data, 32, "<i")  # raw units
                self.thermalreliefconductors = self._unpack_at(data, 36, "B")
                self.relief_conductor_width = self._coord_at(data, 38)
                self.power_plane_relief_expansion = self._coord_at(data, 42)
                self.power_plane_clearance = self._coord_at(data, 46)
                self.expansion_paste_mask = self._coord_at(data, 50)
                self.expansion_solder_mask = self._coord_at(data, 54)
                self.expansion_manual_solder_mask = self._unpack_at(data, 66, "B")
                self.diameter_stack_mode = self._unpack_at(data, 74, "B")
                self.diameter_layer = ([struct.unpack_from("<i", data, 75 + 4 * i)[0] for i in range(32)]
                                       if len(data) >= 75 + 4 * 32 else [])
                self.expansion_solder_mask_back = self._coord_at(data, 242)
                self.solder_mask_from_hole_edge = bool(self._unpack_at(data, 258, "B", 0))
                # raw units; 0x7FFFFFFF = not set
                self.hole_positive_tolerance = self._unpack_at(data, 291, "<i")
                self.hole_negative_tolerance = self._unpack_at(data, 295, "<i")
                self.drill_layer_pair_type = self._unpack_at(data, 312, "B")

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
        
        size_x = size_y = self._mask_diameter(self.expansion_solder_mask)

        return [ CoordinatePoint(self.location.x - size_x / 2, self.location.y - size_y / 2),
                 CoordinatePoint(self.location.x + size_x / 2, self.location.y + size_y / 2) ]

    
    def draw_svg(self, dwg, offset, zoom) -> None:
        """
        Draw pcb record using svgwrite.
        
        :param graphic dwg: svg drawing object
        :param CoordinatePoint offset: Move drawing by the given offset as :ref:`DataTypeCoordinatePoint`
        :param float zoom: Scaling Factor for all elements
        """
                        
        # Draw Pads
        if not self.tenting_top:
            self._draw_svg_pad_element(dwg, offset, zoom,  37, 1, self._mask_diameter(self.expansion_solder_mask))
        self._draw_svg_pad_element(dwg, offset, zoom, 1)

        if not self.tenting_bottom:
            # the back side has its own expansion; older files only have the front one
            back = self.expansion_solder_mask_back
            self._draw_svg_pad_element(dwg, offset, zoom, 38, 32,
                                       self._mask_diameter(self.expansion_solder_mask if back is None else back))
        self._draw_svg_pad_element(dwg, offset, zoom, 32)

        # Draw hole
        if self.hole_size > 0:
            self._draw_svg_hole(dwg, offset, zoom, 81)

    def _mask_diameter(self, expansion):
        """
        Diameter of the solder mask opening: manual expansion is per side,
        otherwise 4 mil per side are assumed (the rule value is not stored in the library).
        """
        if self.expansion_manual_solder_mask == 2 and expansion is not None:
            return self.diameter + expansion * 2
        return self.diameter + 8

# =============================================================================
#     Pad and Via Drawing related
# =============================================================================

    def _draw_svg_hole(self, dwg, offset, zoom, layer_id):
        """
        Subfunction to draw holes
        """   
        
        center = (self.location.copy() * zoom) + offset
        size = CoordinatePoint(self.hole_size, self.hole_size) * zoom
        start = center - size/2
        
        layer = self.get_layer_by_id(layer_id)
        
        path = self.get_svg_rounded_rect_path(start, size, layer_id)
        drawing_primitive = dwg.path(d=path,
                                     fill=layer.color.to_hex())
        
        self.Footprint._graphic_layers[layer_id].add( drawing_primitive )
                      
        
    def _draw_svg_pad_element(self, dwg, offset, zoom, plot_layer, ref_layer=None, diameter=None):
        """
        Subfunction to draw pads; `diameter` defaults to the via diameter
        """
        ref_layer = plot_layer if ref_layer == None else ref_layer
        diameter = self.diameter if diameter is None else diameter

        center = (self.location.copy() * zoom) + offset
        size = CoordinatePoint(diameter, diameter) * zoom
        start = center - size/2
        
        # Get the layer color
        layer = self.get_layer_by_id(plot_layer)
                 
        path = self.get_svg_rounded_rect_path(start, size, plot_layer, 100 )
        drawing_primitive = dwg.path(d=path,
                                     fill=layer.color.to_hex() )
            
        self.Footprint._graphic_layers[plot_layer].add( drawing_primitive )