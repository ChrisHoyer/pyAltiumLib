from pyaltiumlib.pcblib.records.base import GenericPCBRecord
from pyaltiumlib.datatypes import BinaryReader, ParameterCollection


# Configure logging
import logging
logger = logging.getLogger(__name__)

class PcbComponentBody(GenericPCBRecord):
    """
    Implementation of a pcb record
    See also :ref:`PCBPrimitive12` details on this PCB records. This record can be drawn.

    :param class parent: Parent symbol object
    :param Dict data: Dictionary containing raw record data
    """
    def __init__(self, parent, stream):

        super().__init__(parent)

        self.parameter = ParameterCollection()
        self.vertices = []

        block = BinaryReader.from_stream( stream )

        if block.has_content():
            # framed like a region: common header, 5 reserved bytes, parameters, outline
            try:
                self.read_common(block.read(13))
                block.read(5)
                self.parameter = ParameterCollection(block.read_string_block(size_string=4))
                self.num_vertices = block.read_int32()
                self.vertices = [block.read_bin_coord(double=True) for i in range(self.num_vertices)]
            except Exception as e:
                logger.error(f"Failed to parse PCB record: {str(e)}")

            # the 1-byte layer can't name Mech 17-32; V7_LAYER=MECHANICAL{N} can
            value = (self.parameter.get("v7_layer", "") or "").strip()
            if value.upper().startswith('MECHANICAL'):
                try:
                    n = int(value[10:])
                    # Mech 1-16 → layer IDs 57-72 (56+N); Mech 17-32 → IDs 83-98 (66+N)
                    self.layer = (56 + n) if n <= 16 else (66 + n)
                except ValueError:
                    logger.debug(f"PcbComponentBody: could not parse layer from V7_LAYER={value}")


