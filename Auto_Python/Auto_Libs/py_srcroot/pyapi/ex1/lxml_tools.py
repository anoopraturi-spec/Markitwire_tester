from lxml import etree
from lxml import objectify


def cleanXML(xml):
    objectify.deannotate(xml)
    etree.cleanup_namespaces(xml)
    return xml


def xml2str(xml):
    s = etree.tostring(cleanXML(xml), pretty_print=True)
    return s
