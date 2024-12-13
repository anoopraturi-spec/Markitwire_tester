from lxml import etree
import difflib


class XPathNamespaces(dict):
    def __init__(self, xml):
        xml = Parse(xml)
        nsmap = self._collect_nsmap(xml)
        for prefix, ns in nsmap:
            if (prefix is None and
                ('transparency' in ns or
                 'reporting' in ns or
                 'recordkeeping' in ns)):
                self['reporting'] = ns
            elif 'SDR_Header' in ns:
                self['sdrh'] = ns
            elif 'SDR_Body' in ns:
                self['sdrb'] = ns
            elif 'fpml' in ns and 'FpML' in ns:
                self['fpml'] = ns
            elif 'markitserv' in ns and 'PublishingXML' in ns:
                self['mwp'] = ns
            elif 'dtcc' in ns and 'PublishingXML' in ns:
                self['dtccp'] = ns
            elif prefix is not None:
                self[prefix] = ns
            # else: pass

    def _collect_nsmap(self, element):
        nsmap = []
        for child in element:
            nsmap += self._collect_nsmap(child)
        nsmap += element.nsmap.items()
        return nsmap


def _namespace_prefix_to_etree_notation(node_name, nsmap):
    if ':' in node_name:
        ns_prefix, node_name = node_name.split(':')
        if ns_prefix == 'fpml' and 'fpml' not in nsmap:
            # Possibly SWML 3.0 or earlier, which doesn't support namespaces.
            pass
        else:
            node_name = '{%s}%s' % (nsmap[ns_prefix], node_name)
    return node_name


def _lxmlCreateNode(xml, xpath):
    nsmap = XPathNamespaces(xml)
    try:
        xpath_to_parent, node_name = xpath.rsplit('/', 1)
        parent = GetNode(xml, xpath_to_parent)
    except ValueError:
        raise ValueError("Could not find parent node for %s" % xpath)
    node_name = _namespace_prefix_to_etree_notation(node_name, nsmap)
    node = parent.makeelement(node_name, nsmap=nsmap)
    parent.append(node)
    return node


class NodeDoesNotExist(ValueError):
    pass

class MultipleNodesReturned(ValueError):
    pass

def GetNode(xml, xpath_or_node_name):
    if '/' in xpath_or_node_name or ':' in xpath_or_node_name:
        xpath = xpath_or_node_name
    else:
        # assuming it's a node_name without namespace prefix
        xpath = 'descendant-or-self::fpml:%s' % xpath_or_node_name
    nodes = EvalXPath(xml, xpath)
    # different errors for >1 nodes and 0 nodes
    if len(nodes) > 1:
        raise MultipleNodesReturned("xpath %s returned %s nodes" % (xpath, len(nodes)))
    elif len(nodes) == 0:
        raise NodeDoesNotExist("xpath %s returned no node" % xpath)
    else:
        return nodes[0]


def RemoveNode(xml, xpath_or_node_name):
    xml = Parse(xml)
    node = GetNode(xml, xpath_or_node_name)
    node.getparent().remove(node)
    return xml


def ReplaceNode(xml, xpath_or_node_name, fragment):
    xml = Parse(xml)
    fragment = Parse(fragment)
    node = GetNode(xml, xpath_or_node_name)
    parent = node.getparent()
    parent.insert(parent.index(node), fragment)
    parent.remove(node)
    return xml


def HasNode(xml, xpath_or_node_name):
    try:
        node = GetNode(xml, xpath_or_node_name)
        return True
    except MultipleNodesReturned:
        return True
    except NodeDoesNotExist:
        return False


def _parse_and_fix_ns(xml, fragment):
    def fpml_ns(xml):
        return XPathNamespaces(xml).get('fpml', None)
    xml = Parse(xml)
    fragment = Parse(fragment)
    if fpml_ns(xml) != fpml_ns(fragment):
        fragment = Parse(CopyFpmlNamespace(xml, fragment))
    return xml, fragment


def ImportFragmentUnder(xml, xpath_or_node_name, fragment):
    xml, fragment = _parse_and_fix_ns(xml, fragment)
    node = GetNode(xml, xpath_or_node_name)
    node.append(fragment)
    return xml


def ImportFragmentBefore(xml, xpath_or_node_name, fragment):
    xml, fragment = _parse_and_fix_ns(xml, fragment)
    node = GetNode(xml, xpath_or_node_name)
    parent = node.getparent()
    parent.insert(parent.index(node), fragment)
    return xml


