from pyaltiumlib.base import GenericLibFile
from pyaltiumlib.schlib.lib import SchLib
from pyaltiumlib.pcblib.lib import PcbLib

import io
import os
import zlib
import olefile

# Set up logging
import logging
logger = logging.getLogger(__name__)

class IntLib(GenericLibFile):
    """
    Integrated library class for handling Altium Designer integrated library files.
    An integrated library bundles compressed schematic and PCB libraries. During
    initialization all embedded libraries are unpacked and read.

    :param string filepath: The path to the .IntLib library file
    :param io.BytesIO oleobj: A file-like object containing the altium library file binary stream

    :raises ValueError: If an embedded library can not be unpacked or read
    """

    def __init__(self, filepath, oleobj):
        super().__init__(filepath, oleobj)

        self.LibType = "Integrated"

        self.SchLibs = []
        """
        `List[SchLib]` of the schematic libraries embedded in the file.
        """

        self.PcbLibs = []
        """
        `List[PcbLib]` of the PCB libraries embedded in the file.
        """
        # Parts (from GenericLibFile) holds all symbols first, then all footprints

        try:
            self._ReadIntegratedLibrary()
        finally:
            self.OleObj.close()

        self.Parts = [part for lib in self.SchLibs + self.PcbLibs for part in lib.Parts]
        self.ComponentCount = len(self.Parts)
        logger.info(f"Reading and extracting of '{self.FileName}' done.")

# =============================================================================
#     Internal content reading related functions
# =============================================================================

    def _ReadIntegratedLibrary(self):
        for entry in self.OleObj.listdir():
            name = entry[-1].lower()
            if name.endswith(".schlib"):
                lib_class, target = SchLib, self.SchLibs
            elif name.endswith(".pcblib"):
                lib_class, target = PcbLib, self.PcbLibs
            else:
                continue

            stream_name = "/".join(entry)
            logger.debug(f"Unpacking '{stream_name}' from '{self.FileName}'.")

            # each stream is one marker byte (0x02) followed by zlib data
            try:
                data = zlib.decompress(self.OleObj.openstream(entry).read()[1:])
            except zlib.error as e:
                logger.error(f"Failed to unpack '{stream_name}' in '{self.FilePath}': {e}")
                raise ValueError(f"Failed to unpack '{stream_name}' in '{self.FilePath}': {e}")

            target.append(lib_class(os.path.join(self.FilePath, *entry),
                                    olefile.OleFileIO(io.BytesIO(data))))
