"""Simulate the novation consent transformer
"""

import os

from pyapi.util import APITestSession
from pyapi.swxml import ReaddressDirectDeal, Parse, EvalXPath

SUMMARY_TRADE_FILENAME = 'sample_trades/valid/swdml/4.9/Offline_Trade_Credit_Summary/NC_Summary_Internal_2_CDS-Single-Name.xml.swdml.xml'

nullPrivateData = '<PrivateData></PrivateData>'

class NCXFormer(object):

    class Role(object):

        def __init__(self, xformer, username, password, le):

            self.xformer = xformer
            self.session = APITestSession()
            self.session.Login(username, password)
            if le is not None:
                self.session.getALegalEntity = lambda: le
            self.detailsdvhs = []

        def pickup(self, what, privatedata=nullPrivateData):

            print self.xformer.prettyids[what]
            for prettyid in self.xformer.prettyids[what]:
                print 'getting dvh for %s' % prettyid
                dvh = self.session.DealGetVersionHandle(prettyid, -1, -1, -1)
                self.session.DealPickup(dvh, privatedata)

        def acceptAffirm(self, what, privatedata=nullPrivateData):

            for prettyid in self.xformer.prettyids[what]:
                dvh = self.session.DealGetVersionHandle(prettyid, -1, -1, -1)
                self.session.DealAcceptAffirm(dvh, privatedata)

        def affirm(self, what, privatedata=nullPrivateData):

            for prettyid in self.xformer.prettyids[what]:
                dvh = self.session.DealGetVersionHandle(prettyid, -1, -1, -1)
                dvh = self.session.DealAffirm(dvh, "", privatedata, "by pyapi")

        def release(self, what, privatedata=nullPrivateData):

            for prettyid in self.xformer.prettyids[what]:
                dvh = self.session.DealGetVersionHandle(prettyid, -1, -1, -1)
                self.session.DealRelease(dvh, privatedata)

        def submitDetail(self, swdml, recipientsXml, privatedata=nullPrivateData, message=''):

            # TODO: Remember the detail trade for the summary
            dvh = self.session.SubmitNewBackloadAndNovateDeal(swdml, privatedata, recipientsXml, message)
            self.detailsdvhs.append(dvh)

        def getSummarySwdml(self):
            return self.parseSrcFile(SUMMARY_TRADE_FILENAME)

        def summariseFromDvh(self, summarydvh):

            def getPrettyId(dvh):
                info = self.session.DealGetXML(dvh, swig_pyapi.SW_DEAL_STATE_INFO_1_0, swig_pyapi.SWX_DealStateInfo)
                xml = parseString(info)
                tradeIdElems = EvalXPath(xml, '//fpml:tradeId')
                tradeId = tradeIdElems[0].text
                return int(tradeId)

            self.xformer.prettyids['summary'] = [getPrettyId(summarydvh),]
            self.xformer.prettyids['details'] = [getPrettyId(dvh) for dvh in self.detailsdvhs]

        def summarise(self, recipient, privatedata='</PrivateData>', message=''):
            """Called when the transformer decides that all of the details trades
            have been submitted. Create and submit the summary trade
            """
            # TODO: Construct a summary of the submitted details trades
            swdml = self.getSummarySwdml()
            swdml = ReaddressDirectDeal(swdml, self.session, recipient)
            summarydvh = self.session.SubmitNewDirectDeal(swdml, privatedata, recipient.getRecipientXml(), message)
            self.summariseFromDvh(summarydvh)

    def __init__(self, username, password, le=None):

        self.outgoing = NCXFormer.Role(self, username, password, le)
        self.remaining = None
        self.prettyids = {}

    def actAsRP(self, username, password, le=None):

        self.remaining = NCXFormer.Role(self, username, password, le)

