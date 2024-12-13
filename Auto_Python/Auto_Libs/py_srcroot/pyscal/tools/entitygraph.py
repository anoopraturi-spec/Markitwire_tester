#! /usr/bin/env python

"""Report on aspects of an entity graph - missing, excess, bad attribute references, unreachable functions etc.

Has a dependency on networkx: http://networkx.lanl.gov
"""

import networkx as nx

import pyscal
import _pyscal

def LoadEntity(name):
    global entity
    entity = pyscal.Entity(name)
    return entity

def parseDeps(deps):
    """Pull out the dependencies from the dependent on property.

    Should really use pdf_datatype to do this...
    """

    def unstar(str):
        if str.startswith('*'):
            return str[1:]
        else:
            return str

    if not deps:
        return []
    else:
        return [ unstar(attr.strip()) for attr in deps.split(';') ]

import re

removeQuotedCurlies = re.compile('"{"|"}"')
removeLinks = re.compile('\.{[^}]*}')
removeSillyCurlyLink = re.compile('link{[^}]*}')
findAllAttributes = re.compile('{[^}]*}')
def getAttributes(exp):
    """Temporary function for finding the attributes in an expression. Exclude links.

    Really we want to use the expression parsing in pdf_lib (esp. PDF::Expression::GetReferencedAttributes(env)) for this.
    """
    exp = removeQuotedCurlies.sub('', exp)
    exp = removeLinks.sub('', exp)
    exp = removeSillyCurlyLink.sub('', exp)
    attrs = set(findAllAttributes.findall(exp))
    return [ attr[1:-1] for attr in attrs ]

def sep(xs):
    """Convert a list into a semi-colon separated string."""

    ys = [str(x) for x in xs]
    return ';'.join(ys)

functionRegExp = re.compile('[a-zA-Z]\w*\(')

# following should also be temporary - use function factory to
# work out if functions exist
pdfFunctions = set([

    # declared in two places ...
    'SetPrimeBroker',

    # from dl_pdfunctions.cpp
    'SpotDate', 'SpotDate52',

    'resize', 'append',

    'DefaultValue', 'IsNull', 'Pow',

    'AdjustCentres', 'AdjustCurrency', 'AllocateGuid', 'ApplicableField',
    'ApplicationID', 'Ascii', 'BusinessDayDiff',
    'CheckRules', 'Chr', 'ClientType','Copy',
    'Date', 'DayDiff', 'Days', 'DefaultBook', 'DefaultBookMC',
    'Duration', 'Evaluate', 'FormatDate','FormatDuration', 'FormatNumber',
    'FormatPercentage', 'FormatBasisPoint', 'FieldContains', 'FieldCount',
    'FieldElement', 'FindPrevious', 'FindMinor', 'GetEnv', 'GetEnvNum',
    'GetEnvBool', 'HaveField', 'HaveFieldOnside', 'HaveList', 'HolidayDates',
    'InitialContractState', 'IntroducingAgentText', 'InStr', 'IsBaseVersion',
    'IsEnabled', 'IsRelevant', 'IsDate', 'IsDuration', 'IsInteger', 'IsNRV',
    'IsNumber', 'IsUnilateralAmendment', 'IsPermittedLE', 'IsProvisioned',
    'Join', 'Len', 'ListContains', 'ListData', 'ListDefault', 'ListDescription',
    'ListIndex', 'ListItemAt', 'ListElement', 'ListParticipant', 'ListSize',
    'ListUnion', 'Dump', 'DumpLink', 'Log', 'Lower', 'Max', 'Min',
    'MasterConfirmationDate', 'MEVID', 'Month', 'MonthDiff', 'MonthName',
    'Months', 'New', 'Now', 'NowGMT', 'NowServerLocal',
    'ParentTemplate', 'ParseDate', 'ParseNumber', 'Participant', 'PermittedProducts',
    'ProductType', 'Round', 'Search', 'ServerFunction', 'SetEnv', 'Split',
    'SpotDays', 'StripWhitespace', 'SubString', 'Substitute', 'Today',
    'TrimWhiteSpace', 'TypeProperty', 'Upper', 'UserId', 'UserName', 'UserProperty',
    'UserTradeInputType', 'Validate', 'Weeks', 'Year', 'Years',

    'AddBusinessDays', 'AnyAreMonthEnd', 'DateAdd', 'DateDiff', 'LastBusinessDay',
    'LastBusinessDayForCcy', 'LastDay', 'NextIMMDate', 'ThirdWednesday',

    'IndexTenor1', 'IndexTenor2', 'LinearInterpolation',

    'CanTrade', 'CanTradeWhenNotInvolved', 'HaveDefaultBreakInfo', 'DefaultBreak',
    'DefaultBreakFirstTenor', 'DefaultBreakFrequency',  'DebugBreak',

    'OpenDialog', 'SaveAsDialog', 'ReadLine', 'Write', 'WriteLine', 'CloseStream',
    'Eof'

    'ClearGrid', 'ClosePopup', 'CreateModalPopup', 'CreateNewEntity',
    'MsgBox', 'PopEntity', 'PushEntity', 'Set', 'ShowPopup', 'UpdateAllDisplays'
    ])



