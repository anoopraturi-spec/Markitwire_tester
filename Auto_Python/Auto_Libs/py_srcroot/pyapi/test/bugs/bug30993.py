#! /usr/bin/env python
"""Bug 30993 - performing actions on wrong trade of a novation"""

import swig_pyapi
from pyapi.util import PyAPITestCase, PyAPITestProgram, AssertAPIError
from pyapi.swxml import GetValue, PrivateData
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal, CompleteBackloadAndNovateDeal
from pyapi.mwxml.mwXMLObject import XMLObject
from pyapi.mwxml.mwsharedxml import Dispute

class TestBug30993(PyAPITestCase):

    community_id = 48
    users = {'outgoing':  'bankAdapi1',
             'remaining': 'bankBdapi1',
             'remaining2': 'bankBdapi2',
             'incoming':  'bankCdapi1' }

    path = '{{sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/1_IRS001.xml.swdml.xml}}'

    def assertUnavailable(self, who, dealId, fn, args):
        dvh = who.DealGetVersionHandle(dealId, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        self.assertAPIError(fn, (dvh,) +  args, swig_pyapi.SWERR_ActionUnavailable)

    def createNovatedDeal(self, path):
        deal = CompleteDirectDeal(self.outgoing, self.remaining, path)
        novData = CompleteNovationDeal(self.outgoing, self.incoming, self.remaining, (deal['sender'], ''), submitOnly=True)
        return [self.outgoing, self.remaining, self.incoming] + [novData[x] for x in ('confirmation', 'newdeal', 'olddeal')]

    def testBug30993_PickupAffirmRelease(self):
        '''Test functions: DealPickup, DealAffirm, DealRelease'''
        outgoing, remaining, incoming, conf, new, old = self.createNovatedDeal(self.path)

        # Remaining picks up. New and old deals can't be picked up or affirmed
        conf['remaining'] = remaining.DealPickup(conf['remaining'], PrivateData())
        for dealId in (new['dealId'], old['dealId']):
            self.assertUnavailable(remaining, dealId, remaining.DealPickup, (PrivateData(),))
            self.assertUnavailable(remaining, dealId, remaining.DealAffirm, ('', PrivateData(), ''))
        # Remaining affirms
        conf['remaining'] = remaining.DealAffirm(conf['remaining'], '', PrivateData(), '')
        # Incoming picks up. New deal can't be picked up or affirmed
        conf['incoming'] = incoming.waitFor({'dealId': conf['dealId'], 'newStateStr': 'Pending'})['dvh']
        self.assertUnavailable(incoming, new['dealId'], incoming.DealPickup, (PrivateData(),))
        conf['incoming'] = incoming.DealPickup(conf['incoming'], PrivateData())
        self.assertUnavailable(incoming, new['dealId'], incoming.DealAffirm, ('', PrivateData(), ''))
        conf['incoming'] = incoming.DealAffirm(conf['incoming'], '', PrivateData(), '')

        # All release. New and old deals can't be released
        for who, role in ((outgoing, 'outgoing'), (remaining, 'remaining'), (incoming, 'incoming')):
            conf[role] = who.waitFor({'dealId': conf['dealId'], 'newStateStr': 'Done'})['dvh']
            deal = old if who is outgoing else new
            self.assertUnavailable(who, deal['dealId'], who.DealRelease, (PrivateData(),))
            who.DealRelease(conf[role], PrivateData())

    def testBug30993_PickupAffirmPullTransfer(self):
        '''Test functions: DealPull, DealTransfer'''
        outgoing, remaining, incoming, conf, new, old = self.createNovatedDeal(self.path)

        # Remaining picks up and affirms
        conf['remaining'] = remaining.DealPickup(conf['remaining'], PrivateData())
        conf['remaining'] = remaining.DealAffirm(conf['remaining'], '', PrivateData(), '')
        # Remaining pulls. New and old deals can't be pulled
        for dealId in (new['dealId'], old['dealId']):
            self.assertUnavailable(remaining, dealId, remaining.DealPull, tuple())
        conf['remaining'] = remaining.DealPull(conf['remaining'])
        # Remaining transfers. New and old deals can't be transferred
        for dealId in (new['dealId'], old['dealId']):
            self.assertUnavailable(remaining, dealId, remaining.DealTransfer, (PrivateData(), self.remaining2.userName, ''))
        conf['remaining'] = remaining.DealTransfer(conf['remaining'], PrivateData(), self.remaining2.userName, '')

    def testBug30993_PickupChatWithdraw(self):
        '''Test functions: DealSendChatMessage, DealWithdraw'''
        outgoing, remaining, incoming, conf, new, old = self.createNovatedDeal(self.path)

        # Remaining picks up and sends a chat
        conf['remaining'] = remaining.DealPickup(conf['remaining'], PrivateData())
        for dealId in (new['dealId'], old['dealId']):
            self.assertUnavailable(remaining, dealId, remaining.DealSendChatMessage, ('some message',))
        conf['remaining'] = remaining.DealSendChatMessage(conf['remaining'], 'some mesage')
        # Remaining withdraws
        for dealId in (new['dealId'], old['dealId']):
            self.assertUnavailable(remaining, dealId, remaining.DealWithdraw, tuple())
        conf['remaining'] = remaining.DealWithdraw(conf['remaining'])

    def testBug30993_Reject(self):
        '''Test function: DealReject'''
        outgoing, remaining, incoming, conf, new, old = self.createNovatedDeal(self.path)

        # Remaining rejects
        for dealId in (new['dealId'], old['dealId']):
            self.assertUnavailable(remaining, dealId, remaining.DealReject, ('some message',))
        conf['remaining'] = remaining.DealReject(conf['remaining'], 'some mesage')

    def testBug30993_Dispute(self):
        '''Test function: DealDispute'''
        path = '{{sample_trades/valid/swdml/4.9/Offline_Trade_Credit/NC_MW_019A_Detail_OR_CDS-Single-Name_SNAC.xml.swdml.xml}}'
        deal = CompleteBackloadAndNovateDeal(self.outgoing, self.incoming, self.remaining, path, submitOnly=True)

        conf_id = deal['confirmation']['dealId']
        new_deal_id = deal['newdeal']['dealId']
        dvh_conf_in = deal['confirmation']['incoming']
        # Incoming picks up
        self.assertUnavailable(self.incoming, new_deal_id, self.incoming.DealPickup, (PrivateData(),))
        dvh_conf_in = self.incoming.DealPickup(dvh_conf_in, PrivateData())
        # Remaining gets a notification
        dvh_conf_rem = self.remaining.waitFor({'dealId': conf_id, 'newStateStr': 'Pending'})['dvh']
        # Incoming disputes the novation deal
        dispute_xml = Dispute(Type='Novation', Message='I want to dispute')
        self.assertUnavailable(self.incoming, new_deal_id, self.incoming.DealDispute, (dispute_xml,))
        dvh_conf_in = self.incoming.DealDispute(dvh_conf_in, dispute_xml)

if __name__ == '__main__':
    PyAPITestProgram()
