import logging
import os


def loggingLevel():
    """Translated from the setting of SW_PYAPI_VERBOSE to standard
    logging levels"""

    pyapiVerbose = os.getenv('SW_PYAPI_VERBOSE')

    levels = {"CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG"}

    if pyapiVerbose in levels:
        return pyapiVerbose
    if pyapiVerbose is None:
        return "CRITICAL"
    return "DEBUG"


logging.basicConfig(level=loggingLevel())