def getFunctions(exp):
    """Temporary function for finding the attributes in an expression.

    Really we want to use pdf_lib (esp. PDF::EntityTypeFunction::GetReferencedAttributes(env)) for this.
    """
    matches = set(functionRegExp.findall(exp))

    # strip the trailing opening brace
    matches = [ m[:-1] for m in matches ]

    # exclude the various declarations
    matches = [
        m for m in matches if m not in [
            'link', 'money', 'numeric', 'rate'
            ]
        ]

    # exclude pdf functions
    matches = [ m for m in matches if m not in pdfFunctions ]

    # exclude the BC_ calls as we have avoided putting those in the graph
    matches = [ m for m in matches if not m.startswith('BC_') ]

    return matches

class EntityNode(object):

    def __init__(self, name, expression):

        self.name = name
        self.expression = expression
        self.attributes = getAttributes(expression)
        self.functions = getFunctions(expression)
        self.badAttributes = []
        self.badFunctions = []

    def isClean(self):

        return not self.badAttributes and not self.badFunctions

    def report(self):

        if self.badAttributes:
            print 'Bad attribute reference(s): ', sep(self.badAttributes)
        if self.badFunctions:
            print 'Bad function reference(s): ', sep(self.badFunctions)

class AttributeNode(EntityNode):

    def __init__(self, entity, attribute):

        self.deps = set(parseDeps(str(attribute.GetDependentOn())))
        self.missingRefs = {}
        self.excessRefs = set()

        EntityNode.__init__(self, attribute.GetName(), attribute.GetCalculationFunction().GetExpressionString())

    def __repr__(self):
        return 'Attribute: ' +  self.name

    def setRefs(self, refs):

        self.refs = set([ r.name for r in refs.keys() ])
        self.excessRefs = self.deps.difference(self.refs)

        # for missing refs store a witness path as well as a name
        missingRefNames = self.refs.difference(self.deps)
        missingRefs = {}
        for ref, witness in refs.iteritems():
            if ref.name in missingRefNames:
                missingRefs[ref.name] = [ n.name for n in witness ]

        self.missingRefs = missingRefs

    def isClean(self):
        return not self.missingRefs and not self.excessRefs and EntityNode.isClean(self)

    def report(self):

        if not self.isClean():
            print 'ERR-ATTR: ', self.name
            if self.missingRefs:
                for ref, witness in self.missingRefs.iteritems():
                    print 'Missing reference: ', ref
                    print '    witnessed by: ', sep(witness)
            if self.excessRefs:
                print 'Excess references: ', sep(self.excessRefs)

            EntityNode.report(self)

            print