def ImportFragmentAfter(xml, xpath_or_node_name, fragment):
    xml, fragment = _parse_and_fix_ns(xml, fragment)
    node = GetNode(xml, xpath_or_node_name)
    parent = node.getparent()
    parent.insert(parent.index(node) + 1, fragment)
    return xml


def GetValue(xml, xpath_or_node_name, **kwargs):
    """ xpath_or_node_name:
            Either
                an xpath expression with namespace prefixes, that points to a node (as opposed to text(), attributes, etc.)
            or
                a node_name without namespace prefix, in which case it's converted to xpath expression .//fpml:node_name
            The node must exist and be unique in the document (or ValueError).
        default:
            NodeDoesNotExist if not set.
        Returns node.text """
    xml = Parse(xml)
    use_default = "default" in kwargs
    default = kwargs.get("default", "")
    try:
        node = GetNode(xml, xpath_or_node_name)
    except NodeDoesNotExist:
        if use_default:
            return default
        else:
            raise
    # return default if node.text is '' or None
    return node.text or default


def SetValue(xml, xpath_or_node_name, value):
    """ xpath_or_node_name: same as in GetValue(), but...
        if the node exists
            set node.text = value
        else
            xpath_or_node_name must be an xpath expression of the form xpath_to_parent/node_name (or ValueError)
            xpath_to_parent must point to an existing and unique node (or ValueError)
            create node under parent and set node.text = value

        Returns modified etree object. """
    xml = Parse(xml)
    try:
        node = GetNode(xml, xpath_or_node_name)
    except NodeDoesNotExist:
        node = _lxmlCreateNode(xml, xpath_or_node_name)
    node.text = unicode(value)
    return xml


def GetAttribute(xml, xpath_or_node_name, attr):
    xml = Parse(xml)
    node = GetNode(xml, xpath_or_node_name)
    return node.get(attr)


def SetAttribute(xml, xpath_or_node_name, attr, value):
    xml = Parse(xml)
    node = GetNode(xml, xpath_or_node_name)
    node.set(attr, value)
    return xml

def addNSPrefix(xpath):
    '''Add namespace prefix to each node in xpath
       e.g.
           count(//swapStream[@id="floatingLeg2"]//stubCalculationPeriodAmount//floatingRate/indexTenor[periodMultiplier=3 and period="M"])=1
       will return
           count(//fpml:swapStream[@id="floatingLeg2"]//fpml:stubCalculationPeriodAmount//fpml:floatingRate/fpml:indexTenor[fpml:periodMultiplier=3 and fpml:period="M"])=1

           //calculationAgentPartyReference/@href=//sellerPartyReference/@href
       will return
           //fpml:calculationAgentPartyReference/@href=//fpml:sellerPartyReference/@href
    '''
    paths = xpath.split('/')
    for i, name in enumerate(paths):
        # Don't add prefix to:
        # 1. the first item in the list which could be "count("
        # 2. a empty string which was "//"
        # 3. a function which was like, e.g. test()
        # 4. an attribute which was like, e.g. @href or attribute::href
        # Expand the list if there is new pattern
        if i and name:
            if '[' in name and ']' in name:
                # [tag1=3 and tag2<=5 or position()>2] -> [fpml:tag1=3 and fpml:tag2<=5 or position()>2]
                ob = name.index('[')
                cb = name.index(']')
                br_content = name[ob+1 : cb].split()
                for j, expr in enumerate(br_content):
                    br_content[j] = re.sub(r'^(\w+[!<>=]+"?\w+"?)$', r'fpml:\1', expr)
                paths[i] = 'fpml:' + name[:ob+1] + ' '.join(br_content) + name[cb:]
            elif '::' in name:
                # descendant::book -> descendant::fpml:book
                # child::node() -> unchanged
                # attribute::lang -> unchanged
                axisname, nodetest = name.split('::', 1)
                if axisname != 'attribute' and '()' not in nodetest:
                    path[i] = axisname + '::fpml:' + nodetest
            elif not '()' in name and not name.startswith('@'):
                paths[i] = 'fpml:' + name

    return '/'.join(paths)

def EvalXPath(xml, xpath):
    """Evaluate an xpath expression using the element as context node"""
    xml = Parse(xml)
    nss = XPathNamespaces(xml)
    if 'fpml:' in xpath and 'fpml' not in nss:
        # FIXME: Assuming this is a fpml 3.0 document, which doesn't
        # use namespaces. We should remove this check after we get rid
        # of 3.0.
        xpath = xpath.replace('fpml:', '')
