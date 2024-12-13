from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.swxml import *
from test_common import *

# MWDEV-26955 - User not able to assign the novated and new-novated trade to different books
class TestMwdev26955(PyAPITestCase):

    users = {'outgoing': 'mwdev26955_or_1',
             'remaining1': 'mwdev26955_rp_1',
             'remaining2': 'mwdev26955_rp_2',
             'incoming': 'mwdev26955_ee_1'}

    OLD = "olddeal"
    NEW = "newdeal"
    NOV = "confirmation"
    DEALID = 0
    DVH = 1
    NAME = 2

    DVHS = {}

    # initialise the dvh set
    def _initDvhs(self, deal):
        # or_nov,or_old, rp1_nov,rp1_old,rp1_new, rp2_nov,rp2_new, ee_nov,ee_new
        self.DVHS = [
            (self.outgoing, 'outgoing', self.NOV),
            (self.outgoing, 'outgoing', self.OLD),
            (self.remaining1, 'remaining1', self.NOV),
            (self.remaining1, 'remaining1', self.OLD),
            (self.remaining1, 'remaining1', self.NEW),
            (self.remaining2, 'remaining2', self.NOV),
            (self.remaining2, 'remaining2', self.NEW),
            (self.incoming, 'incoming', self.NOV),
            (self.incoming, 'incoming', self.NEW),
            ]
        self.dvhs = {}
        for (who, name, entity) in self.DVHS:
            dealId = deal[entity]['dealId']
            self.dvhs[(who, entity)] = [dealId, who.DealGetVersionHandle(dealId, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE), name]
        #print self.dvhs

    # accessors for the dvh set
    def _getDealId(self, who, entity):
        return self.dvhs[(who, entity)][self.DEALID]
    def _getDvh(self, who, entity):
        return self.dvhs[(who, entity)][self.DVH]
    def _setDvh(self, who, entity, dvh):
        self.dvhs[(who, entity)][self.DVH] = dvh
    def _getName(self, who, entity):
        return self.dvhs[(who, entity)][self.NAME]
    def _refreshDvhs(self, refresh_who = None):
        # pathetic attempt to avoid the race
        time.sleep(2)
        for (who, name, entity) in self.DVHS:
            if refresh_who is None or refresh_who == who:
                #print "Updating user "+self.dvhs[(who, entity)][self.NAME]+'/'+entity+'-'+str(self.dvhs[(who, entity)][self.DEALID])
                dealId = self.dvhs[(who, entity)][self.DEALID]
                self.dvhs[(who, entity)][self.DVH] = who.DealGetVersionHandle(dealId, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
    def _printDvhs(self):
        for (who, name, entity) in self.DVHS:
            deal, dvh, name_x = self.dvhs[(who, entity)]
            print "{0:13}{1:13}= {2:10}{3}".format(name, entity, deal, dvh)

    def _checkBook(self, who, entity, expected):
        """ check that the book id is as expected """
        swml = Parse(who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, self._getDvh(who, entity)))
        val = GetValue(swml, '//swml:swPrivateData/swml:swTradingBookId')
        assert_msg = self._getName(who, entity)+"-"+entity+' deal '+str(self._getDealId(who, entity))+' got \"'+val+'\" instead of expected \"'+expected+'\"'
        self.assertEqual(val, expected, assert_msg)

    def _updateBook(self, who, entity, new_book, wait_entity, wait_entity2=None):
        """ do a unilateral update of the book id """
        who.DealUpdate(self._getDvh(who, entity), SinkUpdate(swPrivateData(swTradingBookId=new_book)))
        # waiting here reduces the chances of the race
        if wait_entity is not None:
            deal = who.waitFor({'dealId': self._getDealId(who, wait_entity), 'newState': swig_pyapi.SWDS_DealUpdated})
        # remaining has to wait twice
        if wait_entity2 is not None:
            deal = who.waitFor({'dealId': self._getDealId(who, wait_entity2), 'newState': swig_pyapi.SWDS_DealUpdated})
        self._refreshDvhs(who)

    # there is a decent chance that this test will prove too flaky to leave enabled.
    @disabled("Rewrite without using DealGetVersionHandle (It highlights a race condition with novations)")
    def testNovationBookId(self):
        """ set bookids from different parties at different times """
        # WARNING - this test is flaky because after a unilateral update of a novation, the notifications are sent
        # before the other links in the novation have been updated
        path = '{{sample_trades/valid/swdml/3.0/Swaption/SWAPTION_USD_BUY_PAYERS.xml.swdml.xml}}'
        # send the inital deal
        deal = CompleteDirectDeal(self.outgoing, self.remaining1, path)
        # novate
        deal = CompleteNovationDeal(self.outgoing, self.incoming, self.remaining1, [(deal['sender'], '')],
                        self.remaining2, submitOnly=True)
        # should we test the original behaviour of BookId? (might be useful if I have to back this change out)
        orig = False
        # prepare up the dvh set
        self._initDvhs(deal)
        novDealId, newDealId, oldDealId = deal[self.NOV]['dealId'], deal[self.NEW]['dealId'], deal[self.OLD]['dealId']
        # EE and RP pickup (this has to be the novation dvh)
        self.incoming.DealPickup(self._getDvh(self.incoming, self.NOV), PrivateData())
        dvh = self.remaining1.waitFor({'dealId': novDealId, 'newStateStr': 'Pending'})['dvh']
        self.remaining1.DealPickup(dvh, PrivateData())
        dvh = self.incoming.waitFor({'dealId': novDealId, 'newStateStr': 'Pending'})['dvh']
        # outgoing on nov - no visible impact, nov query must be returning old
        self._refreshDvhs(self.outgoing)
        self._updateBook(self.outgoing, self.NOV, 'Book2', self.OLD)
        self._checkBook(self.outgoing, self.NOV, 'Book1')
        self._checkBook(self.outgoing, self.OLD, 'Book1')
        # outgoing on old - updates the value
        self._updateBook(self.outgoing, self.OLD, 'Book3', self.OLD)
        self._checkBook(self.outgoing, self.NOV, 'Book3')
        self._checkBook(self.outgoing, self.OLD, 'Book3')
        # remaining on nov - always impacts new, orig also updates old
        self.remaining1.waitFor({'dealId': oldDealId, 'newStateStr': 'PickedUp'})
        self.remaining1.waitFor({'dealId': newDealId, 'newStateStr': 'PickedUp'})
        self._refreshDvhs(self.remaining1)
        if orig:
            self._updateBook(self.remaining1, self.NOV, 'Book2', self.OLD, self.NEW)
            self._checkBook(self.remaining1, self.NOV, 'Book2')
            self._checkBook(self.remaining1, self.OLD, 'Book2')
            self._checkBook(self.remaining1, self.NEW, 'Book2')
        else:
            self._updateBook(self.remaining1, self.NOV, 'Book2', self.NEW)
            self._checkBook(self.remaining1, self.NOV, 'Book2')
            self._checkBook(self.remaining1, self.OLD, 'Book1')
            self._checkBook(self.remaining1, self.NEW, 'Book2')
        # remaining on old - orig updates everything, new code only impacts old
        if orig:
            self._updateBook(self.remaining1, self.OLD, 'Book3', self.OLD, self.NEW)
            self._checkBook(self.remaining1, self.NOV, 'Book3')
            self._checkBook(self.remaining1, self.OLD, 'Book3')
            self._checkBook(self.remaining1, self.NEW, 'Book3')
        else:
            self._updateBook(self.remaining1, self.OLD, 'Book3', self.OLD)
            self._checkBook(self.remaining1, self.NOV, 'Book2')
            self._checkBook(self.remaining1, self.OLD, 'Book3')
            self._checkBook(self.remaining1, self.NEW, 'Book2')
        # remaining on new - always impacts nov, orig also updates old
        if orig:
            self._updateBook(self.remaining1, self.NEW, 'Book4', self.OLD, self.NEW)
            self._checkBook(self.remaining1, self.NOV, 'Book4')
            self._checkBook(self.remaining1, self.OLD, 'Book4')
            self._checkBook(self.remaining1, self.NEW, 'Book4')
        else:
            self._updateBook(self.remaining1, self.NEW, 'Book4', self.NEW)
            self._checkBook(self.remaining1, self.NOV, 'Book4')
            self._checkBook(self.remaining1, self.OLD, 'Book3')
            self._checkBook(self.remaining1, self.NEW, 'Book4')
        # incoming on nov - always updates new
        self.incoming.waitFor({'dealId': newDealId, 'newStateStr': 'PickedUp'})
        self._refreshDvhs(self.incoming)
        self._updateBook(self.incoming, self.NOV, 'Book2', self.NEW)
        self._checkBook(self.incoming, self.NOV, 'Book2')
        self._checkBook(self.incoming, self.NEW, 'Book2')
        # incoming on new - always updates nov
        self._updateBook(self.incoming, self.NEW, 'Book3', self.NEW)
        self._checkBook(self.incoming, self.NOV, 'Book3')
        self._checkBook(self.incoming, self.NEW, 'Book3')

        # ee affirm
        dvh = self.incoming.DealAffirm(self._getDvh(self.incoming, self.NOV), '', PrivateData(), '')
        # rp affirm
        dvh = self.remaining1.waitFor({'dealId': novDealId, 'newState':swig_pyapi.SWDS_AwaitingMyAction})['dvh']
        dvh = self.remaining1.DealAffirm(dvh, '', PrivateData(), '')
        # rp release
        dvh = self.remaining1.DealRelease(dvh, PrivateData())
        # ee release
        dvh = self.incoming.waitFor({'dealId': novDealId, 'newStateStr': 'Done'})['dvh']
        dvh = self.incoming.DealRelease(dvh, PrivateData())
        # or release
        dvh = self.outgoing.waitFor({'dealId': novDealId, 'newStateStr': 'Done'})['dvh']
        dvh = self.outgoing.DealRelease(dvh, PrivateData())
        dvh = self.outgoing.waitFor({'dealId': oldDealId, 'newStateStr': 'Released'})['dvh']

        # outgoing on nov - no visible impact, nov query must be returning old
        self._refreshDvhs(self.outgoing)
        self._updateBook(self.outgoing, self.NOV, 'Book4', None)
        self._checkBook(self.outgoing, self.NOV, 'Book3')
        self._checkBook(self.outgoing, self.OLD, 'Book3')
        # outgoing on old - impacts old and nov
        self._updateBook(self.outgoing, self.OLD, 'Book5', None)
        self._checkBook(self.outgoing, self.NOV, 'Book5')
        self._checkBook(self.outgoing, self.OLD, 'Book5')
        # remaining on nov - old is not impacted (orig has now cut the link)
        self._refreshDvhs(self.remaining1)
        self._updateBook(self.remaining1, self.NOV, 'Book5', None)
        if orig:
            self._checkBook(self.remaining1, self.NOV, 'Book5')
            self._checkBook(self.remaining1, self.OLD, 'Book4')
            self._checkBook(self.remaining1, self.NEW, 'Book5')
        else:
            self._checkBook(self.remaining1, self.NOV, 'Book5')
            self._checkBook(self.remaining1, self.OLD, 'Book3')
            self._checkBook(self.remaining1, self.NEW, 'Book5')
        # remaining on old - orig code also updates new/nov
        self._updateBook(self.remaining1, self.OLD, 'Book1', None)
        if orig:
            self._checkBook(self.remaining1, self.NOV, 'Book1')
            self._checkBook(self.remaining1, self.OLD, 'Book1')
            self._checkBook(self.remaining1, self.NEW, 'Book1')
        else:
            self._checkBook(self.remaining1, self.NOV, 'Book5')
            self._checkBook(self.remaining1, self.OLD, 'Book1')
            self._checkBook(self.remaining1, self.NEW, 'Book5')
        # remaining on new - no impact on old
        self._updateBook(self.remaining1, self.NEW, 'Book2', None)
        self._checkBook(self.remaining1, self.NOV, 'Book2')
        self._checkBook(self.remaining1, self.OLD, 'Book1')
        self._checkBook(self.remaining1, self.NEW, 'Book2')
        # incoming on nov
        self._refreshDvhs(self.incoming)
        self._updateBook(self.incoming, self.NOV, 'Book4', None)
        self._checkBook(self.incoming, self.NOV, 'Book4')
        self._checkBook(self.incoming, self.NEW, 'Book4')
        # incoming on new
        self._updateBook(self.incoming, self.NEW, 'Book5', None)
        self._checkBook(self.incoming, self.NOV, 'Book5')
        self._checkBook(self.incoming, self.NEW, 'Book5')

if __name__ == "__main__":
    PyAPITestProgram()

