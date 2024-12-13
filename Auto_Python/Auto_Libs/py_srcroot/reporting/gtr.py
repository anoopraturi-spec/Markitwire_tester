#!/usr/bin/env python

import csv
import os
import StringIO

from collections import OrderedDict

from lxml.etree import XML, XSLT
from lxml import objectify, etree

def ensure_dir(path):

    import os
    if not os.path.exists(path):
        os.makedirs(path)

def root_namespace(xml):

    return { 'fpml' : xml.xpath('/*')[0].nsmap[None] }

def onBehalfOfs(xml, ns):

    return xml.xpath('//fpml:onBehalfOf/fpml:partyReference/@href', namespaces = ns)

tracing = False
def trace(s):
    if tracing:
        print s

class Key(object):

    def __init__(self, xml, onBehalfOf, namespaces):

        def get_all(xml, path):
            return xml.xpath(path, namespaces = namespaces)

        def get(xml, path):
            return get_all(xml, path)[0]

        party = get(xml, '//fpml:party[@id = "{}"]/fpml:partyId'.format(onBehalfOf))

        usi = get(xml, '//fpml:partyTradeIdentifier[fpml:issuer]')
        issuer = get(usi, 'fpml:issuer')
        tradeId = get(usi, 'fpml:tradeId')

        events = get_all(
            xml,
            '//fpml:eventIdentifier[fpml:partyReference/@href = "{}"]/fpml:eventId'.format(onBehalfOf))
        reportingPurposes = get_all(
            xml,
            '//fpml:reportingPurpose[text() != "AddJurisdiction" and text() != "RemoveJurisdiction"]')

        self.party = party.text
        self.usi = '{}-{}'.format(issuer.text, tradeId.text)
        self.eventId = events[0].text if events else 'New'
        self.reportingPurpose = reportingPurposes[0].text if reportingPurposes else 'None'

        #print self

    def __str__(self):

        return '/'.join([self.party, self.usi, self.eventId, self.reportingPurpose])

class Report(object):

    @staticmethod
    def create_reports(message):

        xml = XML(message)

        ns = root_namespace(xml)
        trace('obos: {}'.format(onBehalfOfs(xml, ns)))
        for onBehalfOf in onBehalfOfs(xml, ns):
            yield Report(xml, onBehalfOf, ns)

    def __init__(self, xml, onBehalfOf, ns):

        self.xml = xml
        self.namespaces = ns
        self.onBehalfOf = onBehalfOf

        def get_all(path):
            return xml.xpath(path, namespaces = ns)

        def get(path):
            return get_all(path)[0]

        if 'Retracted' in xml.tag:
            self.action = 'retract'
        elif get_all('//fpml:withdrawal/fpml:requestedAction = "RetainRecords"'):
            self.action = 'exit'
        else:
            self.action = 'report'

        self.key = Key(self.xml, onBehalfOf, ns)

        regimes = get_all('//fpml:reportingRegime[fpml:supervisorRegistration and (fpml:reportingPurpose = "RT" or ../fpml:partyReference/@href = "{}")]'.format(onBehalfOf))
        remove_regimes = [ reg for reg in regimes if reg.xpath('*[fpml:reportingPurpose = "RemoveJurisdiction"]', namespaces = ns) ]

        def reg_names(regimes):
            reg_path = 'fpml:supervisorRegistration/fpml:supervisoryBody/text()'
            return set([reg.xpath(reg_path, namespaces = ns)[0] for reg in regimes])

        self.regimes = reg_names(regimes)
        self.remove_regimes = reg_names(remove_regimes)

    def dump(self, path, num = None):

        purpose = self.key.reportingPurpose
        action = self.action
        if num != None:
            filename = '{}.{}.{}.xml'.format(purpose, action, str(num))
        else:
            filename = '{}.{}.xml'.format(purpose, action)

        import os
        path = os.path.join(path, filename)

        xml = etree.tostring(self.xml, pretty_print = True)
        with open(path, 'w') as f:
            f.write(xml)

