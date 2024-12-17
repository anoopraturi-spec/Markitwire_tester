"""API test script for seeding required trades for testing Tracker search functionality """

from swig_pyapi import *
from pyapi.util import *
from pyapi.swxml import *
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.mwxml.mwExercise import GetPhysicalExerciseXml, GetCashExerciseXml
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal, CompleteAmendment, CompleteCancellation, CompleteExit, CompleteSwaptionPhysicalExercise, CompleteSwaptionCashExercise, CompletePrimeBrokeredDeal, CompleteMatchDeal, CompletePositionChange
from copy import deepcopy
import time

class TestTrackerTradeSeeding(PyAPITestCase):

    users = { 'sender'      : 'SWDWS042bankAdapi1',
              'receiver'    : 'SWDWS042bankBdapi1',
              'incoming'    : 'SWDWS042bankCdapi1',
              'sender_ai'   : 'SWDWS042bankDdapi1',
              'receiver_ai' : 'SWDWS042bankEdapi1',
              'sender_pi'   : 'SWDWS042bankDdapi2',
              'receiver_pi' : 'SWDWS042bankEdapi2'}

    outsidenov_incomingLEBIC = 'DWS042BKLEC1' #self.incoming.legalEntities[0].BIC

    released = {'/sample_trades/workflows/trades/o_USD_VANILLA_REC.xml.swdml.xml'}
    allocate = {'/sample_trades/workflows/trades/o_USD_VANILLA_REC.xml.swdml.xml'}
    novate = {'/sample_trades/workflows/trades/o_USD_VANILLA_REC.xml.swdml.xml'}
    outsidenovate = {'sample_trades/workflows/trades/o_USD_IRS_OUTSIDENOVATION.xml.swdml.xml'}
    amend = {'/sample_trades/workflows/trades/o_USD_VANILLA_REC.xml.swdml.xml'}
    cancel = {'/sample_trades/workflows/trades/o_USD_VANILLA_REC.xml.swdml.xml'}
    exit = {'/sample_trades/workflows/trades/o_USD_VANILLA_REC.xml.swdml.xml'}
    exercise = {'/sample_trades/workflows/trades/SWAPTION_USD_BUY_PAYERS.xml.swdml.xml'}
    primebroker = {'/sample_trades/workflows/trades/o_USD_VANILLA_REC.xml.swdml.xml'}
    publish = {'sample_trades/workflows/trades/CDSMatrix_StandardJapanCorporate_5Y_WithCalcAgentCenter.xml.swdml.xml'}
    match = {'/sample_trades/workflows/trades/o_USD_VANILLA_REC.xml.swdml.xml'}
    matchExercise = [ ('/sample_trades/workflows/trades/SWAPTION_USD_BUY_PAYERS.xml.swdml.xml',
                       '/sample_trades/workflows/trades/SWAPTION_USD_SELL_PAYERS.xml.swdml.xml')]
    positionChange = {'/sample_trades/workflows/trades/4.9_EIS_AmPriv_FPV_true.xml.swdml.xml'}

    def dealOutput(self, user, deal, comment):
        """ Output deal details to srceen or file """
        print user,deal['dealId'],comment

    def testNew(self):
        """ Workflow which covers
            ContractState=New
            BookingState=Pending
            BookingState=Done
            BookingState=Released
            BookingState=Cleared
            BookingState=Error
            BookingState=Expired
            BookingState=Novated
            BookingState=Received
            BookingState=Validate
            BookingState=Withdrawn
        """
        pd = '<PrivateData/>'
        for cur_file in self.released:
            fname = PyAPITestCase.srcFilePath(cur_file)
            # BS=Pending
            deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}', submitOnly=True)[0]
            self.dealOutput(self.sender.userName, deal, 'Contract State|New;Booking State|is|Pending')
            # BS=Done
            deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}', submitOnly=True)[0]
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], pd)
            deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', pd, 'By pyapi')
            self.dealOutput(self.sender.userName, deal, 'Contract State|New;Booking State|is|Done')
            # BS=Released
            deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}')[0]
            self.dealOutput(self.sender.userName, deal, 'Contract State|New;Booking State|is|Released')
            self.assertEqual(self.sender.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})['contractState'], 'New')
            # BS=Cleared, Error, Expired, Novated, Received, Validated
            for bs in ('Cleared', 'Error', 'Expired', 'Novated', 'Received', 'Validated'):
                deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}')[0]
                self.sender.DealUpdate(deal['sender'], SinkUpdate(swPrivateData(swPrivateBookingState=bs)))
                self.dealOutput(self.sender.userName, deal, 'Contract State|New;Booking State|is|%s' % (bs))
            # BS=Withdrawn
            deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}', submitOnly=True)[0]
            deal['sender'] = self.sender.DealWithdraw(deal['sender'])
            self.dealOutput(self.sender.userName, deal, 'Contract State|New;Booking State|is|Withdrawn')
    
    def testAllocated(self):
        """ Workflow which covers
            ContractState=Allocated 
            ContractState=New-Allocation
            BookingState=Released
        """
        for cur_file in self.allocate:
            fname = PyAPITestCase.srcFilePath(cur_file)
            kwArgs = {'allocations':[{} for i in xrange(2)]}
            deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}', **kwArgs)[0]
            for cs in ('New', 'Allocated'):
                self.dealOutput(self.sender.userName, deal, 'Contract State|' + cs + ';Booking State|is|Released')
            self.assertEqual(self.sender.waitFor({'dealId': deal['dealId'], 'majorVer': 2, 'newStateStr': 'Released'})['contractState'], 'Allocated')
            child = self.sender.waitFor({'newStateStr': 'Released', 'swAllocatedParentTradeId': deal['dealId']})
            self.dealOutput(self.sender.userName, child, 'Contract State|New-Allocation;Booking State|is|Released')
            self.assertEqual(child['contractState'], 'New-Allocation')
            #FIXME: Would be nice to test Block Novation and Block Amend here but they dont work so cant.

    def testNovation(self):
        """ Workflow which covers
            ContractState=Novated
            ContractState=New-Novated
            ContractState=Partial-Novate
            BookingState=Released
        """
        for cur_file in self.novate:
            fname = PyAPITestCase.srcFilePath(cur_file)
            pd = '<PrivateData/>'
            for isPartial in {False, True}:
                oldDeal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}')[0]
                novData = CompleteNovationDeal(self.sender, self.incoming, self.receiver, (oldDeal['sender'], '{{'+fname+'}}'), partial=isPartial)
                self.dealOutput(self.sender.userName, novData['olddeal'][0], 'Contract State|New#Novated%s;Booking State|is|Released' % ('-Partial' if isPartial else ''))
                self.dealOutput(self.incoming.userName, novData['newdeal'][0], 'Contract State|New-Novated;Booking State|is|Released')
                #FIXME: Cannot get notifications to work

    def testOutsideNovation(self):
        """ Worflow which covers
            ContractState=New-OutsideNovation
            BookingState=Released
        """
        for cur_file in self.outsidenovate:
            fname = PyAPITestCase.srcFilePath(cur_file)
            pd = '<PrivateData/>'
            swdml = PyAPITestCase.parseSrcFile(cur_file)

            swdml = RemoveNode(Parse(swdml), '//fpml:swOutsideNovation/fpml:swTransferor/fpml:partyId')
            swdml = RemoveNode(Parse(swdml), '//fpml:swOutsideNovation/fpml:swTransferor')
            
            swdml = ImportFragmentBefore(swdml, '//fpml:swOutsideNovation/fpml:transferee',
                '<swTransferor>' +
                '  <partyId>%s</partyId>' % self.outsidenov_incomingLEBIC +
                '</swTransferor>', namespace='fpml')
            swdml = swxml.ReaddressDirectDeal(swdml, self.sender, self.receiver)
            novData = CompleteDirectDeal(self.sender, self.receiver, swdml)[0]
            self.dealOutput(self.sender.userName, novData, 'Contract State|New-OutsideNovation;Booking State|is|Released')
            self.assertEqual(self.sender.waitFor({'dealId': novData['dealId'], 'newState': SWDS_DealUpdated, 'newStateStr': 'Released'})['contractState'], 'New-OutsideNovation')

    def testAmended(self):
        """ Workflow which covers
            ContractState=Amended
            BookingState=Released
            AmendmentType=Amendment
        """
        for cur_file in self.amend:
            fname = PyAPITestCase.srcFilePath(cur_file)
            pd = '<PrivateData/>'
            deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}')[0]
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], '')[0]
            self.dealOutput(self.sender.userName, deal, 'Contract State|New#Amended;Booking State|is|Released;Amendment Type|Amendment')
            self.assertEqual(self.sender.waitFor({'dealId': deal['dealId'], 'majorVer': 2, 'newStateStr': 'Released'})['contractState'], 'Amended')

    def testPositionChange(self):
        """ Workflow which covers
            ContractState=Amended
            BookingState=Released
            AmendmentType=Partial Termination
        """
        for cur_file in self.positionChange:
            fname = PyAPITestCase.srcFilePath(cur_file)
            deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}')[0]
            swdml = ReaddressDirectDeal(PyAPITestCase.readSrcFile(cur_file), self.sender, self.receiver)
            positionChangeXml = GeneratePositionChangeXML(swdml, amendmentType='Termination', terminationType='Partial', numberOfUnits='1')
            deal = CompletePositionChange(self.sender, self.receiver, deal['sender'], positionChangeXml)[0]
            self.dealOutput(self.sender.userName, deal, 'Contract State|New#Amended;Booking State|is|Released;Amendment Type|Partial Termination')

    def testCancel(self):
        """ Workflow which covers
            ContractState=Cancelled
            BookingState=Released
            AmendmentType=Amendment
        """
        for cur_file in self.cancel:
            fname = PyAPITestCase.srcFilePath(cur_file)
            pd = '<PrivateData/>'
            deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}')[0]
            deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], '')[0]
            self.dealOutput(self.sender.userName, deal, 'Contract State|New#Cancelled;Booking State|is|Released;Amendment Type|Amendment')
            self.assertEqual(self.sender.waitFor({'dealId': deal['dealId'], 'majorVer': 2, 'newState': SWDS_DealUpdated, 'newStateStr': 'Released'})['contractState'], 'Cancelled')

    def testExit(self):
        """ Workflow which covers
            ContractState=Exit
            BookingState=Released
        """
        for cur_file in self.exit:
            fname = PyAPITestCase.srcFilePath(cur_file)
            pd = '<PrivateData/>'
            deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}')[0]
            deal = CompleteExit(self.sender, self.receiver, deal['sender'], 'Exiting')[0]
            self.dealOutput(self.sender.userName, deal, 'Contract State|New#Exit;Booking State|is|Released')
            self.assertEqual(self.sender.waitFor({'dealId': deal['dealId'], 'newState': SWDS_DealUpdated, 'newStateStr': 'Released'})['contractState'], 'Exit')

    def testExercise(self):
        """ Workflow which covers
            ContractState=Exercise-Cash
            ContractState=Exercise-Physical
            BookingState=Released
        """
        for cur_file in self.exercise:
            fname = PyAPITestCase.srcFilePath(cur_file)
            pd = '<PrivateData/>'
            
            deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}')[0]
            # If action fails grant user OneStepPhysicalExercise/Trade.Exercise permissions
            deal = CompleteSwaptionPhysicalExercise(self.sender, self.receiver, deal['sender'])[0]
            self.dealOutput(self.sender.userName, deal, 'Contract State|Exercised-Physical;Booking State|is|Released')
            self.assertEqual(self.sender.waitFor({'dealId': deal['dealId'], 'majorVer': 2, 'newState': SWDS_DealUpdated, 'newStateStr': 'Released'})['contractState'], 'Exercised-Physical')

            deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}')[0]
            deal = CompleteSwaptionCashExercise(self.sender, self.receiver, deal['sender'])[0]
            self.dealOutput(self.sender.userName, deal, 'Contract State|Exercised-Cash;Booking State|is|Released')
            self.assertEqual(self.sender.waitFor({'dealId': deal['dealId'], 'majorVer': 2, 'newState': SWDS_DealUpdated, 'newStateStr': 'Released'})['contractState'], 'Exercised-Cash')

    def testPrimeBrokered(self):
        """ Workflow which covers
            ContractState=PrimeBrokered
            ContractState=New-PrimeBrokered
            BookingState=Released
        """
        for cur_file in self.primebroker:
            fname = PyAPITestCase.srcFilePath(cur_file)
            dvhs = CompletePrimeBrokeredDeal(self.sender, self.incoming, self.receiver, '{{'+fname+'}}')
            self.dealOutput(self.sender.userName, dvhs['pb'][0], 'Contract State|PrimeBrokered;Booking State|is|Released')
            self.dealOutput(self.sender.userName, dvhs['execBroker'][0], 'Contract State|New-PrimeBrokered;Booking State|is|Released')
            self.assertEqual(self.sender.waitFor({'dealId': dvhs['pb'][0]['dealId'], 'newState': SWDS_DealUpdated, 'newStateStr': 'Released'})['contractState'], 'PrimeBrokered')
            self.assertEqual(self.sender.waitFor({'dealId': dvhs['execBroker'][0]['dealId'], 'newState': SWDS_DealUpdated, 'newStateStr': 'Released'})['contractState'], 'New-PrimeBrokered')
    
    def _generateNotional(self):
        return str(int(time.strftime('%Y%j%H%M%S')) - 2010000000000) + '.' + str(int(time.time() * 100) % 100)

    def _updateNotional(self, swdml, notional):
        for node in EvalXPath(swdml, '//fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:initialValue'):
            node.text = unicode(notional)
        return swdml
        
    def _updateNotionalAndSwitchDir(self, swdml, notional):
        return ReverseDealReceiverPayer(self._updateNotional(swdml, notional))

    def testMatch(self):
        """ Workflow which covers
            ContractState=New-Match
            BookingState=Released
        """
        for cur_file in self.match:
            fname = PyAPITestCase.srcFilePath(cur_file)
            notional = self._generateNotional()

            # Sender submits a matching deal, receiver submits its counterpart               
            deal_a = CompleteDirectDeal(self.sender_ai, self.receiver_ai, '{{'+fname+'}}', override=lambda swdml: self._updateNotional(swdml, notional))[0]
            deal_b = CompleteDirectDeal(self.receiver_ai, self.sender_ai, '{{'+fname+'}}', override=lambda swdml: self._updateNotionalAndSwitchDir(swdml, notional))[0]
            # Get the survivor
            deal = CompleteMatchDeal(self.sender_ai, self.receiver_ai, deal_a, deal_b)[0]
            self.dealOutput(self.sender_ai.userName, deal, 'Contract State|New-Match;Booking State|is|Released')

    def _updateOutsideNovationParty(self, swdml, remaining, transferee, transferor):
        swdml = PyAPITestCase.parseSrcFile(swdml)
        swdml = RemoveNode(Parse(swdml), '//fpml:swOutsideNovation/fpml:swTransferor/fpml:partyId')
        swdml = RemoveNode(Parse(swdml), '//fpml:swOutsideNovation/fpml:swTransferor')
        swdml = ImportFragmentBefore(swdml, '//fpml:swOutsideNovation/fpml:transferee',
                                              '<swTransferor>' +
                                                '  <partyId>%s</partyId>' % transferor +
                                              '</swTransferor>', namespace='fpml')
        return swxml.ReaddressDirectDeal(swdml, remaining, transferee)

    def testOutsideNovationMatch(self):
        """ Workflow which covers
            ContractState=New-OutsideNovation-Match
            BookingState=Released
        """
        # Note: This func requires a code change in deal.py for CompleteMatchDeal()
        for cur_file in self.outsidenovate:
            fname = PyAPITestCase.srcFilePath(cur_file)
            pd = '<PrivateData/>'
            notional = self._generateNotional()
            deal_a = CompleteDirectDeal(self.sender_ai, self.receiver_ai, self._updateOutsideNovationParty(cur_file, self.sender_ai, self.receiver_ai, self.outsidenov_incomingLEBIC), override=lambda swdml: self._updateNotional(swdml, notional))[0]
            deal_b = CompleteDirectDeal(self.receiver_ai, self.sender_ai, self._updateOutsideNovationParty(cur_file, self.receiver_ai, self.sender_ai, self.outsidenov_incomingLEBIC), override=lambda swdml: self._updateNotionalAndSwitchDir(swdml, notional))[0]
            # Get the survivor
            deal = CompleteMatchDeal(self.sender_ai, self.receiver_ai, deal_a, deal_b, isOutsideNovation=True)[0]
            self.dealOutput(self.sender_ai.userName, deal, 'Contract State|New-OutsideNovation-Match;Booking State|is|Released')

    def testAmendedMatch(self):
        """ Workflow which covers
            ContractState=Amended-Match
            BookingState=Pending
        """
        for cur_file in self.match:
            fname = PyAPITestCase .srcFilePath(cur_file)
            pd = '<PrivateData/>'
            notional = self._generateNotional()

            # Sender submits a matching deal, receiver submits its counterpart               
            deal_a = CompleteDirectDeal(self.sender_ai, self.receiver_ai, '{{'+fname+'}}', override=lambda swdml: self._updateNotional(swdml, notional))[0]
            deal_b = CompleteDirectDeal(self.receiver_ai, self.sender_ai, '{{'+fname+'}}', override=lambda swdml: self._updateNotionalAndSwitchDir(swdml, notional))[0]
            # Get the survivor
            deal = CompleteMatchDeal(self.sender_ai, self.receiver_ai, deal_a, deal_b)[0]
            deal['sender'] = self.sender_ai.SubmitMatchAmendment(deal['sender'], swxml.ReaddressDirectDeal(PyAPITestCase.parseSrcFile(cur_file), self.sender_ai, self.receiver_pi), pd, self.receiver_pi, '')
            deal2 = {'dealId': self.sender_ai.DealGetIDVersionsAndSide(deal['sender'])[0]}
            self.dealOutput(self.sender_ai.userName, deal2, 'Contract State|Amended-Match;Booking State|is|Pending')
            self.assertEqual(self.sender_ai.waitFor({'newState': swig_pyapi.SWDS_DealUpdated, 'dvh': deal['sender'], 'majorVer': 1, 'newStateStr': 'Sent'})['contractState'], 'Amended-Match')

    def testCancelledMatch(self):
        """ Workflow which covers
            ContractState=Cancelled-Match
            BookingState=Pending
        """
        for cur_file in self.match:
            fname = PyAPITestCase .srcFilePath(cur_file)
            pd = '<PrivateData/>'
            notional = self._generateNotional()

            # Sender submits a matching deal, receiver submits its counterpart               
            deal_a = CompleteDirectDeal(self.sender_ai, self.receiver_ai, '{{'+fname+'}}', override=lambda swdml: self._updateNotional(swdml, notional))[0]
            deal_b = CompleteDirectDeal(self.receiver_ai, self.sender_ai, '{{'+fname+'}}', override=lambda swdml: self._updateNotionalAndSwitchDir(swdml, notional))[0]
            # Get the survivor
            deal = CompleteMatchDeal(self.sender_ai, self.receiver_ai, deal_a, deal_b)[0]
            deal['sender'] = self.sender_ai.SubmitMatchCancellation(deal['sender'], '', pd, self.receiver_pi, '')
            deal2 = {'dealId': self.sender_ai.DealGetIDVersionsAndSide(deal['sender'])[0]}
            self.dealOutput(self.sender_ai.userName, deal2, 'Contract State|Cancelled-Match;Booking State|is|Pending')
            self.assertEqual(self.sender_ai.waitFor({'newState': swig_pyapi.SWDS_DealUpdated, 'dvh': deal['sender'], 'majorVer': 1, 'newStateStr': 'Sent'})['contractState'], 'Cancelled-Match')
    
    @disabled("Due to matching issues")
    def xx_testExerciseMatch(self):
        """ Workflow which covers
            ContractState=Exercised-Cash-Match
            ContractState=Exercised-Pysical-Match
        """
        for fileA, fileB in self.matchExercise:
            #for exerciseXml in [GetPhysicalExerciseXml(self.sender_ai), GetCashExerciseXml(self.sender_ai)]:
            notional = self._generateNotional()

                # Sender submits a matching deal, receiver submits its counterpart
            print "submitting dealA"
            fnameA = PyAPITestCase.srcFilePath(fileA)
            deal_a = CompleteDirectDeal(self.sender_ai, self.receiver_ai, '{{'+fnameA+'}}', override=lambda swdml: self._updateNotional(swdml, notional))[0]

            print "submitting dealB"
            fnameB = PyAPITestCase.srcFilePath(fileB)
            deal_b = CompleteDirectDeal(self.receiver_ai, self.sender_ai, '{{'+fnameB+'}}', override=lambda swdml: self._updateNotional(swdml, notional))[0]

            # Get the survivor
            deal = CompleteMatchDeal(self.sender_ai, self.receiver_ai, deal_a, deal_b)[0]
            print deal
                #print exerciseXml
                #dvh = self.sender_ai.SubmitMatchExercise(deal['sender'], exerciseXml, pd, self.receiver_pi, "")
                #self.assertEqual(self.sender_ai.waitFor({'newState': swig_pyapi.SWDS_DealUpdated, 'dvh': dvh, 'majorVer': 1, 'newStateStr': 'Sent'})['contractState'], 'Cancelled-Match')

if __name__ == "__main__":
    main_test()