class FunctionNode(EntityNode):

    def __init__(self, function):
        self.function = function
        expression = function.GetPropertyData().m_body.GetExpressionString()
        EntityNode.__init__(self, function.GetName(), expression)

        self.reachable = False

    def __repr__(self):
        return 'Function: ' +  self.name

    def isClean(self):
        return EntityNode.isClean(self)

    def report(self):

        if not self.isClean():
            print 'ERR-FUNCTION: ', self.name
            print 'Reachable: ', self.reachable
            EntityNode.report(self)

            print

class EntityGraph(object):

    def __init__(self, entityName, view = None, page = None, exclusive = False):

        self.name = entityName
        self.entity = pyscal.Entity(entityName)

        def goodFunction(function):
            name = function.GetName()
            return not name.startswith('API_') and not name.startswith('BC_')

        def initialise(attributes, functions):

            self.attributes = attributes

            self.attributeMap = dict((attr.name, attr) for attr in self.attributes)

            self.functions = functions

            self.functionMap = dict((f.name, f) for f in self.functions)

            self.nodes = self.attributes + self.functions

            self.foundLists = set()

        entityType = self.entity.entityType

        attrs = [ AttributeNode(self.entity, a) for a in entityType.Attributes ]

        fs = [ FunctionNode(f) for f in entityType.Functions if goodFunction(f) ]

        initialise(attrs, fs)

        self.buildDepthOneReferences()

        self.graph = self.buildGraph()

        if view or page:
            attributes, functions, graph = self.restrictToView(view, page, exclusive)
            initialise(attributes, functions)
            self.graph = graph

        self.findReferences()

        self.findUnreachableFunctions()

        self.findReachableBadAttributes()

    def restrictToView(self, view, page, exclusive):

        if not view:
            return

        view = self.entity.entityType.FindViewDef(view)

        if page and not exclusive:
            pages = [ view.FindPage(page) ]
        else:
            pages = view.Pages

        pageAttributes = {}
        pageNodes = {}
        for p in pages:
            attributes = set()
            for control in p.Controls:
                boundControl = _pyscal.ControlDefToBoundControlDef(control)
                if boundControl:
                    attribute = boundControl.GetAttributeName()
                    attributes.add(attribute.GetName())

            pageAttributes[p.GetName()] = attributes

        def createClosure(attributes):

            sub_nodes = set([ attr for attr in self.attributes if attr.name in attributes ])

            boundary = sub_nodes
            while boundary:
                boundary = set(nx.node_boundary(self.graph, boundary))
                boundary.difference_update(sub_nodes)
                sub_nodes.update(boundary)

            return sub_nodes

        if view and not page:
            pav = pageAttributes.values()
            attributes = pav and set.union(*pav) or set()
            sub_nodes = createClosure(attributes)
        elif view and page and not exclusive:
            attributes = pageAttributes[page]
            sub_nodes = createClosure(attributes)
        else:
            pageNodes = {}
            for name in pageAttributes:
                pageNodes[name] = createClosure(pageAttributes[name])

            sub_nodes = pageNodes[page]

            for name in pageNodes:
                if name != page:
                    sub_nodes.difference_update(pageNodes[name])

        graph = self.graph.subgraph(sub_nodes)
        attributes = [ attr for attr in self.attributes if attr in sub_nodes ]
        functions = [ f for f in self.functions if f in sub_nodes ]

        return attributes, functions, graph

    def findReachableBadAttributes(self):

        rba = [ set(attr.badAttributes) for attr in self.attributes ]
        reachableByAttrs = rba and set.union(*rba) or set()

        rbf = [  set(f.badAttributes) for f in self.functions if f.reachable ]
        reachableByFunctions = rbf and set.union(*rbf) or set()

        self.reachableBadAttributes = reachableByAttrs | reachableByFunctions

    def buildDepthOneReferences(self):
        """Referenced attributes are found by parsing. This is potentially error prone, so double-check that attributes referenced really are attributes.
        """

        for node in self.nodes:
            parsedAttributes = node.attributes
            goodAttributes = [
                attr for attr in parsedAttributes if attr in self.attributeMap
                ]
            badAttributes = [
                attr for attr in parsedAttributes if attr not in goodAttributes
                ]
            badAttributes = [
                attr for attr in badAttributes if not self.isList(attr)
                ]

            node.attributes = goodAttributes
            node.badAttributes = badAttributes

            parsedFunctions = node.functions
            goodFunctions = [
                f for f in parsedFunctions if f in self.functionMap
                ]
            badFunctions = [ f for f in parsedFunctions if f not in goodFunctions ]

            node.functions = goodFunctions
            node.badFunctions = badFunctions

    def buildGraph(self):

        graph = nx.DiGraph()

        # build full graph
        for source in self.nodes:
            graph.add_node(source)

            for funtarget in [ self.functionMap[t] for t in source.functions]:
                graph.add_edge(source, funtarget)

            for attrtarget in [ self.attributeMap[t] for t in source.attributes]:
                graph.add_edge(source, attrtarget)

        return graph

    def findReferences(self):
        """Find out what attributes are referenced by each attribute.

        An attribute A refences another attribute B if:
        (a) B is in A's calculation function or
        (b) there is a sequence of referenced functions from A ending in a reference to B.
        """

        attributeGraph = nx.DiGraph(self.graph)

        # now collapse functions - only leaves attribute dependencies
        for node in self.functions:

            for p in attributeGraph.predecessors(node):
                for s in attributeGraph.successors(node):
                    attributeGraph.add_edge(p, s)

            attributeGraph.remove_node(node)

        for attr in self.attributes:
            if attributeGraph.has_edge(attr, attr):
                attributeGraph.remove_edge(attr, attr)

            refs = {}
            for succ in attributeGraph.successors(attr):
                witness = nx.shortest_path(self.graph, attr, succ)
                refs[succ] = witness
            attr.setRefs(refs)
            attr.weight = len(nx.predecessor(attributeGraph, attr).keys())

        self.attributeGraph = attributeGraph

    def findUnreachableFunctions(self):

        reachables = set()
        for node in self.attributes:
            reachablefuns = set([
                    node for node in nx.predecessor(self.graph, node).keys() if isinstance(node, FunctionNode)])
            reachables.update(reachablefuns)

        funs = set(self.functions)
        unreachables = funs.difference(reachables)

        for f in funs:
            if f in unreachables:
                f.reachable = False
            else:
                f.reachable = True


    def isList(self, name):

        if name in self.foundLists:
            return True

        list = self.entity.entityType.FindList(name, True)
        if list:
            self.foundLists.add(name)
            return True
        else:
            return False

    def reportDetails(self):

        print 'Graph dependency check for: ', self.name
        print

        count = 0
        for node in self.nodes:
            node.report()
            if not node.isClean():
                count = count + 1
        print 'Number of bad nodes: ', count

    def reportSummary(self, view, page, exclusive):

        if view:
            print 'View: ', view
        if page and exclusive:
            print 'Page (exclusive): ', page
        elif page:
            print 'Page: ', page

        missingRefs = sum([
                len(attr.missingRefs) for attr in self.attributes])

        excessRefs = sum([
                len(attr.excessRefs) for attr in self.attributes])

        badRefs = sum([
                len(attr.badAttributes) + len(attr.badFunctions) for attr in self.nodes])

        unreachables = len([f for f in self.functions if not f.reachable])

        components = [
            n for n in nx.strongly_connected_components(self.attributeGraph) \
                if len(n) > 1
            ]
        numComponents = len(components)
        weight = sum([attr.weight for attr in self.attributes])

        print 'Entity type: ', self.name
        print 'Attributes (-a): ', len(self.attributes)
        print 'Functions (-f): ', len(self.functions)
        print 'Reachable undefined attributes (-u): ', len(self.reachableBadAttributes)
        print 'Missing dependencies: ', missingRefs
        print 'Excess dependencies: ', excessRefs
        print 'Dependencies on non-existent attributes: ', badRefs
        print 'Unreachable functions: ', unreachables
        print 'Strongly Connected Components (size > 1): ', numComponents
        print 'Num (depth 1) dependencies: ', sum(len(attr.refs) for attr in self.attributes)
        print 'Num (eventually reachable) dependencies: ', weight
        print

    def reportAttributes(self, parser, options, attributeNames):

        attributes = []

        for name in attributeNames:
            try:
                attributes.append(self.attributeMap[name])
            except KeyError:
                parser.error('Undefined Attribute: ' + name)

        for attr in attributes:
            if options.detail:
                attr.report()
            else:
                self.reportGraph(options.graph, attr)

    def reportAttributeNames(self):

        print 'Attribute Names: '
        print

        attrs = sorted(attr.name for attr in self.attributes)
        for attr in attrs:
            print attr
        print

    def reportFunctions(self):

        print 'Functions: '
        print
        funs = sorted(self.functions, key = lambda f: f.name)
        for f in funs:
            if f.reachable:
                print '%s (reachable)' % f.name
            else:
                print '%s (unreachable)' % f.name
        print

    def reportReachableUndefinedAttributes(self):

        print 'Undefined reachable attributes'
        print

        for attr in self.reachableBadAttributes:
            print attr

        print

    def reportGraph(self, graphType, attribute):

        if graphType == 'uses':
            g = self.graph
        elif graphType == 'usedby':
            g = self.graph.reverse()

        subgraph = g.subgraph(nx.predecessor(g, attribute).keys())
        subgraph.name = attribute.name
        a = nx.to_agraph(subgraph)

        import sys

        a.write(sys.stdout)

