from pyaltiumlib.datatypes import ParameterColor
from pyaltiumlib.datatypes.coordinate import Coordinate, CoordinatePoint
from pyaltiumlib.svgrecord import SvgRecordMixin

from typing import Dict, Any

# Configure logging
import logging
logger = logging.getLogger(__name__)

class GenericSchRecord(SvgRecordMixin):
    """
    Base class for all schematic records in altium library. 
    See also :ref:`SchRecord` and :ref:`SchCommonParameter` for more
    details on schematic records.
    
    :param Dict data: Dictionary containing raw record data
    :param class parent: Parent symbol object    
    """

    def __init__(self, data: Dict[str, Any], parent: [Any] = None):
        self.Symbol = parent
        self.rawdata = data
        self.is_drawable = False

        # Parse record metadata
        self.record = int(self.rawdata.get('record', 0))
        self.is_not_accessible = self.rawdata.get_bool('isnotaccesible', False)  # Altium's spelling
        self.graphically_locked = self.rawdata.get_bool('graphicallylocked', False)
        
        # Parse ownership information
        self.owner_index = int(self.rawdata.get('ownerindex', 0))
        # part of a multi-part symbol (1-based); -1 = common to every part
        self.owner_part_id = int(self.rawdata.get('ownerpartid', -1))
        self.owner_part_display_mode = int(self.rawdata.get('ownerpartdisplaymode', 0))
        self.unique_id = self.rawdata.get('uniqueid', '')

        # Parse location and colors
        self.location = CoordinatePoint(
            Coordinate.parse_dpx("location.x", self.rawdata),
            Coordinate.parse_dpx("location.y", self.rawdata, scale=-1.0)
        )
        self.color = ParameterColor(self.rawdata.get('color', 0))
        self.areacolor = ParameterColor(self.rawdata.get('areacolor', 0))

        # Default spacing values
        self.spacing_label_name = 4.0
        self.spacing_label_designator = 1.0

    def __repr__(self) -> str:
        """
        :return: A string representation of the record object
        :rtype: str
        """
        return f"{self.__class__.__name__}"

    def get_svg_stroke_dasharray(self) -> str:
        """
        This function returns the svg attribute :code:`stroke-dasharray` for the given
        linestyle.
        
        For more information on how `stroke-dasharray` works, visit the 
        `MDN Web Docs for stroke-dasharray <https://developer.mozilla.org/de/docs/Web/SVG/Attribute/stroke-dasharray>`_.

        :return: corresponding svg attribute :code:`stroke-dasharray`
        :rtype: str
        """
        if not hasattr(self, 'linestyle') and not hasattr(self, 'linestyle_ext'):
            logger.error("Object must have either 'linestyle' or 'linestyle_ext' attribute")

        # Determine line style
        style_value = getattr(self, 'linestyle', getattr(self, 'linestyle_ext')).to_int()
        
        if style_value == 1:  # Dotted
            return "4,10"
        elif style_value == 2:  # Dashed
            return "1,10"
        elif style_value == 3:  # Dash-dotted
            return "1,10,4,10"
        else:  # Solid
            return "none"
           
