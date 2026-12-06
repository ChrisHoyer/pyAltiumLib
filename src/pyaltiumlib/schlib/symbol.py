from pyaltiumlib.libcomponent import LibComponent
from pyaltiumlib.datatypes import ParameterCollection, SchematicPin
from pyaltiumlib.schlib.records import *

from typing import Dict

# Set up logging
import logging
logger = logging.getLogger(__name__)

class SchLibSymbol(LibComponent):
    """
    Symbol class represent a schematic symbol in an Altium Schematic Library.    
    During initialization the library file will be read.
    
    :param class parent: reference to library file :class:`pyaltiumlib.schlib.lib.SchLib`
    :param string name: name of the component
    :param string optional description: description of the component
    :param int optional partcount: number of parts in the symbol

    :raises ValueError: If record id is not valid
    :raises ValueError: If component data can not be read
    """
    
    def __init__(self, parent, name: str, description: str = "", partcount: int = 0):
        super().__init__(parent, name, description)
        
        self.PartCount = int(partcount) - 1 if partcount else 0
        """
        `int` number of sub parts within one symbol
        """

        self.Designator = ""
        """
        `str` designator of symbol
        """

        self.Parameter = {}
        """
        `Dict[str]` of parameters of the symbol
        """

        self.Models = []
        """
        `List[Dict]` of models linked to the symbol, e.g.
        ``{"name": "SOIC8", "type": "PCBLIB", "description": "", "current": True}``.
        Type `PCBLIB` is a footprint, `SIM` a simulation model, `PCB3DLIB` a 3D model.
        """

        self._ReadSymbolData()
               
   
    def read_meta(self) -> Dict:
        """
        Converts general properties to a dictionary.

        :return: A dict representation of the object
        :rtype: Dict
        """
        public_attributes = {
            key: value if isinstance(value, str) else str(value)
            for key, value in self.__dict__.items()
            if not key.startswith("_")
            }
        return public_attributes 
                
# =============================================================================
#     Internal content reading related functions
# =============================================================================   
 
# TODO: Read PinFrac
# TODO: Read PinSymbolLineWidth
# TODO: Read PinWideText
# TODO: Read PinTextData
 
        
    def _CreateRecord(self, record: ParameterCollection) -> None:
        """
        Create a record based on its type.
        """  
        RecordId = record.get_record()
        if RecordId is None:
            logger.error(f"In {self.Name} - one entries has no 'recordid'!")
                
        record_map = {
            1: SchComponent,
            2: SchPin,
            4: SchLabel,
            5: SchBezier,
            6: SchPolyline,
            7: SchPolygon,
            8: SchEllipse,
            10: SchRoundRectangle,
            11: SchEllipticalArc,
            12: SchArc,
            13: SchLine,
            14: SchRectangle,
            34: SchDesignator,
            41: SchParameter,
            44: SchImplementationList,
            45: SchImplementation,
            46: SchMapDefinerList,
            48: SchImplementationParameterList,
        }

        try:
            record_id = int(RecordId)
            
            if record_id in record_map:
                self.Records.append(record_map[record_id](record, self))
            else:
                logger.warning(f"Found unsupported RecordID={record_id} in '{self.Name}'.")
                
            # extract details of symbol to higher level (designator, parameters, etc)
            if record_id == 34:
                self.Designator = self.Records[-1].text

            if record_id == 41:
                self.Parameter[self.Records[-1].name] = self.Records[-1].text
                
            if record_id == 45:
                model = self.Records[-1]
                self.Models.append({"name": model.model_name, "type": model.model_type,
                                    "description": model.description, "current": model.is_current})
                
        except Exception as e:
            logger.error(f"Error during record parsing in '{self.Name}. Exception: {e}")

        
    def _ReadSymbolData(self) -> None:
        """
        Read the symbol data from the library file.
        """
        try:
            olestream = self.LibFile._OpenStream(self.Name,  "data")
                
            StreamOnGoing = True
            while StreamOnGoing: 
                
                # one u32: low 24 bits = length, high byte = type (0 text, 1 binary pin)
                header = int.from_bytes( olestream.read(4), "little" )
                RecordLength = header & 0xFFFFFF
                RecordType = header >> 24
    
                if RecordLength == 0:
                    StreamOnGoing = False
                    break
                
                if RecordType == 0:
                    Record = ParameterCollection( olestream.read(RecordLength) )
                
                elif RecordType == 1:
                    Record = SchematicPin( olestream.read(RecordLength) )
    
                else:
                    logger.warning(f"Found unsupported RecordType={RecordType} in '{self.Name}'.")
                    break
                    
                if Record:
                    self._CreateRecord( Record )
                
        except Exception as e:
            logger.error(f"Failed to read data of '{self.Name}'. Exception: {e}")
                

                

        
                
        
                   
                
        
            
