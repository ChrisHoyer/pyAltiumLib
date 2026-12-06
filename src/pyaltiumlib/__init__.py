"""
pyAltiumLib is a reader and renderer for Altium Library files
implemented in Python.
"""

AUTHOR_NAME = 'Chris Hoyer'
AUTHOR_EMAIL = 'info@chrishoyer.de'
CYEAR = '2024-2026'

__version__ = "0.8.0"
__author__ = "Chris Hoyer <info@chrishoyer.de>"

import os
import olefile
from typing import Union
from pyaltiumlib.schlib.lib import SchLib
from pyaltiumlib.pcblib.lib import PcbLib
from pyaltiumlib.intlib.lib import IntLib

# Set up logging
import logging
logger = logging.getLogger(__name__)

def read(filepath: str, libfile_obj = None) -> Union[SchLib, PcbLib, IntLib]:
    """
    Reads an Altium library file and returns the corresponding library object.

    This method determines whether the given file is a schematic library (`.SchLib`),
    a PCB library (`.PcbLib`) or an integrated library (`.IntLib`) and returns the
    appropriate class instance.

    :param filepath: The path to the Altium library file.
    :type filepath: str

    :param libfile_obj: An optional binary stream (BytesIO) of the Altium library file.
                        Used when the file is read from memory instead of disk.
    :type libfile_obj: BytesIO
    
    :return: An instance of :class:`SchLib`, :class:`PcbLib` or :class:`IntLib`,
             depending on the file type.
    :rtype: :class:`pyaltiumlib.schlib.lib.SchLib`, :class:`pyaltiumlib.pcblib.lib.PcbLib`
            or :class:`pyaltiumlib.intlib.lib.IntLib`

    :raises FileNotFoundError: If the specified file does not exist.
    :raises ValueError: If the file type is not recognized as `.SchLib`, `.PcbLib` or `.IntLib`.
    """
    
    # Read from file path if no binary stream is provided
    if libfile_obj is None:
        if not os.path.isfile(filepath):
            logger.error(f"File not found: {filepath}")
            raise FileNotFoundError(f"File not found: {filepath}")
        
        if not olefile.isOleFile(filepath):
            logger.error(f"Unsupported file format: {filepath}")
            raise ValueError(f"Unsupported file format: {filepath}")

        libfile_ole = olefile.OleFileIO(filepath)

    # Read from an in-memory BytesIO object
    else:
        if not olefile.isOleFile(libfile_obj):
            logger.error(f"Unsupported file format in memory for: {filepath}")
            raise ValueError(f"Unsupported file format in memory for: {filepath}")

        libfile_ole = olefile.OleFileIO(libfile_obj)

    # Determine file type and return the appropriate library object
    if filepath.lower().endswith('.schlib'):
        return SchLib(filepath, libfile_ole)
    
    elif filepath.lower().endswith('.pcblib'):
        return PcbLib(filepath, libfile_ole)

    elif filepath.lower().endswith('.intlib'):
        return IntLib(filepath, libfile_ole)

    else:
        logger.error(f"Invalid file type: {filepath}")
        raise ValueError(f"Unsupported file format: {filepath}")
