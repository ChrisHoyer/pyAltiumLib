from pyaltiumlib.datatypes.coordinate import Coordinate, CoordinatePoint

from typing import List, Any, Dict

# Set up logging
import logging
logger = logging.getLogger(__name__)

class LibComponent:
    """
    Base class represent a basic component Altium Designer library files.

    This class provides fundamental functionality for reading and illustrating
    Altium Designer components
    
    :param class parent: reference to library file :class:`pyaltiumlib.schlib.lib.SchLib` or :class:`pyaltiumlib.pcblib.lib.PcbLib`
    :param string name: name of the component
    :param string description: description of the component
    """
    
    def __init__(self, parent, name: str, description: str):        
        self.LibFile = parent
        """
        `class` that references to library file
        """
        
        self.Name = name
        """
        `string` that contains the name of the component
        """        
        
        self.Description = description  
        """
        `string` that contains the description of the component
        """
                
        self.Records = []
        """
        `List[any]` is a collection of records in their specific class 
        contained in the library.
        """ 
        
        self._graphic_layers = {}
        
        logger.debug(f"Reading Component '{self.Name}' from '{self.LibFile.FileName}'.")
       

    def __repr__(self) -> str:
        """
        Converts name and descirption to a string.

        :return: A string representation of the object
        :rtype: str
        """
        return str( self.read_meta() )
   
    def read_meta(self) -> Dict:
        """
        Converts name and descirption to a dictionary.

        :return: A dict representation of the object
        :rtype: Dict
        """
        component_data = {
           "Name": self.Name,
           "Description": self.Description
           }
        return component_data 
       
      
    def draw_svg(self, graphic, size_x: float, size_y: float,
                 draw_bbox: bool = False, draw_designator: bool = False,
                 layer_kinds=None, part_id: int = None) -> None:
        """
        Draw all drawable and initialized records the component to an svg drawing.
        All records are autoscaled to fit the given drawing object size.

        :param svgwrite.Drawing graphic: the svgwrite drawing object
        :param float size_x: The width of the svgwrite drawing object
        :param float size_y: The height of the svgwrite drawing object
        :param bool optional draw_bbox: Draw bounding boxes

        :param bool optional draw_designator: Draw designator elements

        :param int optional part_id: For multi-part schematic symbols, draw only this part
            (1-based) plus the records common to every part (``owner_part_id == -1``).
            Default ``None`` draws all parts on top of each other. No effect on PCB footprints.

        Schematic records are grouped by sub-part into ``<g id="Part_A">``, ``<g id="Part_B">``, ...
        and ``<g id="Common">`` for records shared by every part, like the layer groups of PCB footprints.

        """

        supressed_elements = []
        if not draw_designator: supressed_elements.append("SchDesignator")

        
        validObj = []
        for obj in self.Records:
            if hasattr(obj, 'draw_svg') and callable(getattr(obj, 'draw_svg')):
                
                # The PCB .Designator string is a placeholder that Altium only resolves
                # once the part is placed on a board; treat it like SchDesignator.
                pcb_designator = type(obj).__name__ == "PcbString" and \
                    str(getattr(obj, "text", "")).strip().lower() == ".designator"
                if pcb_designator and not draw_designator:
                    continue

                if obj.is_drawable and not any(x in type(obj).__name__ for x in supressed_elements):
                    if part_id is not None and hasattr(obj, 'owner_part_id') and obj.owner_part_id not in (-1, part_id):
                        continue
                    validObj.append(obj)
                else:
                    logger.info(f"Object: {obj} has drawing function but is not marked as drawable.")

        # Get Bounding box
        offset, zoom = self._autoscale( validObj, size_x, size_y)
        
        # background color
        graphic.add(graphic.rect(insert=(0, 0),
                                 size=[size_x, size_y],
                                 fill=self.LibFile._BackgroundColor.to_hex()))
        
        # Add Drawing Layer
        self._graphic_layers = {}
        if hasattr(self, 'LibFile'):
            if hasattr(self.LibFile, 'Layers'):
                for x in sorted(self.LibFile.Layers, key=lambda obj: obj.drawing_order, reverse=True):
                    self._graphic_layers[x.id] = graphic.add(graphic.g(id=x.svg_layer))
                                
        if draw_bbox:
            for obj in validObj:
                    obj.draw_bounding_box( graphic, offset, zoom)
            
        # Build layer lookup for kind-based filtering
        layer_map = {}
        if hasattr(self, 'LibFile') and hasattr(self.LibFile, 'Layers'):
            layer_map = {l.id: l for l in self.LibFile.Layers}

        if layer_kinds is not None:
            from pyaltiumlib.datatypes import PCBLayerKind
            kind_values = set()
            for k in layer_kinds:
                if isinstance(k, str):
                    resolved = PCBLayerKind.from_name(k)
                    if resolved is not None:
                        kind_values.add(resolved.value)
                elif hasattr(k, 'value'):
                    kind_values.add(k.value)
                else:
                    kind_values.add(int(k))

        # Draw Primitives
        for obj in validObj:
            if layer_kinds is not None and hasattr(obj, 'layer'):
                lyr = layer_map.get(obj.layer)
                if lyr and lyr.layer_type != 0 and lyr.layer_type.value not in kind_values:
                    continue

            part = getattr(obj, 'owner_part_id', None)
            if part is None:
                obj.draw_svg( graphic, offset, zoom)
                continue

            # Schematic: one group per sub-part, keyed by owner_part_id like the PCB layer groups
            if part not in self._graphic_layers:
                name = "Common" if part < 1 else f"Part_{chr(64 + part) if part <= 26 else part}"
                self._graphic_layers[part] = graphic.add(graphic.g(id=name))
            # records add to the drawing root; move what this one added into its part group
            start = len(graphic.elements)
            obj.draw_svg( graphic, offset, zoom)
            for element in graphic.elements[start:]:
                self._graphic_layers[part].add(element)
            del graphic.elements[start:]
          


    def _autoscale(self, elements: List[Any], target_width: float, target_height: float, margin: float = 10.0) -> tuple:
        """
        Adjust the coordinates of elements to fit within the target dimensions using zoom.
        """

        min_point = CoordinatePoint(Coordinate(float("inf")), Coordinate(float("inf")))
        max_point = CoordinatePoint(Coordinate(float("-inf")), Coordinate(float("-inf")))
        
        for element in elements:
            bbox = element.get_bounding_box()
            if bbox is None:
                continue

            point1 = bbox[0]
            point2 = bbox[1]
            
            min_x = min(point1.x, point2.x)
            max_x = max(point1.x, point2.x)
            min_y = min(point1.y, point2.y)
            max_y = max(point1.y, point2.y)
            
            min_point.x = min(min_point.x, min_x)
            min_point.y = min(min_point.y, min_y)
            max_point.x = max(max_point.x, max_x)
            max_point.y = max(max_point.y, max_y)
        
        bbox_width = float(max_point.x - min_point.x) + margin * 2
        bbox_height = float(max_point.y - min_point.y) + margin * 2
                
        bbox_width = max(margin, bbox_width)
        bbox_height = max(margin, bbox_height) 
        
        zoom = min(target_width / bbox_width, target_height / bbox_height)
        
        offset_x = (target_width - bbox_width * zoom) / 2 - float(min_point.x) * zoom
        offset_y = (target_height - bbox_height * zoom) / 2 - float(min_point.y) * zoom
    
        offset_x += margin * zoom
        offset_y += margin * zoom
                
        return CoordinatePoint(Coordinate(offset_x), Coordinate(offset_y)), zoom

    
  
        