#    print "EvalXPath():" , "nss: ", nss
    return xml.xpath(xpath, namespaces=nss)


def DiffXml(old, new, ignore_namespaces=False):
    """ Returns a string comparison of two xml documents in unidiff style. """
    def tostring(xml):
        xml = Parse(Print(xml), remove_blank_text=True)
        if ignore_namespaces:
            xml = StripNamespaces(xml)
        return Print(xml).splitlines()
    diff_lines = difflib.unified_diff(
            tostring(old), tostring(new),
            fromfile='<old>', tofile='<new>', lineterm='')
    return '\n'.join(diff_lines)



def StripNamespaces(xml):
    xml = Parse(xml)
    xslt = etree.XML("""\
<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:output method="xml" version="1.0" encoding="UTF-8" indent="yes"/>
    <xsl:template match="*">
      <!-- remove element prefix (if any) -->
      <xsl:element name="{local-name()}">
        <!-- process attributes -->
        <xsl:for-each select="@*">
          <!-- remove attribute prefix (if any) -->
          <xsl:attribute name="{local-name()}">
            <xsl:value-of select="."/>
          </xsl:attribute>
        </xsl:for-each>
        <xsl:apply-templates/>
      </xsl:element>
  </xsl:template>
</xsl:stylesheet>""")
    transform = etree.XSLT(xslt)
    return etree.tostring(transform(xml))


def CopyFpmlNamespace(source, target):
    source = Parse(source)
    target = Parse(target)
    fpml_ns = XPathNamespaces(source)['fpml']
    xslt = etree.XML("""\
<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:output method="xml" version="1.0" encoding="UTF-8" indent="yes"/>
    <xsl:template match="*">
      <!-- force element prefix -->
      <xsl:element name="{local-name()}"
                   namespace="%s">
        <xsl:for-each select="@*">
          <xsl:copy/>
        </xsl:for-each>
        <xsl:apply-templates/>
      </xsl:element>
  </xsl:template>
</xsl:stylesheet>""" % fpml_ns)
    transform = etree.XSLT(xslt)
    return etree.tostring(transform(target))


def Parse(xml, remove_blank_text=False):
    if etree.iselement(xml):
        return xml
    elif hasattr(xml, 'toxml'):
        xml = xml.toxml()
    elif hasattr(xml, 'encode'):
        xml = xml.encode('UTF-8')
    parser = etree.XMLParser(remove_blank_text=remove_blank_text)
    return etree.fromstring(xml, parser)


def Clone(xml):
    return Parse(Print(xml, pretty_print=False))


def Print(xml, pretty_print=True):
    """ Pretty-prints the xml into a string. """
    xml = Parse(xml, remove_blank_text=True)
    return etree.tostring(xml, pretty_print=pretty_print)


def SaveXml(xml, file_='debug.xml'):
    with open(file_, 'w') as f:
        f.write(Print(xml))


def disabled(func):
    # decorator for disabling a test
    def disabled_inner(*args, **kwargs):
        print("warning - Function %s disabled in %s:%s" %
              (func.func_name, func.__code__.co_filename,
               func.__code__.co_firstlineno))
    return disabled_inner



import sys, traceback

def print_exc_plus():
    """
    Print the usual traceback information, followed by a listing of all the
    local variables in each frame.
    """
    # http://code.activestate.com/recipes/52215-get-more-information-from-tracebacks/
    tb = sys.exc_info()[2]
    while 1:
        if not tb.tb_next:
            break
        tb = tb.tb_next
    stack = []
    f = tb.tb_frame
    while f:
        stack.append(f)
        f = f.f_back
    stack.reverse()
    traceback.print_exc()
    print "Locals by frame, innermost last"
    for frame in stack:
        print
        print "Frame %s in %s at line %s" % (frame.f_code.co_name,
                                             frame.f_code.co_filename,
                                             frame.f_lineno)
        for key, value in frame.f_locals.items():
            try:
                print "\t%20s = %s " % (key, value)
            except:
                #We have to be careful not to cause a new error in our error
                #printer! Calling str() on an unknown object could cause an
                #error we don't want.
                print "\t%20s = %s " % (key, "<ERROR WHILE PRINTING VALUE>")
