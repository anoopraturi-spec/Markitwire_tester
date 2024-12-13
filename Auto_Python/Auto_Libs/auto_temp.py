from pyapi.mwxml.mwXMLObject import XMLObject
from pyapi.mwxml.mwsharedxml import swReportingTRs

""" The Canada specification xml classes below are defined in mwsharedxml.py
    They exist here for the time being because AutoPython is using a specific version of pyapi which does not include
    Canada reporting code
"""
# CA Canada
class swCANReporting(XMLObject):
    elements = ['swReportPTC',
                'swReportCONF',
                'swPriorUTI',
                'swPriorUTINamespace',
                'swBlockUTI',
                'swBlockUTINamespace',
                ('swReportingTRs', swReportingTRs())]

class swPriorCANReporting(XMLObject):
    elements = ['swEventIdentifier',
                'swReportPTC',
                'swReportCONF',
                'swPriorUTI',
                'swPriorUTINamespace',
                'swBlockUTI',
                'swBlockUTINamespace',
                ('swReportingTRs', swReportingTRs())]

class swPBClientCANReporting(XMLObject):
    elements = ['swReportPTC',
                'swReportCONF',
                'swPriorUTI',
                'swPriorUTINamespace',
                'swBlockUTI',
                'swBlockUTINamespace',
                ('swReportingTRs', swReportingTRs())]
