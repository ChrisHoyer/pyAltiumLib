from pyaltiumlib.schlib.records.base import GenericSchRecord

# Set up logging
import logging
logger = logging.getLogger(__name__)

class SchImplementationParameterList(GenericSchRecord):
    """
    Implementation of a schematic record (record 48).
    Container for the model parameters of an implementation (record 45);
    ``owner_index`` points to that implementation. This record is not drawn.

    :param Dict data: Dictionary containing raw record data
    :param class parent: Parent symbol object
    """

    def __init__(self, data, parent):
        super().__init__(data, parent)

        if self.record != 48:
            logger.warning(f"Error in mapping between record objects and record id! - incorrect id {self.record}")
