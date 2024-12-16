from lxml import etree
import os

def validateDTD(filenameDTD, filenameXML):
    dtd = etree.DTD(filenameDTD)
    root = etree.XML(filenameXML)
    if dtd.validate(root):
        # Validation passed
        return True
    else:
        return dtd.error_log.filter_from_errors()[0]

def validateXSD(filenameXSD, filenameXML):
    xmlschema_doc = etree.parse(filenameXSD)
    xmlschema = etree.XMLSchema(xmlschema_doc)
    doc = etree.parse(filenameXML)
    if xmlschema.validate(doc):
        # Validation passed
        return True
    else:
        return xmlschema.error_log.filter_from_errors()[0]

print validateXSD(os.path.join(r"X:\perforce\dev\api\files", "swml-eqd-main-4-6.xsd"), r"M:\MarkitWire_QTP\TradeData\SWML\ESO\9999.0\9.2\SWROBOT08bankAdapi1_FEBBE80CBA9E11E19997005056AA004568CA7D8F09CC44EFA95C600C0BA4401C.xml.swml.xml")
