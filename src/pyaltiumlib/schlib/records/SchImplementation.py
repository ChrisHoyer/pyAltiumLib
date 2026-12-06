from pyaltiumlib.schlib.records.base import GenericSchRecord

# Set up logging
import logging
logger = logging.getLogger(__name__)

class SchImplementation(GenericSchRecord):
    """
    Implementation of a schematic record (record 45).
    Links the symbol to a model, e.g. a footprint (`PCBLIB`), a simulation
    model (`SIM`) or a 3D model (`PCB3DLIB`). This record is not drawn.

    :param Dict data: Dictionary containing raw record data
    :param class parent: Parent symbol object
    """

    def __init__(self, data, parent):
        super().__init__(data, parent)

        if self.record != 45:
            logger.warning(f"Error in mapping between record objects and record id! - incorrect id {self.record}")

        self.model_name = self.rawdata.get("modelname", "")
        self.model_type = self.rawdata.get("modeltype", "")
        self.description = self.rawdata.get("description", "")
        self.is_current = self.rawdata.get_bool("iscurrent")