class Event(object):

    def __init__(self, eventId):

        self.eventId = eventId
        self.reports = {}

    def report(self, report):

        purpose = report.key.reportingPurpose
        self.reports[purpose] = report

    def retract(self, report):

        purpose = report.key.reportingPurpose
        if purpose in self.reports:
            del(self.reports[purpose])

    def exit(self):
        for purpose in self.reports.keys():
            if purpose != 'RT':
                del(self.reports[purpose])

    def dump(self, path):

        import os
        path = os.path.join(path, self.eventId)
        ensure_dir(path)
        for report in self.reports:
            self.reports[report].dump(path)

    def summary(self):

        event = XML('<event><eventId>{}</eventId></event>'.format(self.eventId))
        for purpose in sorted(self.reports):
            event.append(XML('<reportingPurpose>{}</reportingPurpose>'.format(purpose)))

        return event

class DealView(object):

    def __init__(self, key):

        # our key is party/usi
        self.party = key.party
        self.usi = key.usi

        self.snapshots = []
        self.events = OrderedDict()

        self.closed = True
        self.closed_regimes = set()

    def submit(self, report):

        trace('dv submit')

        dispatch_action = {
            'report' : self.report,
            'retract' : self.retract,
            'exit': self.exit }

        dispatch_action[report.action](report)

    def report(self, report):

        trace('Report report {}'.format(report.key))
        if self.closed:
            if report.key.reportingPurpose == 'RT':
                self.closed_regimes = report.regimes
            else:
                self.closed = False
                self.closed_regimes = set()

        if report.key.reportingPurpose == 'Snapshot':
            self.snapshots.append(report)

        eventId = report.key.eventId
        if eventId not in self.events:
            self.events[eventId] = Event(eventId)

        self.events[eventId].report(report)

    def retract(self, report):

        eventId = report.key.eventId

        if eventId in self.events:

            event = self.events[eventId]

            if report.key.reportingPurpose == 'Snapshot':
                self.snapshots.pop()
                if len(self.snapshots) > 0:
                    self.submit(self.snapshots[-1])
            else:
                event.retract(report)

    def exit(self, report):

        trace('Exiting report {}'.format(report.key))
        self.closed = True
        self.closed_regimes = self.regimes()
        self.snapshots = []
        for eid in self.events:
            self.events[eid].exit()

    def regimes_by_purpose(self):

        if self.closed:
            return self.closed_regimes

        snap_regs = set()
        for snap in self.snapshots:
            snap_regs |= snap.regimes
            snap_regs -= snap.remove_regimes

        regs = {}
        regs['Snapshot'] = snap_regs

        for eid in self.events:
            reports = self.events[eid].reports
            for purpose in reports:
                if purpose != 'Snapshot':
                    regs[purpose] = reports[purpose].regimes

        return regs

    def regimes(self):

        if self.closed:
            return self.closed_regimes

        regs = self.regimes_by_purpose()
        return set.union(*[regs[p] for p in regs])

    def dump_regimes(self, path):

        import os
        filename = 'regimes.txt'
        with open(os.path.join(path, filename), 'w') as f:
            for reg in self.regimes():
                print >> f, reg

        if self.closed:
            with open(os.path.join(path, 'CLOSED'), 'w') as f:
                pass

    def dump(self, path):

        import os
        path = os.path.join(path, self.party, self.usi)
        ensure_dir(path)

        for eventId in self.events:
            self.events[eventId].dump(path)

        snapshots_path = os.path.join(path, 'snapshot_stack')
        ensure_dir(snapshots_path)
        for seq, snapshot in enumerate(self.snapshots):
            snapshot.dump(snapshots_path, num = seq)

        self.dump_regimes(path)

    def summary(self, for_regimes):

        status = 'closed' if self.closed else 'open'
        deal_view = XML('<deal party="{}" usi="{}" status="{}"/>'.format(self.party, self.usi, status))
        regimes = XML('<regimes/>')
        deal_view.append(regimes)

        for_regimes = for_regimes or self.regimes()
        for regime in for_regimes:
            regimes.append(XML('<regime>{}</regime>'.format(regime)))

        events = XML('<events/>')
        for eid in self.events:
            deal_view.append(self.events[eid].summary())

        return deal_view

    def update_position(self, new_xml, position, isSnapshot):

        event_type = 'trade' if isSnapshot else new_xml.event_type
        for field in new_xml.field:
            field_name = field.get("name")
            if field_name == 'Regulators':
                regulators = position.get('Regulators', set())
                regulators.update([str(x) for x in field.findall('regime')])
                position['Regulators'] = regulators
            elif field_name == 'Notional Amount Party' and event_type == 'increase':
                # in increase mode add the notional
                position[field_name] = str(int(position[field_name]) + int(field))
            else:
                # everything else just overwrite with the new value
                position[field.get("name")] = field
        return position

    def position(self, csv=True):

        position = OrderedDict()
        for eid in self.events:
            event = self.events[eid]
            for purpose, report in event.reports.iteritems():
                if purpose != 'RT':
                    xslt_root = XML(open(os.path.join(os.getenv('SW_UNIT_TEST_SRCROOT'), 'sdr/transform/df-report-to-position.xsl')).read())
                    transform = XSLT(xslt_root)
                    result_tree = transform(report.xml, onBehalfOf="'{}'".format(report.onBehalfOf))
                    result_tree = objectify.fromstring(etree.tostring(result_tree)) # FIXME: must be a better way
                    position = self.update_position(result_tree, position, isSnapshot=purpose == 'Snapshot')
        position['Submitted For'] = self.party

        # in csv mode, flatten sets into bar seperated strings
        if csv:
            for k, v in position.iteritems():
                if type(v) is set:
                    position[k] = '|'.join(v)
        return position

