""" Telemetry XML """
from mwXMLObject import XMLObject

class TelemetryCommand(XMLObject):
    root = 'TelemetryCommand'

    elements = ['Command', 'Data']