if __name__ == "__main__":

    from optparse import OptionParser

    usage = "usage: %prog [options] <entity> [ <attribute> ... ]"

    parser = OptionParser(usage)

    parser.add_option(
        '-d', '--detail',
        action = 'store_true',
        default = False,
        help = 'Give attribute level details')

    parser.add_option(
        '-a', '--attributes',
        action = 'store_true',
        default = False,
        help = 'print a list of attribute names')

    parser.add_option(
        '-f', '--functions',
        action = 'store_true',
        default = False,
        help = 'print a list of functions and whether they are reachable')

    parser.add_option(
        '-u', '--undefined',
        action = 'store_true',
        default = False,
        help = 'show attributes which are referenced by attributes or reachable functions but are undefined')

    parser.add_option(
        '-g', '--graph',
        default = 'uses',
        help = 'graph: uses or usedby [default: %default] - only relevant if attribute(s) supplied'
        )

    parser.add_option(
        '-v', '--view',
        type = 'string',
        help = 'restrict attribute and function graph to elements reachable from view')

    parser.add_option(
        '-p', '--page',
        type = 'string',
        help = 'restrict attribute and function graph to elements reachable from a page')

    parser.add_option(
        '-x', '--exclusive',
        action = 'store_true',
        help = 'only use when a page specified. Restricts the subgraph even further to be only attributes and functions used ONLY in the construction of that page')

    (options, args) = parser.parse_args()

    if not args:
        parser.error("You must specify an entity e.g. 'Single Currency Interest Rate Swap'")

    if options.graph not in ('uses', 'usedby'):
        parser.error('Bad argument for --graph')

    if options.exclusive and not options.page:
        parser.error('exclusive only makes sense if also setting a page')

    if options.page and not options.view:
        options.view = 'LFDT'

    attributes = args[1:]

    g = EntityGraph(args[0], view = options.view, page = options.page, exclusive = options.exclusive)

    if attributes:
        g.reportAttributes(parser, options, attributes)
    else:
        g.reportSummary(options.view, options.page, options.exclusive)

        if options.attributes:
            g.reportAttributeNames()
        if options.functions:
            g.reportFunctions()
        if options.undefined:
            g.reportReachableUndefinedAttributes()

        if options.detail:
            g.reportDetails()