class DealViews(object):

    @staticmethod
    def real_key(key): return (key.party, key.usi)

    def __init__(self):

        self.impl = {}

    def __getitem__(self, key):

        k = type(key) == Key and self.real_key(key) or key
        if k not in self.impl:
            self.impl[k] = DealView(key)
        return self.impl[k]

    def submit(self, report):

        trace('submit')

        dv = self[report.key]
        dv.submit(report)

    def dump(self, path):
        for k in self.impl:
            self.impl[k].dump(path)

    def summary(self, for_regimes):

        gtr = XML('<gtr/>')
        for k in self.impl:
            deal_view = self[k]
            dv_regimes = deal_view.regimes()
            if for_regimes:
                dv_regimes = for_regimes & dv_regimes
            if dv_regimes:
                gtr.append(deal_view.summary(for_regimes = dv_regimes))

        return gtr

    def position(self, csv=True):

        return [dv.position(csv) for k, dv in self.impl.iteritems() if not dv.closed]

class GTR(object):

    def __init__(self):

        self.deal_views = DealViews()

    def submit(self, message):

        trace('submit message')

        for report in Report.create_reports(message):
            self.deal_views.submit(report)

    def dump(self, path):

        import os
        ensure_dir(path)
        self.deal_views.dump(path)

        summary = self.summary()

        xml = etree.tostring(summary, pretty_print = True)

        with open(os.path.join(path, 'summary.xml'), 'w') as f:
            f.write(xml)

    def summary(self, for_regimes = None):

        return self.deal_views.summary(for_regimes = for_regimes)

    def position(self, csv=True):

        return self.deal_views.position(csv)

def start(output_dir, port):

    import zmq

    gtr = GTR()

    context = zmq.Context()
    socket = context.socket(zmq.REP)
    address = 'tcp://127.0.0.1:{}'.format(port)
    print 'binding to: ...', address
    socket.bind(address)

    while True:

        msg = socket.recv()

        try:
            gtr.submit(socket.recv())
            socket.send('Received: ' + message.key())

        except:
            break

    gtr.dump(output_dir)

if __name__ == '__main__':

    from optparse import OptionParser

    parser = OptionParser(usage = 'usage: %prog [options] port')
    parser.add_option('-o', '--output_dir', default = 'gtr', help = 'output directory (default %default)')

    (options, args) = parser.parse_args()
    if len(args) != 1:
        parser.error('You must supply a port')

    port = int(args[0])

    start(options.output_dir, port)
