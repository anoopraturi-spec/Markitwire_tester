__author__ = 'Stephen.Swannell'
""" CAN tests for Rates Asset class """

#FIXME: Add in MSOXML checks into all tests

import os
import swig_pyapi
from auto_testbase import AutoTestCase, runAutoTest, CAN
from auto_tradedata import TradeFiles
from auto_temp import swCANReporting
from pyapi.deal import CompleteDirectDeal, CompleteAmendment, CompleteAmendToPrimeBrokered
from pyapi.mwxml.mwcancellationFee import MakeCancellationFee
from pyapi.swxml import (SetValue, GetValue, SetValues, GetValues, MakeAllocationTradeXml, Parse, ReaddressDirectDeal,
                         RemoveNode, ImportFragmentAfter)
from pyapi.mwxml.mwSinkUpdate import SinkUpdate, swPrivateData
from pyapi.mwxml.mwPrivateData import PrivateData
from pyapi.mwxml.mwswTradeEventReportingDetails import swTradeEventReportingDetails, swReportingRegimeInformation
from test_common import gen_curried_tests
from uuid import uuid4


class CAN_Rates_1_1(AutoTestCase):
    doExecuteThisBit = False
    checkMSOErrors = True

    auto_community_id = 'CN3'
    communityFile = os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'], 'TestUserMappings', 'ExternalCommunity',
                                 'Reporting', 'CAN', 'CAN_Rates_1_Community.xls')
    userMap = {'sender_1_1':       'p1da1_1',
               'sender_2_1':       'p1da2_1',
               'sender_3_1':       'p1da3_1',
               'sender_4_1':       'p1da4_1',
               'sender_4_2':       'p1da4_2',
               'sender_5_1':       'p1da5_1',
               'sender_6_1':       'p1da6_1',
               'sender_7_1':       'p1da7_1',
               'sender_8_1':       'p1da8_1',
               'sender_9_1':       'p1da9_1',
               'sender_10_1':      'p1da10_1',
               'sender_11_1':      'p1da11_1',
               'sender_12_1':      'p1da12_1',
               'sender_13_1':      'p1da13_1',
               'sender_14_1':      'p1da14_1',
               'sender_15_1':      'p1da15_1',
               'sender_16_1':      'p1da16_1',
               'sender_17_1':      'p1da17_1',
               'sender_17_2':      'p1da17_2',
               'sender_18_1':      'p1da18_1',
               'sender_19_1':      'p1da19_1',
               'sender_20_1':      'p1da20_1',
               'senderLE_1_1':     'p1le1_1',
               'senderLE_2_1':     'p1le2_1',
               'senderLE_3_1':     'p1le3_1',
               'senderLE_4_1':     'p1le4_1',
               'senderLE_5_1':     'p1le5_1',
               'senderLE_6_1':     'p1le6_1',
               'senderLE_7_1':     'p1le7_1',
               'senderLE_8_1':     'p1le8_1',
               'senderLE_8_2':     'p1le8_2',
               'senderLE_9_1':     'p1le9_1',
               'senderLE_10_1':    'p1le10_1',
               'senderLE_11_1':    'p1le11_1',
               'senderLE_12_1':    'p1le12_1',
               'senderLE_13_1':    'p1le13_1',
               'senderLE_14_1':    'p1le14_1',
               'senderLE_15_1':    'p1le15_1',
               'senderLE_16_1':    'p1le16_1',
               'senderLE_17_1':    'p1le17_1',
               'senderLE_18_1':    'p1le18_1',
               'senderLE_19_1':    'p1le19_1',
               'senderLE_20_1':    'p1le20_1',
               'receiver_1_1':     'p2da1_1',
               'receiver_2_1':     'p2da2_1',
               'receiver_3_1':     'p2da3_1',
               'receiver_4_1':     'p2da4_1',
               'receiver_5_1':     'p2da5_1',
               'receiver_6_1':     'p2da6_1',
               'receiver_7_1':     'p2da7_1',
               'receiver_8_1':     'p2da8_1',
               'receiver_9_1':     'p2da9_1',
               'receiver_10_1':    'p2da10_1',
               'receiver_11_1':    'p2da11_1',
               'receiver_12_1':    'p2da12_1',
               'receiver_13_1':    'p2da13_1',
               'receiver_15_1':    'p2da15_1',
               'receiver_16_1':    'p2da16_1',
               'receiver_17_1':    'p2da17_1',
               'receiver_17_2':    'p2da17_2',
               'receiver_18_1':    'p2da18_1',
               'receiver_19_1':    'p2da19_1',
               'receiver_20_1':    'p2da20_1',
               'receiverLE_1_1':   'p2le1_1',
               'receiverLE_2_1':   'p2le2_1',
               'receiverLE_3_1':   'p2le3_1',
               'receiverLE_4_1':   'p2le4_1',
               'receiverLE_5_1':   'p2le5_1',
               'receiverLE_6_1':   'p2le6_1',
               'receiverLE_7_1':   'p2le7_1',
               'receiverLE_8_1':   'p2le8_1',
               'receiverLE_8_2':   'p2le8_2',
               'receiverLE_9_1':   'p2le9_1',
               'receiverLE_10_1':  'p2le10_1',
               'receiverLE_11_1':  'p2le11_1',
               'receiverLE_12_1':  'p2le12_1',
               'receiverLE_13_1':  'p2le13_1',
               'receiverLE_15_1':  'p2le15_1',
               'receiverLE_16_1':  'p2le16_1',
               'receiverLE_17_1':  'p2le17_1',
               'receiverLE_18_1':  'p2le18_1',
               'receiverLE_19_1':  'p2le19_1',
               'receiverLE_20_1':  'p2le20_1',
               'receiverLE_20_2':  'p2le20_2',
               'incoming_15_1':    'p3da15_1',
               'incomingLE_15_1':  'p3le15_1',
               'receiver_14_1':    'ss1u1_1',
               'receiverLE_14_1':  'ss1le1_1'}

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml'))
    def test_CAN_PullReaffirm(self, trade):
        """
        Ticket: AREG-212 Find and implement 10 tests to create as Canada Python API tests
        Test Number: 1
        Test Name: 004_API_DAPI_PullReaffirm
        TC Reference: ND_Pending_trigger04
        Test Description: No reports should be triggered when a trade is pulled and reaffirmed during a pending state.
        Product: IRS
        Pre-requisites: party A Canadian Reportable. party A; Reporting Pref=Yes if RCP
        """
        # Setup Static for Test
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_Rates_1',
                                                            'test_CAN_PullReaffirm.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_1_1.bic = self.sender_1_1.defaultLE = self.senderLE_1_1.LEBIC
        self.receiver_1_1.bic = self.receiver_1_1.defaultLE = self.receiverLE_1_1.LEBIC
        self.sender_1_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_1_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_1_1')
        self.processFns.Login('receiver_1_1')

        self.log.info('Step:1 Party A sends a deal to Party B. Deal is successfully sent')
        self.log.info('Submitting new direct deal')
        deal = CompleteDirectDeal(self.sender_1_1, self.receiver_1_1, trade, submitOnly=True)
        self.log.info('Deal Details: {0}'.format(deal))
        self.sender_1_1.waitFor({'contractState': 'New', 'dealId': deal['dealId'], 'newStateStr': 'Sent',
                                 'newState': swig_pyapi.SWDS_DealUpdated})

        self.log.info('Step:2 Party A pulls the deal. No reports should be triggered')
        deal['sender'] = self.sender_1_1.DealPull(deal['sender'])
        self.reportingFns.assertReports(self.sender_1_1, deal['dealId'], [], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.receiver_1_1, deal['dealId'], [], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        def add10(value):
            return str(int(value) + 10)

        self.log.info('Step:3 Party A change bilateral field and re-affirm. No reports should be triggered')
        swdml = self.sender_1_1.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        xpath = '//fpml:notionalStepSchedule/fpml:initialValue'
        initialValues = GetValues(swdml, xpath)
        self.log.info('initialValue = {0}'.format(initialValues))
        swdml = SetValues(swdml, xpath, int(initialValues[0]) + 10)
        deal['sender'] = self.sender_1_1.DealAffirm(deal['sender'], swdml, self.sender_1_1.pd, 'Reaffirming changes')
        self.sender_1_1.waitFor({'contractState': 'New', 'dealId': deal['dealId'], 'newStateStr': 'Affirm',
                                 'newState': swig_pyapi.SWDS_DealUpdated})
        self.log.info('Verify affirmation changes were made')
        swdml = self.sender_1_1.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.assertEqual(GetValues(swdml, xpath), map(add10, initialValues))

        self.log.info('Check CAN Reports - expecting no reports')
        self.reportingFns.assertReports(self.sender_1_1, deal['dealId'], [], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.receiver_1_1, deal['dealId'], [], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Continuation of trade workflow')

        self.log.info('Receiver picks up and affirms')
        self.receiver_1_1.waitFor({'contractState': 'New', 'dealId': deal['dealId'], 'newStateStr': 'Pending',
                                   'newState': swig_pyapi.SWDS_PendingDirectDealWithMe,})
        self.receiver_1_1.waitFor({'contractState': 'New', 'dealId': deal['dealId'], 'newStateStr': 'Pending',
                                   'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})
        deal['receiver'] = self.receiver_1_1.DealGetVersionHandle(deal['dealId'], 1, swig_pyapi.SWS_LATESTVERSION,
                                                                  swig_pyapi.SWS_MYSIDE)
        deal['receiver'] = self.receiver_1_1.DealPickup(deal['receiver'], self.receiver_1_1.pd)
        self.receiver_1_1.waitFor({'newStateStr': 'PickedUp', 'contractState': 'New', 'dealId': deal['dealId'],
                                   'newState': swig_pyapi.SWDS_DealUpdated})
        deal['receiver'] = self.receiver_1_1.DealAffirm(deal['receiver'], '', self.receiver_1_1.pd, '')
        deal['receiver'] = self.receiver_1_1.waitFor({'contractState': 'New', 'newState': swig_pyapi.SWDS_DealUpdated,
                                                      'dealId': deal['dealId'], 'newStateStr': 'Done'})['dvh']
        deal['sender'] = self.sender_1_1.waitFor({'contractState': 'New', 'newState': swig_pyapi.SWDS_DealUpdated,
                                                  'dealId': deal['dealId'], 'newStateStr': 'Done'})['dvh']

        self.log.info('Check CAN Reports')
        self.reportingFns.waitForReportInfoNotification(self.sender_1_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_1_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.receiver_1_1, deal['dealId'], [], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Receiver releases')
        self.receiver_1_1.DealRelease(deal['receiver'], self.receiver_1_1.pd)

        self.log.info('Sender releases')
        self.sender_1_1.DealRelease(deal['sender'], self.sender_1_1.pd)

        if self.doExecuteThisBit:
            # ToDo: Update when more CAN reporting is available.
            """Check mso """
            self.log.info('Check MSO XML Baselines for CAN STATE:PTC')
            expected = os.path.join('PyAPI', 'test_CAN_PullReaffirm', 'SenderReports_PTC.xml')
            actual = '{0}.Actual.xml'.format(expected)
            self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:PTC')

        self.log.info('Check MSO XML Baselines for CAN STATE:CONF onBehalfOf partyA')
        expected = os.path.join('PyAPI', 'test_CAN_PullReaffirm', 'SenderReports_CONF.xml')
        actual = '{0}.Actual.xml'.format(expected)
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:CONF')

        """Check only reports are now sent from side A"""
        self.log.info('Check only reports are now sent from side A')
        self.reportingFns.waitForReportInfoNotification(self.sender_1_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF')
        basepath = os.path.join('RATES', 'pyapi', 'test_CAN_PullReaffirm')
        self.reportingFns.compareReportingDetails(self.receiver_1_1, deal['dealId'], venue=CAN,
                                                  baseline=os.path.join(basepath, 'ReceiverReports.csv'))
        self.reportingFns.compareReportingDetails(self.sender_1_1, deal['dealId'], venue=CAN,
                                                  baseline=os.path.join(basepath, 'SenderReports.csv'))

        self.processFns.CloseProgram('sender_1_1')
        self.processFns.CloseProgram('receiver_1_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml'))
    def test_CAN_Amend_ChangeRepPref(self, trade):
        """
        Ticket: AREG-212 Find and implement 10 tests to create as Canada Python API tests
        Test Number: 2
        Test Name: 008_API_DAPI_Amend_ChangeRepPref
        TC Reference: BiAMD_Done_trigger01;RE_Reportingpref_Trigger07
        Test Description: CONF reports should be triggered at done state at major 2 when biamendment is raised on a
            canadian reportable trade. CONF Reporting preferences are being re-defaulted on amendment. If NRCP has
            reporting preference, 'Do Not Report', no reports should be triggered at done stage.
        Product: IRS
        Pre-requisites: Party A is Canada reportable
            Party A Canada reporting preferences = Yes if RCP
            Party B Canada reporting preferences not set
        """
        # Setup Static for Test
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_Rates_1',
                                                            'test_CAN_Amend_ChangeRepPref.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_2_1.bic = self.sender_2_1.defaultLE = self.senderLE_2_1.LEBIC
        self.receiver_2_1.bic = self.receiver_2_1.defaultLE = self.receiverLE_2_1.LEBIC
        self.sender_2_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_2_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_2_1')
        self.processFns.Login('receiver_2_1')

        self.log.info('Step:1 Party A sends a deal to Party B. Deal is successfully sent')
        self.log.info('Submitting new direct deal')
        deal = CompleteDirectDeal(self.sender_2_1, self.receiver_2_1, trade, submitOnly=True)
        self.log.info('Deal Details: {0}'.format(deal))
        self.sender_2_1.waitFor({'contractState': 'New', 'dealId': deal['dealId'], 'newStateStr': 'Sent',
                                 'newState': swig_pyapi.SWDS_DealUpdated})

        self.log.info('Step:2 Party B checks reporting preferences. Reporting preferences are set to Do Not Report.')
        deal['receiver'] = self.receiver_2_1.DealPickup(deal['receiver'], self.receiver_2_1.pd)

        self.log.info('Checking CAN reporting preferences')
        swml = self.receiver_2_1.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])
        repPreferencesXPath = self.reportingFns.getReportingInstructionByRegimeXPath(regime='CAN')
        values = GetValues(swml, repPreferencesXPath)
        for value in values:
            self.assertEqual(value, 'Do Not Report')

        self.log.info('Step:3 Party B amends PTC and CONF reporting preferences to Yes if Canada and affirm to done')
        self.receiver_2_1.reportingpd = """
            <PrivateData>
                <swCANReporting>
                    <swReportPTC>Do Not Report</swReportPTC>
                    <swReportCONF>Yes if Canada</swReportCONF>
                </swCANReporting>
            </PrivateData>
            """
        self.receiver_2_1.DealAffirm(deal['receiver'], '', self.receiver_2_1.reportingpd, 'Affirming with upd repPrefs')
        deal['receiver'] = self.receiver_2_1.waitFor({'contractState': 'New', 'newState': swig_pyapi.SWDS_DealUpdated,
                                                      'dealId': deal['dealId'], 'newStateStr': 'Done'})['dvh']
        deal['sender'] = self.sender_2_1.waitFor({'contractState': 'New', 'newState': swig_pyapi.SWDS_DealUpdated,
                                                  'dealId': deal['dealId'], 'newStateStr': 'Done'})['dvh']

        self.log.info('Checking CAN Reports')
        #Reports triggered:
        #Canada CONF on behalf of Party A
        #Canada CONF on behalf of Party B
        self.reportingFns.waitForReportInfoNotification(self.sender_2_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_2_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.waitForReportInfoNotification(self.receiver_2_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_2_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Step:4 Both parties released the deal. Deal is taken to released stage.')
        self.receiver_2_1.DealRelease(deal['receiver'], self.receiver_2_1.pd)
        deal['sender'] = self.sender_2_1.DealRelease(deal['sender'], self.sender_2_1.pd)
        self.sender_2_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_2_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.log.info('Step:5 Party A sends an amendment. No reports should be triggered')
        deal = CompleteAmendment(self.sender_2_1, self.receiver_2_1, deal['sender'], '', submitOnly=True)
        self.log.info('Deal Details: {0}'.format(deal))

        self.reportingFns.assertReports(self.sender_2_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.receiver_2_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Step:6 Party B checks reporting preference. Reporting preferences re-defaulted to Do Not Report')
        deal['receiver'] = self.receiver_2_1.DealPickup(deal['receiver'], self.receiver_2_1.pd)
        swml = self.receiver_2_1.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])
        repPreferencesXPath = self.reportingFns.getReportingInstructionByRegimeXPath(regime='CAN')
        values = GetValues(swml, repPreferencesXPath)
        self.log.debug(values)
        for value in values:
            self.assertEqual(value, 'Do Not Report')

        self.log.info('Step:7 Party B affirms the deal. Deal is taken to done stage.')
        deal['receiver'] = self.receiver_2_1.DealAffirm(deal['receiver'], '', self.receiver_2_1.pd, 'affirming amend')
        deal['receiver'] = self.receiver_2_1.waitFor({'contractState': 'Amended', 'dealId': deal['dealId'],
                                                      'newStateStr': 'Done',
                                                      'newState': swig_pyapi.SWDS_DealUpdated})['dvh']
        deal['sender'] = self.sender_2_1.waitFor({'contractState': 'Amended', 'newState': swig_pyapi.SWDS_DealUpdated,
                                                  'dealId': deal['dealId'], 'newStateStr': 'Done'})['dvh']

        self.log.info('Checking CAN Reports')
        #Report is triggered for major version 2:
        #Canada CONF on behalf of Party A
        #No Reports on behalf of Party B [Update: partyB NEX to cancel previous NTR]
        self.reportingFns.waitForReportInfoNotification(self.sender_2_1, {'dealId': deal['dealId'], 'majorVer': 2},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_2_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=CAN, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.receiver_2_1, deal['dealId'], ['NTR', 'NEX'], reportType='STATE:CONF',
                                        venue=CAN, reportChecks={'MajorVersion': ['1', '1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Step:8 Both parties released the deal. Deal is taken to released stage')
        self.receiver_2_1.DealRelease(deal['receiver'], self.receiver_2_1.pd)
        self.sender_2_1.DealRelease(deal['sender'], self.sender_2_1.pd)

        if self.doExecuteThisBit:
            # ToDo: Update when more CAN reporting is available.
            """Check mso """
            self.log.info('Check MSO XML Baselines for CAN STATE:PTC')
            expected = os.path.join('PyAPI', 'test_CAN_Amend_ChangeRepPref', 'SenderReports_PTC.xml')
            actual = '{0}.Actual.xml'.format(expected)
            self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:PTC')

        self.log.info('Check MSO XML Baselines for CAN STATE:CONF onBehalfOf partyA')
        expected = os.path.join('PyAPI', 'test_CAN_Amend_ChangeRepPref', 'SenderReports_CONF.xml')
        actual = '{0}.Actual.xml'.format(expected)
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:CONF',
                                  onBehalfOf='partyA')

        """Check only reports are now sent from side A"""
        self.log.info('Check only reports are now sent from side A')
        self.reportingFns.waitForReportInfoNotification(self.sender_2_1, {'dealId': deal['dealId'], 'majorVer': 2},
                                                        venue=CAN, reportType='STATE:CONF')
        basepath = os.path.join('RATES', 'pyapi', 'test_CAN_Amend_ChangeRepPref')
        self.reportingFns.compareReportingDetails(self.receiver_2_1, deal['dealId'], venue=CAN,
                                                  baseline=os.path.join(basepath, 'ReceiverReports.csv'))
        self.reportingFns.compareReportingDetails(self.sender_2_1, deal['dealId'], venue=CAN,
                                                  baseline=os.path.join(basepath, 'SenderReports.csv'))

        self.processFns.CloseProgram('sender_2_1')
        self.processFns.CloseProgram('receiver_2_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml'))
    def test_CAN_CancelBookedInError(self, trade):
        """
        Ticket: AREG-212 Find and implement 10 tests to create as Canada Python API tests
        Test Number: 3
        Test Name: 013_API_DAPI_CancelBookedInError
        TC Reference: CAN_BookedInError_trigger02
        Test Description: Global Exit CONF reports should be triggered at done state for complete position removal
            from the system when a Cancellation booked in Error PTE is raised.
        Product: IRS
        Pre-requisites: Both parties are Canada reportable
            Party B reporting preference  = Yes if canada
            Party A reporting preference = Yes if Canada
        """
        # Setup Static for Test
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_Rates_1',
                                                            'test_CAN_CancelBookedInError.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_3_1.bic = self.sender_3_1.defaultLE = self.senderLE_3_1.LEBIC
        self.receiver_3_1.bic = self.receiver_3_1.defaultLE = self.receiverLE_3_1.LEBIC
        self.sender_3_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_3_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_3_1')
        self.processFns.Login('receiver_3_1')

        self.log.info('Step:1 From a released deal between Party A and Party B')
        self.log.info('Submitting new direct deal')
        deal = CompleteDirectDeal(self.sender_3_1, self.receiver_3_1, trade)
        self.log.info('Deal Details: {0}'.format(deal))

        self.log.info('Checking CAN Reports')
        self.reportingFns.waitForReportInfoNotification(self.sender_3_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_3_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.waitForReportInfoNotification(self.receiver_3_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_3_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Wait for major 1 reports to go to Completed')
        self.reportingFns.waitForReportInfoNotification(self.sender_3_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver_3_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF')

        self.log.info('Step:1.1 Party A submits a Cancel booked in error to Party B. No reports should be triggered')

        def _getCancellationXmlNoFee():
            return """<cancellation xmlns="http://www.fpml.org/2005/FpML-4-2"
                        xmlns:dsig="http://www.w3.org/2000/09/xmldsig#"
                        xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
                        xsi:schemaLocation=" http://www.fpml.org/2005/FpML-4-2 Cancellation.xsd">
                          <swCancellationType>BookedInError</swCancellationType>
                          <swModificationTradeDate>2012-01-24</swModificationTradeDate>
                          <swModificationEffectiveDate>2012-01-24</swModificationEffectiveDate>
                      </cancellation>"""
        deal['sender'] = self.sender_3_1.SubmitCancellation(deal['sender'], _getCancellationXmlNoFee(),
                                                            self.sender_3_1.pd, self.receiver_3_1, 'cancellation')
        self.log.info('Deal Details: {0}'.format(deal))

        self.log.info('Checking CAN Reports')
        self.reportingFns.assertReports(self.sender_3_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.receiver_3_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Step:2 Party B affirms the deal. Deal is taken to done stage.')
        deal['receiver'] = self.receiver_3_1.waitFor({'dealId': deal['dealId'], 'majorVer': 2, 'newStateStr': 'Pending',
                                                      'contractState': 'Cancelled',
                                                      'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']
        deal['receiver'] = self.receiver_3_1.DealPickup(deal['receiver'], self.receiver_3_1.pd)
        deal['receiver'] = self.receiver_3_1.DealAffirm(deal['receiver'], '', self.receiver_3_1.pd, 'affirming')
        deal['receiver'] = self.receiver_3_1.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled',
                                                      'newState': swig_pyapi.SWDS_DealUpdated,
                                                      'newStateStr': 'Done'})['dvh']
        deal['sender'] = self.sender_3_1.waitFor({'contractState': 'Cancelled', 'newState': swig_pyapi.SWDS_DealUpdated,
                                                  'dealId': deal['dealId'], 'newStateStr': 'Done'})['dvh']

        self.log.info('Check CAN Reports')
        #Reports triggered should be for major 2:
        #Party A: Canada GlobalExit / Cancel CONF
        #Party B: Canada GlobalExit / Cancel CONF
        self.reportingFns.waitForReportInfoNotification(self.sender_3_1, {'dealId': deal['dealId'], 'majorVer': 2},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_3_1, deal['dealId'], ['NTR', 'NEX'], reportType='STATE:CONF',
                                        venue=CAN, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.waitForReportInfoNotification(self.receiver_3_1, {'dealId': deal['dealId'], 'majorVer': 2},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_3_1, deal['dealId'], ['NTR', 'NEX'], reportType='STATE:CONF',
                                        venue=CAN, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Step:3 Both parties released the deal. Deal is successfully released')
        self.receiver_3_1.DealRelease(deal['receiver'], self.receiver_3_1.pd)
        self.sender_3_1.DealRelease(deal['sender'], self.sender_3_1.pd)

        if self.doExecuteThisBit:
            # ToDo: Update when more CAN reporting is available.
            # Check mso
            self.log.info('Check MSO XML Baselines for CAN STATE:PTC')
            expected = os.path.join('PyAPI', 'test_CAN_CancelBookedInError', 'SenderReports_PTC.xml')
            actual = '{0}.Actual.xml'.format(expected)
            self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:PTC')

        self.log.info('Check MSO XML Baselines for CAN STATE:CONF onBehalfOf partyA')
        expected = os.path.join('PyAPI', 'test_CAN_CancelBookedInError', 'SenderReports_CONF.xml')
        actual = '{0}.Actual.xml'.format(expected)
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:CONF')

        # Check report baselines
        self.log.info('Checking report baselines')
        self.reportingFns.waitForReportInfoNotification(self.sender_3_1, {'dealId': deal['dealId'], 'majorVer': 2},
                                                        venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver_3_1, {'dealId': deal['dealId'], 'majorVer': 2},
                                                        venue=CAN, reportType='STATE:CONF')
        basepath = os.path.join('RATES', 'pyapi', 'test_CAN_CancelBookedInError')
        self.reportingFns.compareReportingDetails(self.receiver_3_1, deal['dealId'], venue=CAN,
                                                  baseline=os.path.join(basepath, 'ReceiverReports.csv'))
        self.reportingFns.compareReportingDetails(self.sender_3_1, deal['dealId'], venue=CAN,
                                                  baseline=os.path.join(basepath, 'SenderReports.csv'))

        self.processFns.CloseProgram('sender_3_1')
        self.processFns.CloseProgram('receiver_3_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml'))
    def test_CAN_Uniamend_Pending_NonTerminal(self, trade):
        """
        Ticket: AREG-212 Find and implement 10 tests to create as Canada Python API tests
        Test Number: 4
        Test Name: 014_API_DAPI_Uniamend_Pending_NonTerminal
        TC Reference: UniAmd_trigger01;UniAmd_trigger05
        Test Description: Reports should not be triggered on affirm or save action or transfer when Uniamend is raised
            excluding reference changes on a non terminal event on a pre-done stage
        Product: IRS
        Pre-requisites: Both parties are Canada reportable
            Party B reporting preference  = Yes if canada
            Party A reporting preference = Yes if RCP; RCP
        """
        # Setup Static for Test
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_Rates_1',
                                                            'test_CAN_Uniamend_Pending_NonTerminal.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_4_1.bic = self.sender_4_1.defaultLE = self.senderLE_4_1.LEBIC
        self.sender_4_2.bic = self.sender_4_2.defaultLE = self.senderLE_4_1.LEBIC
        self.receiver_4_1.bic = self.receiver_4_1.defaultLE = self.receiverLE_4_1.LEBIC
        self.sender_4_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.sender_4_2.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_4_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_4_1')
        self.processFns.Login('sender_4_2')
        self.processFns.Login('receiver_4_1')

        self.log.info('Step:1 Party A composes a deal with all the mandatory fields and Save.')
        self.log.info('Submitting new draft direct deal')
        deal = CompleteDirectDeal(self.sender_4_1, self.receiver_4_1, trade, submitOnly=True, isDraft=True)
        self.log.info('Deal Details: {0}'.format(deal))

        self.log.info('Step:1.1 No reports should be triggered')
        self.log.info('Checking CAN Reports')
        self.reportingFns.assertReports(self.sender_4_1, deal['dealId'], [], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.receiver_4_1, deal['dealId'], [], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Step:1.2 Party A submits draft to Party B')
        deal['sender'] = self.sender_4_1.DealAffirm(deal['sender'], '', self.sender_4_1.pd, 'affirm draft')

        self.log.info('Step:2 Party B affirms the deal with changes.')
        deal['receiver'] = self.receiver_4_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                      'newStateStr': 'Pending',
                                                      'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']
        deal['receiver'] = self.receiver_4_1.DealPickup(deal['receiver'], self.receiver_4_1.pd)
        swdml = self.receiver_4_1.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])
        xpath = '//fpml:notionalStepSchedule/fpml:initialValue'
        initialValues = GetValues(swdml, xpath)
        swdml = SetValues(swdml, xpath, int(initialValues[0]) + 10)
        deal['receiver'] = self.receiver_4_1.DealAffirm(deal['receiver'], swdml, self.receiver_4_1.pd, 'affirm draft2')
        self.sender_4_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'CptyAffirm',
                                 'newState': swig_pyapi.SWDS_DealUpdated})
        deal['sender'] = self.sender_4_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                  'newStateStr': 'Pending',
                                                  'newState': swig_pyapi.SWDS_AwaitingMyAction})['dvh']

        self.log.info('Step:2.1 No reports should be triggered')
        self.log.info('Checking CAN Reports')
        self.reportingFns.assertReports(self.sender_4_1, deal['dealId'], [], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.receiver_4_1, deal['dealId'], [], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Step:3 Party A uniamends internal id and OPV.')
        deal['sender'] = self.sender_4_1.DealUpdate(deal['sender'], SinkUpdate(
            swPrivateData(swPrivateTradeId='PTI-0001', swOffPlatformVerificationType='Electronic')))

        self.log.info('Step:3.1 No reports should be triggered.')
        self.log.info('Checking CAN Reports')
        self.reportingFns.assertReports(self.sender_4_1, deal['dealId'], [], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.receiver_4_1, deal['dealId'], [], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Step:4 Party A transfer the deal to Party A2.')
        deal['sender'] = self.sender_4_1.DealTransfer(deal['sender'], self.sender_4_1.pd, self.sender_4_2, 'take it')
        deal['senderTransfer'] = self.sender_4_2.waitFor({'dealId': deal['dealId'],
                                                          'newStateStr': 'Transferred'})['dvh']

        self.log.info('Step:4.1 No reports should be triggered.')
        self.log.info('Checking CAN Reports')
        self.reportingFns.assertReports(self.sender_4_1, deal['dealId'], [], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.receiver_4_1, deal['dealId'], [], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Step:5 Party A2 picks up the deal.')
        deal['senderTransfer'] = self.sender_4_2.DealPickup(deal['senderTransfer'], self.sender_4_2.pd)

        self.log.info('Step:5.1 No reports should be triggered.')
        self.log.info('Checking CAN Reports')
        self.reportingFns.assertReports(self.sender_4_2, deal['dealId'], [], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.receiver_4_1, deal['dealId'], [], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Step:6 Party A2 affirms the deal. Deal is taken to done stage.')
        deal['senderTransfer'] = self.sender_4_2.DealAffirm(deal['senderTransfer'], '', self.sender_4_2.pd, '')
        deal['receiver'] = self.receiver_4_1.waitFor({'contractState': 'New', 'newState': swig_pyapi.SWDS_DealUpdated,
                                                      'dealId': deal['dealId'], 'newStateStr': 'Done'})['dvh']
        deal['senderTransfer'] = self.sender_4_2.waitFor({'contractState': 'New', 'dealId': deal['dealId'],
                                                          'newState': swig_pyapi.SWDS_DealUpdated,
                                                          'newStateStr': 'Done'})['dvh']

        #Reports are triggered for major version 1:
        #Party A: Canada CONF
        #Party B: Canada CONF"
        self.log.info('Checking CAN Reports')
        self.reportingFns.waitForReportInfoNotification(self.sender_4_2, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_4_2, deal['dealId'], ['NTR'], reportType='STATE:CONF',
                                        venue=CAN, reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.waitForReportInfoNotification(self.receiver_4_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_4_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Step:7 Both parties released the deal. Deal is successfully released')
        self.receiver_4_1.DealRelease(deal['receiver'], self.receiver_4_1.pd)
        deal['senderTransfer'] = self.sender_4_2.DealRelease(deal['senderTransfer'], self.sender_4_2.pd)

        self.log.info('Step:8 Party A uniamends OPV and Save.')
        deal['senderTransfer'] = self.sender_4_2.DealUpdate(deal['senderTransfer'], SinkUpdate(
            swPrivateData(swOffPlatformVerificationType='NonElectronic')))

        self.log.info('Step:8.1 No reports should be triggered.')
        #opv change triggers new NTR
        self.log.info('Checking CAN Reports')
        self.reportingFns.waitForReportInfoNotification(self.sender_4_2, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_4_2, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=CAN, reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.receiver_4_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Wait for version 1 reports to go to Completed')
        self.reportingFns.waitForReportInfoNotification(self.sender_4_2, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.sender_4_2, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver_4_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF')

        self.log.info('Step:9 Party A sends an amendment to Party B. Amendment is successfully sent')
        deal = CompleteAmendment(self.sender_4_2, self.receiver_4_1, deal['senderTransfer'], '', submitOnly=True)
        deal['senderTransfer'] = deal['sender']
        self.log.info('Deal Details: {0}'.format(deal))

        self.log.info('Step:10 Party A uniamends OPV.')
        deal['senderTransfer'] = self.sender_4_2.DealUpdate(deal['senderTransfer'], SinkUpdate(
            swPrivateData(swOffPlatformVerificationType='Electronic')))

        self.log.info('Step:10.1 No reports should be triggered.')
        self.log.info('Checking CAN Reports')
        self.reportingFns.assertReports(self.sender_4_2, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=CAN, reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.receiver_4_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Step:11 Party B picks up and uniamends.')
        deal['receiver'] = self.receiver_4_1.DealPickup(deal['receiver'], self.receiver_4_1.pd)
        deal['receiver'] = self.receiver_4_1.DealUpdate(deal['receiver'], SinkUpdate(
            swPrivateData(swOffPlatformVerificationType='NonElectronic')))

        self.log.info('Step:11.1 No reports should be triggered.')
        self.log.info('Checking CAN Reports')
        self.reportingFns.assertReports(self.sender_4_2, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=CAN, reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.receiver_4_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Step:12 Party B affirms amendment')
        deal['receiver'] = self.receiver_4_1.DealAffirm(deal['receiver'], '', self.receiver_4_1.pd, '')
        deal['receiver'] = self.receiver_4_1.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended',
                                                      'newState': swig_pyapi.SWDS_DealUpdated,
                                                      'newStateStr': 'Done'})['dvh']
        deal['senderTransfer'] = self.sender_4_2.waitFor({'contractState': 'Amended', 'dealId': deal['dealId'],
                                                          'newState': swig_pyapi.SWDS_DealUpdated,
                                                          'newStateStr': 'Done'})['dvh']

        self.log.info('Step:12.1 Check report triggers')
        self.log.info('Checking CAN Reports')
        self.reportingFns.waitForReportInfoNotification(self.sender_4_2, {'dealId': deal['dealId'], 'majorVer': 2},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_4_2, deal['dealId'], ['NTR', 'NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=CAN, reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors,
                                        reportChecks={'MajorVersion': ['1', '1', '2']})
        self.reportingFns.waitForReportInfoNotification(self.receiver_4_1, {'dealId': deal['dealId'], 'majorVer': 2},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_4_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=CAN, reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors,
                                        reportChecks={'MajorVersion': ['1', '2']})

        self.log.info('Step:13 Party B releases')
        self.receiver_4_1.DealRelease(deal['receiver'], self.receiver_4_1.pd)

        self.log.info('Step: 14 Party A releases')
        self.sender_4_2.DealRelease(deal['senderTransfer'], self.sender_4_2.pd)

        self.log.info('Waiting for Generated ReportInfo notification before checking MSOXML')
        self.reportingFns.waitForReportInfoNotification(self.sender_4_2, {'dealId': deal['dealId'], 'majorVer': 2},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Generated')
        self.reportingFns.waitForReportInfoNotification(self.sender_4_2, {'dealId': deal['dealId'], 'majorVer': 2},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Generated')
        self.reportingFns.waitForReportInfoNotification(self.receiver_4_1, {'dealId': deal['dealId'], 'majorVer': 2},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Generated')
        self.reportingFns.waitForReportInfoNotification(self.receiver_4_1, {'dealId': deal['dealId'], 'majorVer': 2},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Generated')

        if self.doExecuteThisBit:
            # ToDo: Update when more CAN reporting is available.
            # Check mso
            self.log.info('Check MSO XML Baselines for CAN STATE:PTC')
            expected = os.path.join('PyAPI', 'test_CAN_Uniamend_Pending_NonTerminal', 'SenderReports_PTC.xml')
            actual = '{0}.Actual.xml'.format(expected)
            self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:PTC')

        self.log.info('Check MSO XML Baselines for CAN STATE:CONF onBehalfOf partyA')
        expected = os.path.join('PyAPI', 'test_CAN_Uniamend_Pending_NonTerminal', 'SenderReports_CONF.xml')
        actual = '{0}.Actual.xml'.format(expected)
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:CONF',
                                  onBehalfOf='partyA')

        self.log.info('Check MSO XML Baselines for CAN STATE:CONF onBehalfOf partyB')
        expected = os.path.join('PyAPI', 'test_CAN_Uniamend_Pending_NonTerminal', 'ReceiverReports_CONF.xml')
        actual = '{0}.Actual.xml'.format(expected)
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:CONF',
                                  onBehalfOf='partyB')

        # Check report baselines
        self.log.info('Checking report baselines')
        self.reportingFns.waitForReportInfoNotification(self.sender_4_2, {'dealId': deal['dealId'], 'majorVer': 2},
                                                        venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.sender_4_2, {'dealId': deal['dealId'], 'majorVer': 2},
                                                        venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver_4_1, {'dealId': deal['dealId'], 'majorVer': 2},
                                                        venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver_4_1, {'dealId': deal['dealId'], 'majorVer': 2},
                                                        venue=CAN, reportType='STATE:CONF')
        basepath = os.path.join('RATES', 'pyapi', 'test_CAN_Uniamend_Pending_NonTerminal')
        self.reportingFns.compareReportingDetails(self.receiver_4_1, deal['dealId'], venue=CAN,
                                                  baseline=os.path.join(basepath, 'ReceiverReports.csv'))
        self.reportingFns.compareReportingDetails(self.sender_4_2, deal['dealId'], venue=CAN,
                                                  baseline=os.path.join(basepath, 'SenderReports.csv'))

        self.processFns.CloseProgram('sender_4_1')
        self.processFns.CloseProgram('sender_4_2')
        self.processFns.CloseProgram('receiver_4_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml'))
    def test_CAN_YesifCanadaOrRCPToDoNotReport(self, trade):
        """
        Ticket: AREG-212 Find and implement 10 tests to create as Canada Python API tests
        Test Number: 5
        Test Name: 017_API_DAPI_YesifCanadaOrRCPToDoNotReport
        TC Reference: UniAmd_trigger08;UniAmd_trigger10
        Test Description: Exit reports should be triggered when reporting Preference has changed from 'Yes if CANADA'
            or 'Yes if RCP' to 'Do Not Report' at Uniamend
        Product: IRS
        Pre-requisites: Both parties are Canada reportable
            Party B reporting preference  = Yes if canada
            Party A reporting preference = Yes if RCP (RCP)
        """
        # Setup Static for Test
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_Rates_1',
                                                            'test_CAN_YesifCanadaOrRCPToDoNotReport.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_5_1.bic = self.sender_5_1.defaultLE = self.senderLE_5_1.LEBIC
        self.receiver_5_1.bic = self.receiver_5_1.defaultLE = self.receiverLE_5_1.LEBIC
        self.sender_5_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_5_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_5_1')
        self.processFns.Login('receiver_5_1')

        self.log.info('Step:1 From a released deal between Party A and Party B.')
        self.log.info('Submitting new direct deal')
        deal = CompleteDirectDeal(self.sender_5_1, self.receiver_5_1, trade)
        self.log.info('Deal Details: {0}'.format(deal))

        self.log.info('Checking CAN Reports')
        self.reportingFns.waitForReportInfoNotification(self.sender_5_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_5_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.waitForReportInfoNotification(self.receiver_5_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_5_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Step:1.1 Party B uniamends Canada CONF reporting preference to set to "Do Not Report".')
        updateXML = """
            <SinkUpdate>
                <swPrivateData>
                    <swCANReporting>
                        <swReportPTC>Do Not Report</swReportPTC>
                        <swReportCONF>Do Not Report</swReportCONF>
                    </swCANReporting>
                </swPrivateData>
            </SinkUpdate>
            """
        deal['receiver'] = self.receiver_5_1.DealUpdate(deal['receiver'], updateXML)

        self.log.info('Step:1.2 CONF Exit on behalf of Party B should be triggered.')
        self.log.info('Checking CAN Reports')
        self.reportingFns.waitForReportInfoNotification(self.receiver_5_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Requested',
                                                        assetClass='InterestRate', transType='Exit', transMode='New')
        self.reportingFns.assertReports(self.receiver_5_1, deal['dealId'], ['NTR', 'NEX'], reportType='STATE:CONF',
                                        venue=CAN, reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.sender_5_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Step:2 Party A uniamends Canada CONF reporting preference to set to "Do Not Report".')
        updateXML = """
            <SinkUpdate>
                <swPrivateData>
                    <swCANReporting>
                        <swReportPTC>Do Not Report</swReportPTC>
                        <swReportCONF>Do Not Report</swReportCONF>
                    </swCANReporting>
                </swPrivateData>
            </SinkUpdate>
            """
        deal['sender'] = self.sender_5_1.DealUpdate(deal['sender'], updateXML)

        self.log.info('Step:2.1 CONF Exit on behalf of Party A should be triggered.')
        self.log.info('Checking CAN Reports')
        self.reportingFns.waitForReportInfoNotification(self.sender_5_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Requested',
                                                        assetClass='InterestRate', transType='Exit', transMode='New')
        self.reportingFns.assertReports(self.sender_5_1, deal['dealId'], ['NTR', 'NEX'], reportType='STATE:CONF',
                                        venue=CAN, reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.waitForReportInfoNotification(self.receiver_5_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Requested',
                                                        assetClass='InterestRate', transType='Exit', transMode='New')
        self.reportingFns.assertReports(self.receiver_5_1, deal['dealId'], ['NTR', 'NEX'], reportType='STATE:CONF',
                                        venue=CAN, reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        # Check mso
        self.log.info('Check MSO XML Baselines for CAN STATE:CONF onBehalfOf partyA')
        self.reportingFns.waitForReportInfoNotification(self.sender_5_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Generated',
                                                        assetClass='InterestRate', transType='Exit', transMode='New')
        expected = os.path.join('PyAPI', 'test_CAN_YesifCanadaOrRCPToDoNotReport', 'SenderReports_CONF.xml')
        actual = '{0}.Actual.xml'.format(expected)
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:CONF',
                                  onBehalfOf='partyA')

        # Check report baselines
        self.log.info('Checking report baselines')
        self.reportingFns.waitForReportInfoNotification(self.sender_5_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', assetClass='InterestRate',
                                                        transType='Exit', transMode='New')
        self.reportingFns.waitForReportInfoNotification(self.receiver_5_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', assetClass='InterestRate',
                                                        transType='Exit', transMode='New')
        basepath = os.path.join('RATES', 'pyapi', 'test_CAN_YesifCanadaOrRCPToDoNotReport')
        self.reportingFns.compareReportingDetails(self.receiver_5_1, deal['dealId'], venue=CAN,
                                                  baseline=os.path.join(basepath, 'ReceiverReports.csv'))
        self.reportingFns.compareReportingDetails(self.sender_5_1, deal['dealId'], venue=CAN,
                                                  baseline=os.path.join(basepath, 'SenderReports.csv'))

        self.processFns.CloseProgram('sender_5_1')
        self.processFns.CloseProgram('receiver_5_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml'))
    def test_CAN_DoNotReportToYesIfCanadaOrRCP(self, trade):
        """
        Ticket: AREG-212 Find and implement 10 tests to create as Canada Python API tests
        Test Number: 6
        Test Name: 018_API_DAPI_DoNotReportToYesIfCanadaOrRCP
        TC Reference: UniAmd_trigger09;UniAmd_trigger11
        Test Description: New CONF reports should be triggered when reporting Preference are changed from
            'Do Not Report' to 'Yes if Canada' or 'Yes if RCP' at Uniamend
        Product: IRS
        Pre-requisites: Party A is Canada reportable
            Party B reporting preference  = Do Not Report
            Party A reporting preference = Do Not Report (RCP)
        """
        # Setup Static for Test
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_Rates_1',
                                                            'test_CAN_DoNotReportToYesIfCanadaOrRCP.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_6_1.bic = self.sender_6_1.defaultLE = self.senderLE_6_1.LEBIC
        self.receiver_6_1.bic = self.receiver_6_1.defaultLE = self.receiverLE_6_1.LEBIC
        self.sender_6_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_6_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_6_1')
        self.processFns.Login('receiver_6_1')

        self.log.info('Step:1 From a released deal between Party A and Party B.')
        self.log.info('Submitting new direct deal')
        deal = CompleteDirectDeal(self.sender_6_1, self.receiver_6_1, trade)
        self.log.info('Deal Details: {0}'.format(deal))

        self.log.info('Checking CAN Reports')
        self.reportingFns.assertReports(self.sender_6_1, deal['dealId'], [], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.receiver_6_1, deal['dealId'], [], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Step:1.1 Party B uniamends Canada CONF reporting preference to set to "Yes if RCP".')
        updateXML = """
            <SinkUpdate>
                <swPrivateData>
                    <swCANReporting>
                        <swReportPTC>Do Not Report</swReportPTC>
                        <swReportCONF>Yes if RCP</swReportCONF>
                    </swCANReporting>
                </swPrivateData>
            </SinkUpdate>
            """
        deal['receiver'] = self.receiver_6_1.DealUpdate(deal['receiver'], updateXML)

        self.log.info('Step:1.2 No reports should be triggered.')
        self.reportingFns.assertReports(self.sender_6_1, deal['dealId'], [], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.receiver_6_1, deal['dealId'], [], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Step:2 Party B uniamends Canada CONF reporting preference to "Yes if Canada".')
        updateXML = """
            <SinkUpdate>
                <swPrivateData>
                    <swCANReporting>
                        <swReportPTC>Do Not Report</swReportPTC>
                        <swReportCONF>Yes if Canada</swReportCONF>
                    </swCANReporting>
                </swPrivateData>
            </SinkUpdate>
            """
        deal['receiver'] = self.receiver_6_1.DealUpdate(deal['receiver'], updateXML)

        self.log.info('Step:2.1 CONF report should be triggered on behalf of Party B.')
        self.log.info('Checking CAN Reports')
        self.reportingFns.waitForReportInfoNotification(self.receiver_6_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_6_1, deal['dealId'], ['NTR'], reportType='STATE:CONF',
                                        venue=CAN, reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.sender_6_1, deal['dealId'], [], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Step:3 Party A uniamends Canada CONF reporting preference to set to "Yes if RCP".')
        updateXML = """
            <SinkUpdate>
                <swPrivateData>
                    <swCANReporting>
                        <swReportPTC>Do Not Report</swReportPTC>
                        <swReportCONF>Yes if RCP</swReportCONF>
                    </swCANReporting>
                </swPrivateData>
            </SinkUpdate>
            """
        deal['sender'] = self.sender_6_1.DealUpdate(deal['sender'], updateXML)

        self.log.info('Step:3.1 CONF report should be triggered on behalf of Party A.')
        self.log.info('Checking CAN Reports')
        self.reportingFns.waitForReportInfoNotification(self.sender_6_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_6_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.receiver_6_1, deal['dealId'], ['NTR'], reportType='STATE:CONF',
                                        venue=CAN, reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        # Check mso
        self.log.info('Check MSO XML Baselines for CAN STATE:CONF onBehalfOf partyA')
        self.reportingFns.waitForReportInfoNotification(self.sender_6_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Generated')
        expected = os.path.join('PyAPI', 'test_CAN_DoNotReportToYesIfCanadaOrRCP', 'SenderReports_CONF.xml')
        actual = '{0}.Actual.xml'.format(expected)
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:CONF',
                                  onBehalfOf='partyA')

        # Check report baselines
        self.log.info('Checking report baselines')
        self.reportingFns.waitForReportInfoNotification(self.sender_6_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver_6_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF')
        basepath = os.path.join('RATES', 'pyapi', 'test_CAN_DoNotReportToYesIfCanadaOrRCP')
        self.reportingFns.compareReportingDetails(self.receiver_6_1, deal['dealId'], venue=CAN,
                                                  baseline=os.path.join(basepath, 'ReceiverReports.csv'))
        self.reportingFns.compareReportingDetails(self.sender_6_1, deal['dealId'], venue=CAN,
                                                  baseline=os.path.join(basepath, 'SenderReports.csv'))

        self.processFns.CloseProgram('sender_6_1')
        self.processFns.CloseProgram('receiver_6_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml'))
    def test_CAN_CanDeriv(self, trade):
        """
        Ticket: AREG-212 Find and implement 10 tests to create as Canada Python API tests
        Test Number: 7
        Test Name: _API_DAPI2DAPI_CanDeriv
        TC Reference: TCCAN0001;TCCAN0023;TCCAN0038;TCCAN0044;TCCAN0065
        Test Description: Ensure that if a party of the trade has 'Manitoba' as a reportable location, product class is
            Rates and required to report is Yes, Within Jurisdction for Canada should be ticked. Verify that when a
            trade between a party which is a Canadian Reportable and a non-Canadian, the former is the RCP.
            Within Jurisdiction and Canada Regulatory Reportable should always be calculated for every new trade
        Product: IRS
        Pre-requisites: Party A is Canadian Reportable -Derivatives Dealer and Reportable location is Manitoba
            Party B - no reporting set-up; country is FRA
        """
        # Setup Static for Test
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_Rates_1',
                                                            'test_CAN_CanDeriv.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_7_1.bic = self.sender_7_1.defaultLE = self.senderLE_7_1.LEBIC
        self.receiver_7_1.bic = self.receiver_7_1.defaultLE = self.receiverLE_7_1.LEBIC
        self.sender_7_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_7_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_7_1')
        self.processFns.Login('receiver_7_1')

        self.log.info('Step:1 Party A sends an IRS deal to Party B. Deal is successfully sent.')
        self.log.info('Submitting new direct deal')
        deal = CompleteDirectDeal(self.sender_7_1, self.receiver_7_1, trade, submitOnly=True)
        self.log.info('Deal Details: {0}'.format(deal))

        self.log.info('Step:2 Party B picks up the deal. Deal is successfully picked up.')
        deal['receiver'] = self.receiver_7_1.DealPickup(deal['receiver'], self.receiver_7_1.pd)
        self.receiver_7_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'PickedUp'})

        self.log.info('Step:3 Party B affirms the deal. Deal is taken to Done stage.')
        deal['receiver'] = self.receiver_7_1.DealAffirm(deal['receiver'], '', self.receiver_7_1.pd, '')
        deal['receiver'] = self.receiver_7_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})['dvh']
        deal['sender'] = self.sender_7_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})['dvh']

        self.log.info('Step:4 Both parties released the deal. Deal is successfully released.')
        deal['receiver'] = self.receiver_7_1.DealRelease(deal['receiver'], self.receiver_7_1.pd)
        deal['sender'] = self.sender_7_1.DealRelease(deal['sender'], self.sender_7_1.pd)

        self.log.info('Step:5 Party A verify Within Jurisdiction. Within Jurisdiction is ticked')
        swml = self.sender_7_1.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.reportingFns.assertJurisdiction(swml, 'CAN')

        self.log.info('Step:5.1 Party A verify RCP field. RCP is We')
        self.reportingFns.assertRCP(swml, self.sender_7_1.bic, 'CAN')

        self.log.info('Step:5.2 Party A verify reportable location. Reportable location: We = Manitoba; CPTY = blank')
        self.reportingFns.assertReportableLocation(swml, self.sender_7_1.bic, 'CAN', 'CA.MB.MSC')
        self.reportingFns.assertReportableLocation(swml, self.receiver_7_1.bic, 'CAN')

        self.log.info('Step:5.3 Party A verify Regulatory reportable. Regulatory reportable is ticked')
        self.reportingFns.assertRegulatoryReportable(swml, 'CAN', 'true')

        self.log.info('Step:6 Party B verify Within Jurisdiction. Within Jurisdiction is ticked')
        swml = self.receiver_7_1.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])
        self.reportingFns.assertJurisdiction(swml, 'CAN')

        self.log.info('Step:6.1 Party B verify RCP field. RCP is Cpty')
        self.reportingFns.assertRCP(swml, self.sender_7_1.bic, 'CAN')

        self.log.info('Step:6.2 Party B verify reportable location. Reportable location: We= Blank; Cpty=Manitoba')
        self.reportingFns.assertReportableLocation(swml, self.sender_7_1.bic, 'CAN', 'CA.MB.MSC')
        self.reportingFns.assertReportableLocation(swml, self.receiver_7_1.bic, 'CAN')

        self.log.info('Step:6.3 Party B verify regulatory reportable. Regulatory reportable is unticked')
        self.reportingFns.assertRegulatoryReportable(swml, 'CAN', 'false')

        # Check mso
        self.log.info('Check MSO XML Baselines for CAN STATE:CONF onBehalfOf partyA')
        self.reportingFns.waitForReportInfoNotification(self.sender_7_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Generated')
        expected = os.path.join('PyAPI', 'test_CAN_CanDeriv', 'SenderReports_CONF.xml')
        actual = '{0}.Actual.xml'.format(expected)
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:CONF',
                                  onBehalfOf='partyA')

        # Check report baselines
        self.log.info('Checking report baselines')
        self.reportingFns.waitForReportInfoNotification(self.sender_7_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF')
        basepath = os.path.join('RATES', 'pyapi', 'test_CAN_CanDeriv')
        self.reportingFns.compareReportingDetails(self.receiver_7_1, deal['dealId'], venue=CAN,
                                                  baseline=os.path.join(basepath, 'ReceiverReports.csv'))
        self.reportingFns.compareReportingDetails(self.sender_7_1, deal['dealId'], venue=CAN,
                                                  baseline=os.path.join(basepath, 'SenderReports.csv'))

        self.processFns.CloseProgram('sender_7_1')
        self.processFns.CloseProgram('receiver_7_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'zcirs_swdml'))
    def test_CAN_Alloc_LELERCPAgreement(self, trade):
        """
        Ticket: AREG-212 Find and implement 10 tests to create as Canada Python API tests
        Test Number: 8
        Test Name: 002_API_Alloc_LELERCPAgreement
        TC Reference: TCCAN0002;TCCAN0022;TCCAN0033a
        Test Description: Verify that a party is Within Canada jurisdiction if they are set-up to report and are a
            non-Canadian Derivatives Dealer.
        Product: ZCIRS
        Pre-requisites: Ensure that when a party of the trade has 'Quebec' as a reportable
            location and their counterparty is Canadian.
            The LE is setup as Required to Report for 'Canada' Regime and the Asset Class of the trade
            The LE does not have a Reporting Country of 'Canada' setup
            The LE  has a Reporting Classification of 'Derivatives Dealer' setup for 'Canada' Regime and the Asset
                Class of the trade
            The Counterparty LE has a Reporting Country of 'Canada' setup
            Allocation child's RCP should be re-calculated. If an LE-LE RCP agreement, RCP should be the set RCP
            LEA1 Required to report to Canada DD; USA; Quebec
            LEB1 Required to report to Canada Other; CAN; Ontario; LE-LE agreement with LEA1 to be LEB1 as RCP
            LEB2 No regulatory set-up
            LEA2 No regulatory set-up
        """
        # Setup Static for Test
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_Rates_1',
                                                            'test_CAN_Alloc_LELERCPAgreement.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_8_1.bic = self.sender_8_1.defaultLE = self.senderLE_8_1.LEBIC
        self.receiver_8_1.bic = self.receiver_8_1.defaultLE = self.receiverLE_8_1.LEBIC
        #LEA1 = self.senderLE_USA.LEBIC = p1le5
        #LEB1 = self.receiverLE_OTH = p2le5
        #LEA2 = self.senderLE_NOR = p1le6
        #LEB2 = self.receiverLE_NOR = p2le6
        self.sender_8_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_8_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_8_1')
        self.processFns.Login('receiver_8_1')

        # alloc with a 60/40 split - makes it easier to work out child later
        if trade.startswith('{{'):
            trade = trade[2:-2]  # Strip {{}}
        swdml = Parse(open(trade).read())
        notional = GetValues(swdml, "//fpml:notionalStepSchedule/fpml:initialValue")[0]
        alloc1notional = float(notional)/100*60
        alloc2notional = float(notional) - float(alloc1notional)
        self.assertEqual(float(notional), alloc1notional + alloc2notional)

        alloc1 = {'payerLE': self.senderLE_8_1.LEBIC, 'receiverLE': self.receiverLE_8_1.LEBIC, 'amount': alloc1notional}
        alloc2 = {'payerLE': self.senderLE_8_2.LEBIC, 'receiverLE': self.receiverLE_8_2.LEBIC, 'amount': alloc2notional}
        swdml = ReaddressDirectDeal(swdml, self.sender_8_1, self.receiver_8_1)
        swdml = MakeAllocationTradeXml(swdml, [alloc1, alloc2])

        self.log.info('Step:1 Party A sends a ZCIRS allocation to Party B with the following: '
                      'Block  - LEA1 and LEB1, Alloc1 - LEA1 and LEB1, Alloc2 - LEA2 and LEB2')
        self.log.info('Submitting new direct deal')
        deal = CompleteDirectDeal(self.sender_8_1, self.receiver_8_1, swdml, submitOnly=True)
        self.log.info('Deal Details: {0}'.format(deal))

        self.log.info('Step:1.1 Deal is successfully sent.')
        self.sender_8_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Sent'})

        self.log.info('Step:2 Party B picks up and affirms. Deal is taken to Done stage')
        deal['receiver'] = self.receiver_8_1.DealPickup(deal['receiver'], self.receiver_8_1.pd)
        self.receiver_8_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'PickedUp'})
        deal['receiver'] = self.receiver_8_1.DealAffirm(deal['receiver'], '', self.receiver_8_1.pd, '')
        deal['receiver'] = self.receiver_8_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})['dvh']
        deal['sender'] = self.sender_8_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})['dvh']

        self.log.info('Step:2.1 Verify CONF report triggers for Allocated trade')
        self.log.info('Checking CAN Reports')
        self.reportingFns.waitForReportInfoNotification(self.receiver_8_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_8_1, deal['dealId'], ['NTR'], reportType='STATE:CONF',
                                        venue=CAN, reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.waitForReportInfoNotification(self.sender_8_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_8_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Step:3 Both parties released the deal.')
        deal['receiver'] = self.receiver_8_1.DealRelease(deal['receiver'], self.receiver_8_1.pd)
        self.receiver_8_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        deal['sender'] = self.sender_8_1.DealRelease(deal['sender'], self.sender_8_1.pd)
        self.sender_8_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})

        self.log.info('Step:3.1 Allocation children were created.')
        deal['sender'] = self.sender_8_1.waitFor({'dealId': deal['dealId'], 'contractState': 'Allocated',
                                                  'newStateStr': 'Released'})['dvh']
        deal['receiver'] = self.receiver_8_1.waitFor({'dealId': deal['dealId'], 'contractState': 'Allocated',
                                                      'newStateStr': 'Released'})['dvh']
        criteria = {'contractState': 'New-Allocation', 'newStateStr': 'Released',
                    'swAllocatedParentTradeId': deal['dealId']}
        nfs = [self.sender_8_1.waitFor(criteria)['dealId'] for i in xrange(2)]

        self.log.info('Work out which deal id corresponds to which split')
        alloc1deal = dict()
        alloc2deal = dict()
        for dealId in nfs:
            candidate = dict()
            candidate['dealId'] = dealId
            candidate['sender'] = self.sender_8_1.DealGetVersionHandle(candidate['dealId'],
                                                                       swig_pyapi.SWS_LATESTVERSION,
                                                                       swig_pyapi.SWS_LATESTVERSION,
                                                                       swig_pyapi.SWS_MYSIDE)
            candidate['receiver'] = self.receiver_8_1.DealGetVersionHandle(candidate['dealId'],
                                                                           swig_pyapi.SWS_LATESTVERSION,
                                                                           swig_pyapi.SWS_LATESTVERSION,
                                                                           swig_pyapi.SWS_MYSIDE)
            swdml = self.sender_8_1.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, candidate['sender'])
            notional = float(GetValues(swdml, "//fpml:notionalStepSchedule/fpml:initialValue")[0])
            if notional == alloc1notional:
                alloc1deal = candidate
            elif notional == alloc2notional:
                alloc2deal = candidate
            else:
                raise Exception('Candidate notional did not match any expected notionals')

        self.log.info('Step:2.1 Verify CONF report triggers for New-Allocation trade')
        self.log.info('Checking CAN Reports')
        self.reportingFns.waitForReportInfoNotification(self.receiver_8_1, {'dealId': alloc1deal['dealId'],
                                                                            'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_8_1, alloc1deal['dealId'], ['NTR'], reportType='STATE:CONF',
                                        venue=CAN, reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.waitForReportInfoNotification(self.sender_8_1, {'dealId': alloc1deal['dealId'],
                                                                          'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_8_1, alloc1deal['dealId'], ['NTR'], reportType='STATE:CONF',
                                        venue=CAN, reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Step:4 Party A verify the Within jurisdiction of the Allocated trade. Ticked')
        swml = self.sender_8_1.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.reportingFns.assertJurisdiction(swml, 'CAN')

        self.log.info('Step:4.1 Party A verify the RCP of the Allocated trade. Cpty')
        self.reportingFns.assertRCP(swml, self.receiver_8_1.bic, 'CAN')

        self.log.info('Step:4.2 Party A verify the regulatory reportable of the Allocated trade. Ticked')
        self.reportingFns.assertRegulatoryReportable(swml, 'CAN', 'true')

        self.log.info('Step:4.3 Party A verify the reportable location of the Allocated trade. We= Quebec;Cpty=Ontario')
        self.reportingFns.assertReportableLocation(swml, self.sender_8_1.bic, 'CAN', 'CA.QC.AMF')
        self.reportingFns.assertReportableLocation(swml, self.receiver_8_1.bic, 'CAN', 'CA.ON.OSC')

        self.log.info('Step:5 Party B verify the Within jurisdiction of the Allocated trade. Ticked')
        swml = self.receiver_8_1.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])
        self.reportingFns.assertJurisdiction(swml, 'CAN')

        self.log.info('Step:5.1 Party B verify the RCP of the Allocated trade. Cpty')
        self.reportingFns.assertRCP(swml, self.receiver_8_1.bic, 'CAN')

        self.log.info('Step:5.2 Party B verify the regulatory reportable of the Allocated trade. Ticked')
        self.reportingFns.assertRegulatoryReportable(swml, 'CAN', 'true')

        self.log.info('Step:5.3 Party B verify the reportable location of the Allocated trade. We=Ontario;Cpty=Quebec')
        self.reportingFns.assertReportableLocation(swml, self.sender_8_1.bic, 'CAN', 'CA.QC.AMF')
        self.reportingFns.assertReportableLocation(swml, self.receiver_8_1.bic, 'CAN', 'CA.ON.OSC')

        self.log.info('Step:6 Party A verify the Within jurisdiction of the Allocation 1. Ticked')
        swml = self.sender_8_1.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, alloc1deal['sender'])
        self.reportingFns.assertJurisdiction(swml, 'CAN')

        self.log.info('Step:6.1 Party A verify the RCP of the Allocation 1. Cpty')
        self.reportingFns.assertRCP(swml, self.receiver_8_1.bic, 'CAN')

        self.log.info('Step:6.2 Party A verify the regulatory reportable of the Allocation 1. Ticked')
        self.reportingFns.assertRegulatoryReportable(swml, 'CAN', 'true')

        self.log.info('Step:6.3 Party A verify the reportable location of the Allocation 1. We= Quebec;Cpty=Ontario')
        self.reportingFns.assertReportableLocation(swml, self.sender_8_1.bic, 'CAN', 'CA.QC.AMF')
        self.reportingFns.assertReportableLocation(swml, self.receiver_8_1.bic, 'CAN', 'CA.ON.OSC')

        self.log.info('Step:7 Party B verify the Within jurisdiction of the Allocation 1. Ticked')
        swml = self.receiver_8_1.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, alloc1deal['receiver'])
        self.reportingFns.assertJurisdiction(swml, 'CAN')

        self.log.info('Step:7.1 Party B verify the RCP of the Allocation 1. Cpty')
        self.reportingFns.assertRCP(swml, self.receiver_8_1.bic, 'CAN')

        self.log.info('Step:7.2 Party B verify the regulatory reportable of the Allocation 1. Ticked')
        self.reportingFns.assertRegulatoryReportable(swml, 'CAN', 'true')

        self.log.info('Step:7.3 Party B verify the reportable location of the Allocation 1. We= blank;Cpty=Quebec')
        self.reportingFns.assertReportableLocation(swml, self.sender_8_1.bic, 'CAN', 'CA.QC.AMF')
        self.reportingFns.assertReportableLocation(swml, self.receiver_8_1.bic, 'CAN', 'CA.ON.OSC')

        self.log.info('Step:8 Party A verify the Within jurisdiction of the Allocation 2. Unticked')
        swml = self.sender_8_1.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, alloc2deal['sender'])
        self.reportingFns.assertJurisdiction(swml, 'CAN', False)

        self.log.info('Step:8.1 Party A verify the RCP of the Allocation 2. Blank')
        self.reportingFns.assertRCP(swml, self.sender_8_1.bic, 'CAN', False)

        self.log.info('Step:8.2 Party A verify the regulatory reportable of the Allocation 2. Unticked')
        self.reportingFns.assertRegulatoryReportable(swml, 'CAN', False)

        self.log.info('Step:8.3 Party A verify the reportable location of the Allocation 2. We=blank;Cpty=blank')
        self.reportingFns.assertReportableLocation(swml, self.sender_8_1.bic, 'CAN')
        self.reportingFns.assertReportableLocation(swml, self.receiver_8_1.bic, 'CAN')

        self.log.info('Step:9 Party B verify the Within jurisdiction of the Allocation 2. Unticked')
        swml = self.receiver_8_1.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, alloc2deal['receiver'])
        self.reportingFns.assertJurisdiction(swml, 'CAN', False)

        self.log.info('Step:9.1 Party B verify the RCP of the Allocation 2. Blank')
        self.reportingFns.assertRCP(swml, self.sender_8_1.bic, 'CAN', False)

        self.log.info('Step:9.2 Party B verify the regulatory reportable of the Allocation 2. Unticked')
        self.reportingFns.assertRegulatoryReportable(swml, 'CAN', False)

        self.log.info('Step:9.3 Party B verify the reportable location of the Allocation 2. We=blank;Cpty=Quebec')
        self.reportingFns.assertReportableLocation(swml, self.sender_8_1.bic, 'CAN')
        self.reportingFns.assertReportableLocation(swml, self.receiver_8_1.bic, 'CAN')

        # Check mso
        self.log.info('Check MSO XML Baselines for CAN STATE:CONF onBehalfOf partyA for Allocated trade')
        self.reportingFns.waitForReportInfoNotification(self.sender_8_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Generated')
        expected = os.path.join('PyAPI', 'test_CAN_Alloc_LELERCPAgreement', 'Allocated_SenderReports_CONF.xml')
        actual = '{0}.Actual.xml'.format(expected)
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:CONF',
                                  onBehalfOf='partyA')

        self.log.info('Check MSO XML Baselines for CAN STATE:CONF onBehalfOf partyB for Allocated trade')
        self.reportingFns.waitForReportInfoNotification(self.receiver_8_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Generated')
        expected = os.path.join('PyAPI', 'test_CAN_Alloc_LELERCPAgreement', 'Allocated_ReceiverReports_CONF.xml')
        actual = '{0}.Actual.xml'.format(expected)
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:CONF',
                                  onBehalfOf='partyB')

        # Check report baselines
        self.log.info('Checking report baselines for Allocated trade')
        self.reportingFns.waitForReportInfoNotification(self.sender_8_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.sender_8_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver_8_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver_8_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF')
        basepath = os.path.join('RATES', 'pyapi', 'test_CAN_Alloc_LELERCPAgreement')
        self.reportingFns.compareReportingDetails(self.receiver_8_1, deal['dealId'], venue=CAN,
                                                  baseline=os.path.join(basepath, 'Allocated_ReceiverReports.csv'))
        self.reportingFns.compareReportingDetails(self.sender_8_1, deal['dealId'], venue=CAN,
                                                  baseline=os.path.join(basepath, 'Allocated_SenderReports.csv'))

        self.log.info('Check MSO XML Baselines for CAN STATE:CONF onBehalfOf partyA for New-Allocation trade')
        self.reportingFns.waitForReportInfoNotification(self.sender_8_1, {'dealId': alloc1deal['dealId'],
                                                                          'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Generated')
        expected = os.path.join('PyAPI', 'test_CAN_Alloc_LELERCPAgreement', 'NewAllocation_SenderReports_CONF.xml')
        actual = '{0}.Actual.xml'.format(expected)
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:CONF',
                                  onBehalfOf='partyA')

        self.log.info('Check MSO XML Baselines for CAN STATE:CONF onBehalfOf partyB for New-Allocation trade')
        self.reportingFns.waitForReportInfoNotification(self.receiver_8_1, {'dealId': alloc1deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Generated')
        expected = os.path.join('PyAPI', 'test_CAN_Alloc_LELERCPAgreement', 'NewAllocation_ReceiverReports_CONF.xml')
        actual = '{0}.Actual.xml'.format(expected)
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:CONF',
                                  onBehalfOf='partyB')

        # Check report baselines
        self.log.info('Checking report baselines for New-Allocation trade')
        self.reportingFns.waitForReportInfoNotification(self.sender_8_1, {'dealId': alloc1deal['dealId'],
                                                                          'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.sender_8_1, {'dealId': alloc1deal['dealId'],
                                                                          'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver_8_1, {'dealId': alloc1deal['dealId'],
                                                                            'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver_8_1, {'dealId': alloc1deal['dealId'],
                                                                            'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF')
        basepath = os.path.join('RATES', 'pyapi', 'test_CAN_Alloc_LELERCPAgreement')
        self.reportingFns.compareReportingDetails(self.receiver_8_1, alloc1deal['dealId'], venue=CAN,
                                                  baseline=os.path.join(basepath, 'NewAllocation_ReceiverReports.csv'))
        self.reportingFns.compareReportingDetails(self.sender_8_1, alloc1deal['dealId'], venue=CAN,
                                                  baseline=os.path.join(basepath, 'NewAllocation_SenderReports.csv'))

        self.processFns.CloseProgram('sender_8_1')
        self.processFns.CloseProgram('receiver_8_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'cfl_swdml'))
    def test_CAN_Amendment_WJ_FalseToTrue(self, trade):
        """
        Ticket: AREG-212 Find and implement 10 tests to create as Canada Python API tests
        Test Number: 9
        Test Name: 003_API_Amendment_WJ_FalseToTrue
        TC Reference: TCCAN0011;TCCAN0025;TCCAN0038;TCCAN0042;TCCAN0071;TCCAN0072
        Test Description: Verify that when a trade should be default to be out of Jurisdiction for Canada regime but
            trade is submitted with swObligatoryReporting to True. Within Jurisdiction should not be re-calculated when
            trade is bi-laterally amended (not LE). Ensure that party with CFTC MSP classification is the Reporting
            Counterparty if there is no LE pair RCP agreeement, Cpty is not Derivatives dealer nor CFTC SD.
            Regulatory Reportable should be set to true when value is not supplied.
        Product: CapFloor
        Pre-requisites: Party A - Country is Canada but not Canadian reportable; Ontario
            party B - Country is USA and classification is MSP; Quebec
        """
        # Setup Static for Test
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_Rates_1',
                                                            'test_CAN_Amendment_WJ_FalseToTrue.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_9_1.bic = self.sender_9_1.defaultLE = self.senderLE_9_1.LEBIC
        self.receiver_9_1.bic = self.receiver_9_1.defaultLE = self.receiverLE_9_1.LEBIC

        self.sender_9_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_9_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_9_1')
        self.processFns.Login('receiver_9_1')

        self.log.info('Step:1 Party A submits a CapFloor to Party B where swObligatoryReporting is set to True.')

        def override_oblig_reporting(swdml):
            swdmlCAN = swTradeEventReportingDetails(swReportingRegimeInformation(swJurisdiction='CAN',
                                                                                 swObligatoryReporting=True))
            swdml = RemoveNode(swdml, '//swml:swTradeEventReportingDetails')
            swdml = ImportFragmentAfter(swdml, '//swml:swLongFormTrade', swdmlCAN, namespace='swml')

            xpath = self.reportingFns.swObligatoryReporting.format(regime='CAN')
            swdml = SetValue(swdml, xpath, 'true')
            return swdml

        self.log.info('Submitting new direct deal')
        deal = CompleteDirectDeal(self.sender_9_1, self.receiver_9_1, trade, submitOnly=True,
                                  override=lambda swdml: override_oblig_reporting(swdml))
        self.log.info('Deal Details: {0}'.format(deal))

        self.log.info('Step:1.1 Deal is successfully sent.')
        self.sender_9_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})

        self.log.info('Step:2 Party B picks up the deal and affirm with regulatory reportable sets to True.')
        deal['receiver'] = self.receiver_9_1.DealPickup(deal['receiver'], self.receiver_9_1.pd)
        self.receiver_9_1.pd_reg_reportable = """
            <PrivateData>
                <swTradingBookId>Book1</swTradingBookId>
                <swCANReporting>
                    <swRegulatoryReportable>true</swRegulatoryReportable>
                </swCANReporting>
            </PrivateData>
        """
        deal['receiver'] = self.receiver_9_1.DealAffirm(deal['receiver'], '', self.receiver_9_1.pd_reg_reportable, '')

        self.log.info('Step:2.1 Deal is taken to Done.')
        deal['receiver'] = self.receiver_9_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})['dvh']
        deal['sender'] = self.sender_9_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})['dvh']

        self.log.info('Step:3 Both parties released the deal. Deal is successfully released.')
        deal['receiver'] = self.receiver_9_1.DealRelease(deal['receiver'], self.receiver_9_1.pd)
        self.receiver_9_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        deal['sender'] = self.sender_9_1.DealRelease(deal['sender'], self.sender_9_1.pd)
        self.sender_9_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})

        self.log.info('Step:4 Party A verify Within Jurisdiction. Ticked')
        swml = self.sender_9_1.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.reportingFns.assertJurisdiction(swml, 'CAN')

        self.log.info('Step:4.1 Party A verify Regulatory Reportable. Ticked')
        self.reportingFns.assertRegulatoryReportable(swml, 'CAN', 'true')

        self.log.info('Step:4.2 Party A verify Reporting Counterparty. Cpty')
        self.reportingFns.assertRCP(swml, self.receiver_9_1.bic, 'CAN')

        self.log.info('Step:5 Party B verify Regulatory Reportable. Ticked')
        swml = self.receiver_9_1.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])
        self.reportingFns.assertRegulatoryReportable(swml, 'CAN', 'true')

        self.log.info('Step:6 Party A sends an amendment without swObligatoryReporting.')
        deal = CompleteAmendment(self.sender_9_1, self.receiver_9_1, deal['sender'], trade, submitOnly=True)

        self.log.info('Step:7 Party B picks up and affirms the deal. Deal is successfully picked up and affirmed.')
        deal['receiver'] = self.receiver_9_1.DealPickup(deal['receiver'], self.receiver_9_1.pd)
        deal['receiver'] = self.receiver_9_1.DealAffirm(deal['receiver'], '', self.receiver_9_1.pd_reg_reportable, '')

        self.log.info('Step:8 Both parties released the deal. Deal is successfully released.')
        deal['receiver'] = self.receiver_9_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})['dvh']
        deal['receiver'] = self.receiver_9_1.DealRelease(deal['receiver'], self.receiver_9_1.pd)
        self.receiver_9_1.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Released'})
        deal['sender'] = self.sender_9_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})['dvh']
        deal['sender'] = self.sender_9_1.DealRelease(deal['sender'], self.sender_9_1.pd)
        self.sender_9_1.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newStateStr': 'Released'})

        self.log.info('Step:9 Party B verify Within Jurisdiction. Ticked')
        swml = self.receiver_9_1.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])
        self.reportingFns.assertJurisdiction(swml, 'CAN')

        self.log.info('Step:9.1 Party B verify Regulatory Reportable. Ticked')
        self.reportingFns.assertRegulatoryReportable(swml, 'CAN', 'true')

        self.log.info('Step: 9.2 Party B verify Reporting Counterparty. We')
        self.reportingFns.assertRCP(swml, self.receiver_9_1.bic, 'CAN')

        self.log.info('Step: 10 Party A verify Regulatory Reportable. True')
        swml = self.sender_9_1.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.reportingFns.assertRegulatoryReportable(swml, 'CAN', 'true')

        # No reports are actually generated so no checking of MSO XML or baselines

        self.processFns.CloseProgram('sender_9_1')
        self.processFns.CloseProgram('receiver_9_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'ccirs_swdml'))
    def test_CAN_Cancel_WJ_TrueToFalse(self, trade):
        """
        Ticket: AREG-212 Find and implement 10 tests to create as Canada Python API tests
        Test Number: 10
        Test Name: 004_API_Cancel_WJ_TrueToFalse
        TC Reference: TCCAN0012;TCCAN0045
        Test Description: Verify that when value for Canada Within Jurisdiction is supplied upon submission where
            default value is True but supplied with False, the value should not be re-calculated. Regulatory Reportable
            should be set to False for both parties
        Product: CCIRS
        Pre-requisites: party A and Party B are Canada Reportable
        """
        # Setup Static for Test
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_Rates_1',
                                                            'test_CAN_Cancel_WJ_TrueToFalse.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_10_1.bic = self.sender_10_1.defaultLE = self.senderLE_10_1.LEBIC
        self.receiver_10_1.bic = self.receiver_10_1.defaultLE = self.receiverLE_10_1.LEBIC
        self.sender_10_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_10_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_10_1')
        self.processFns.Login('receiver_10_1')

        self.log.info('Step:1 Party A sends a CCIRS deal to Party B	Deal is successfully sent.')
        self.log.info('Submitting new direct deal')
        deal = CompleteDirectDeal(self.sender_10_1, self.receiver_10_1, trade, submitOnly=True)
        self.log.info('Deal Details: {0}'.format(deal))

        def override_oblig_reporting(swdml):
            swdmlCAN = swTradeEventReportingDetails(swReportingRegimeInformation(swJurisdiction='CAN',
                                                                                 swObligatoryReporting=False))
            swdml = RemoveNode(swdml, '//swml:swTradeEventReportingDetails')
            swdml = ImportFragmentAfter(swdml, '//swml:swLongFormTrade', swdmlCAN, namespace='swml')

            xpath = self.reportingFns.swObligatoryReporting.format(regime='CAN')
            swdml = SetValue(swdml, xpath, 'false')
            return swdml

        self.log.info('Step:2 Party B picks up and affirm with swObiligatoryReporting for Canada set to False.')
        deal['receiver'] = self.receiver_10_1.DealPickup(deal['receiver'], self.receiver_10_1.pd)
        swdml = self.receiver_10_1.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])
        swdml = override_oblig_reporting(swdml)

        deal['receiver'] = self.receiver_10_1.DealAffirm(deal['receiver'], swdml, self.receiver_10_1.pd, '')

        self.log.info('Step:2.1 Deal is successfully affirmed.')
        self.receiver_10_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Affirm'})

        self.log.info('Step:3 Party A re-affirms the deal. Deal is taken to Done stage.')
        deal['sender'] = self.sender_10_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'majorVer': 1,
                                                   'newState': swig_pyapi.SWDS_AwaitingMyAction,
                                                   'newStateStr': 'Pending'})['dvh']
        self.sender_10_1.DealAffirm(deal['sender'], '', self.sender_10_1.pd, '')
        deal['receiver'] = self.receiver_10_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})['dvh']
        deal['sender'] = self.sender_10_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})['dvh']

        self.log.info('Step:4 Both parties released the deal. Deal is successfully released.')
        deal['receiver'] = self.receiver_10_1.DealRelease(deal['receiver'], self.receiver_10_1.pd)
        self.receiver_10_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})
        deal['sender'] = self.sender_10_1.DealRelease(deal['sender'], self.sender_10_1.pd)
        self.sender_10_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})

        self.log.info('Step:5 Party A checks Regulatory Reportable value. Unticked')
        swml = self.sender_10_1.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.reportingFns.assertRegulatoryReportable(swml, 'CAN', False)

        self.log.info('Step:5.1 Party B checks Regulatory Reportable value. Unticked')
        swml = self.receiver_10_1.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])
        self.reportingFns.assertRegulatoryReportable(swml, 'CAN', False)

        self.log.info('Step:6 Party B submits cancellation.')
        cancel = dict()

        def _getCancellationXmlNoFee():
            return """<cancellation xmlns="http://www.fpml.org/2005/FpML-4-2"
                        xmlns:dsig="http://www.w3.org/2000/09/xmldsig#"
                        xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
                        xsi:schemaLocation=" http://www.fpml.org/2005/FpML-4-2 Cancellation.xsd">
                          <swModificationTradeDate>2012-01-24</swModificationTradeDate>
                          <swModificationEffectiveDate>2012-01-24</swModificationEffectiveDate>
                      </cancellation>"""

        cancel['sender'] = self.receiver_10_1.SubmitCancellation(deal['receiver'], _getCancellationXmlNoFee(),
                                                                 self.receiver_10_1.pd, self.sender_10_1, 'cancel')
        cancel['dealId'] = deal['dealId']
        self.log.info('Deal Details: {0}'.format(cancel))

        self.log.info('Step:6.1 Party A picks up and affirms the deal. Deal is taken to Done stage.')
        cancel['receiver'] = self.sender_10_1.waitFor({'dealId': cancel['dealId'], 'contractState': 'Cancelled',
                                                       'newState': swig_pyapi.SWDS_PendingDirectDealWithMe,
                                                       'newStateStr': 'Pending'})['dvh']
        cancel['receiver'] = self.sender_10_1.DealPickup(cancel['receiver'], self.sender_10_1.pd)
        self.sender_10_1.DealAffirm(cancel['receiver'], '', self.sender_10_1.pd, '')
        cancel['sender'] = self.receiver_10_1.waitFor({'dealId': cancel['dealId'], 'contractState': 'Cancelled',
                                                       'newStateStr': 'Done'})['dvh']
        cancel['receiver'] = self.sender_10_1.waitFor({'dealId': cancel['dealId'], 'contractState': 'Cancelled',
                                                       'newStateStr': 'Done'})['dvh']

        self.log.info('Step:7 Both parties released the deal. Deal is successfully released.')
        cancel['sender'] = self.receiver_10_1.DealRelease(cancel['sender'], self.receiver_10_1.pd)
        self.receiver_10_1.waitFor({'dealId': cancel['dealId'], 'contractState': 'Cancelled',
                                    'newStateStr': 'Released'})
        cancel['receiver'] = self.sender_10_1.DealRelease(cancel['receiver'], self.sender_10_1.pd)
        self.sender_10_1.waitFor({'dealId': cancel['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Released'})

        self.log.info('Step:8 Party A checks Within Jurisdiction. False')
        swmlA = self.sender_10_1.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, cancel['receiver'])
        self.reportingFns.assertJurisdiction(swmlA, 'CAN', False)

        self.log.info('Step:8.1 Party B checks Within Jurisdiction. False')
        swmlB = self.receiver_10_1.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, cancel['sender'])
        self.reportingFns.assertJurisdiction(swmlB, 'CAN', False)

        self.log.info('Step:9 Party A checks Regulatory Reportable. False')
        self.reportingFns.assertRegulatoryReportable(swmlA, 'CAN', False)

        self.log.info('Step:9.1 Party B checks Regulatory Reportable. False')
        self.reportingFns.assertRegulatoryReportable(swmlB, 'CAN', False)

        self.processFns.CloseProgram('sender_10_1')
        self.processFns.CloseProgram('receiver_10_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml_42'))
    def test_CAN_Cancel_1(self, trade):
        """
        Test a cancellation of a direct deal
        AREG-194: Python: Duplicate ESMA reporting test cases for use with Canada
        """
        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_11_1.bic = self.sender_11_1.defaultLE = self.senderLE_11_1.LEBIC
        self.receiver_11_1.bic = self.receiver_11_1.defaultLE = self.receiverLE_11_1.LEBIC
        self.sender_11_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_11_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.ExecutePermissionFile(RunPermFile=[os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_Rates_1',
                                                                        'test_CAN_Cancel_1.txt'),])
        self.processFns.Login('sender_11_1')
        self.processFns.Login('receiver_11_1')

        # New deal to released
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.sender_11_1, self.receiver_11_1, trade)
        self.log.info('Deal Details: {0}'.format(deal))

        # waitFor completed reports
        self.log.info('Waiting for completed reports for Major 1')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        if self.doExecuteThisBit:
            self.reportingFns.waitForReportInfoNotification(self.sender_11_1, notifCrit, venue=CAN,
                                                            reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_11_1, notifCrit, venue=CAN, reportType='STATE:CONF')

        # cancellation
        self.log.info('Submitting cancellation of new direct deal')
        cancelFee = MakeCancellationFee(123, 'GBP', '2013-01-21', 'GBLO')
        deal['sender_11_1'] = self.sender_11_1.SubmitCancellation(deal['sender'], cancelFee, self.sender_11_1.pd,
                                                                  self.receiver_11_1, 'cancel msg')

        if self.doExecuteThisBit:
            # check reports
            self.log.info('Checking for CAN STATE:PTC report triggers')
            notifCrit = {'dealId':   deal['dealId'],
                         'majorVer': 1}
            self.reportingFns.waitForReportInfoNotification(self.sender_11_1, notifCrit, venue=CAN,
                                                            reportType='STATE:PTC', reportStatus='Requested')
            self.reportingFns.assertReports(self.sender_11_1, deal['dealId'], ['NTR'], reportType='STATE:PTC',
                                            venue=CAN, reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
            self.reportingFns.assertReports(self.receiver_11_1, deal['dealId'], [], reportType='STATE:PTC', venue=CAN,
                                            reportStatus='Requested')

        # affirm cancellation
        self.log.info('Affirming cancellation')
        deal['receiver_11_1'] = self.receiver_11_1.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled',
                                                            'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']
        deal['receiver_11_1'] = self.receiver_11_1.DealPickup(deal['receiver_11_1'], self.receiver_11_1.pd)
        deal['receiver_11_1'] = self.receiver_11_1.DealAffirm(deal['receiver_11_1'], '', self.receiver_11_1.pd, '')
        deal['sender_11_1'] = self.sender_11_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done',
                                                        'contractState': 'Cancelled',
                                                        'newState': swig_pyapi.SWDS_AffirmedDeal})['dvh']
        deal['receiver_11_1'] = self.receiver_11_1.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled',
                                                            'newStateStr': 'Done'})['dvh']

        # check reports
        self.log.info('Checking for CAN STATE:CONF triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        for who in [self.sender_11_1, self.receiver_11_1]:
            self.reportingFns.waitForReportInfoNotification(who, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                            reportStatus='Requested')
            self.reportingFns.waitForReportInfoNotification(who, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                            reportStatus='Requested')

            reportChecks = {'MajorVersion': ['1',            '2'],
                            'AssetClass':   ['InterestRate', 'InterestRate'],
                            'Verification': ['Electronic',   'Electronic'],
                            'EventID':      ['',             'MWMV2']}
            self.reportingFns.assertReports(who, deal['dealId'], ['NTR', 'NEX'], reportType='STATE:CONF',
                                            venue=CAN, reportChecks=reportChecks, reportStatus='Requested',
                                            checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Releasing cancelled trade')
        deal['sender_11_1'] = self.sender_11_1.DealRelease(deal['sender_11_1'], self.sender_11_1.pd)
        deal['receiver_11_1'] = self.receiver_11_1.DealRelease(deal['receiver_11_1'], self.receiver_11_1.pd)

        self.log.info('Waiting for completed reports for Major 2')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        for who in [self.sender_11_1, self.receiver_11_1]:
            self.reportingFns.waitForReportInfoNotification(who, notifCrit, venue=CAN, reportType='STATE:CONF')
            self.reportingFns.waitForReportInfoNotification(who, notifCrit, venue=CAN, reportType='STATE:CONF')

        # baseline comparisons
        self.log.info('Comparing report baselines')
        for name, who in [('Sender', self.sender_11_1),
                          ('Receiver', self.receiver_11_1)]:
            baseline = os.path.join('RATES', 'pyapi', 'test_CAN_Cancel_1', '{0}_Cancel.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=CAN, baseline=baseline)

        self.log.info('Check MSO XML Baselines for CAN STATE:CONF onBehalfOf partyA')
        expected = os.path.join('PyAPI', 'test_CAN_Cancel_1', 'SenderReports_CONF.xml')
        actual = '{0}.Actual.xml'.format(expected)
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:CONF',
                                  onBehalfOf='partyA')

        self.processFns.CloseProgram('sender_11_1')
        self.processFns.CloseProgram('receiver_11_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml'))
    def test_CAN_AmendPartialTermination_1(self, trade):
        """
        Test amendment (PartialTermination)
        AREG-194: Python: Duplicate ESMA reporting test cases for use with Canada
        """
        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.sender_12_1.bic = self.sender_12_1.defaultLE = self.senderLE_12_1.LEBIC
        self.receiver_12_1.bic = self.receiver_12_1.defaultLE = self.receiverLE_12_1.LEBIC
        self.sender_12_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_12_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.ExecutePermissionFile(RunPermFile=[os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_Rates_1',
                                                                        'test_CAN_AmendPartialTermination_1.txt'),])

        self.processFns.Login('sender_12_1')
        self.processFns.Login('receiver_12_1')

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.sender_12_1, self.receiver_12_1, trade)
        self.log.info('Deal Details: {0}'.format(deal))

        """waitFor completed reports"""
        self.log.info('Waiting for completed reports for Major 1')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        # self.reportingFns.waitForReportInfoNotification(self.sender_12_1, notifCrit, venue=CAN, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_12_1, notifCrit, venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver_12_1, notifCrit, venue=CAN,
                                                        reportType='STATE:CONF')

        """amendment (partial termination)"""
        values = {'//fpml:swapStream[1]//fpml:notionalStepSchedule/fpml:initialValue': 10000,
                  '//fpml:swapStream[2]//fpml:notionalStepSchedule/fpml:initialValue': 10000,
                  '//swml:swExtendedTradeDetails/swml:swAmendmentType': 'PartialTermination'}
        self.log.info('Submitting partial termination amendment')
        deal = CompleteAmendment(self.sender_12_1, self.receiver_12_1, deal['sender'], trade, submitOnly=True,
                                 override=values)
        self.log.info('Deal Details: {0}'.format(deal))

        """check reports"""
        if self.doExecuteThisBit:
            self.log.info('Checking for CAN STATE:PTC report triggers')
            notifCrit = {'dealId':   deal['dealId'],
                         'majorVer': 2}
            self.reportingFns.waitForReportInfoNotification(self.sender_12_1, notifCrit, venue=CAN,
                                                            reportType='STATE:PTC', reportStatus='Requested')
            self.reportingFns.assertReports(self.sender_12_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:PTC',
                                            venue=CAN, reportChecks={'MajorVersion': ['1', '2']},
                                            reportStatus='Requested')
            self.reportingFns.assertReports(self.receiver_12_1, deal['dealId'], [], reportType='STATE:PTC', venue=CAN,
                                            reportStatus='Requested')

        """affirm amendment"""
        self.log.info('Affirming amendment')
        deal['receiver_12_1'] = self.receiver_12_1.DealPickup(deal['receiver'], self.receiver_12_1.pd)
        deal['receiver_12_1'] = self.receiver_12_1.DealAffirm(deal['receiver_12_1'], '', self.receiver_12_1.pd, '')
        deal['sender_12_1'] = self.sender_12_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done',
                                                        'contractState': 'Amended',
                                                        'newState': swig_pyapi.SWDS_AffirmedDeal})['dvh']
        deal['receiver_12_1'] = self.receiver_12_1.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended',
                                                            'newStateStr': 'Done'})['dvh']

        """check reports"""
        self.log.info('Checking for CAN STATE:CONF report triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        reportChecks = {'MajorVersion': ['1',            '2'],
                        'AssetClass':   ['InterestRate', 'InterestRate'],
                        'Verification': ['Electronic',   'Electronic'],
                        'EventID':      ['',             'MWMV2']}
        for who in [self.sender_12_1, self.receiver_12_1]:
            self.reportingFns.waitForReportInfoNotification(who, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                            reportStatus='Requested')
            self.reportingFns.assertReports(who, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF', venue=CAN,
                                            reportChecks=reportChecks, reportStatus='Requested',
                                            checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Releasing amended trade')
        deal['sender_12_1'] = self.sender_12_1.DealRelease(deal['sender_12_1'], self.sender_12_1.pd)
        deal['receiver_12_1'] = self.receiver_12_1.DealRelease(deal['receiver_12_1'], self.receiver_12_1.pd)

        self.log.info('Waiting for completed Reports for Major 2')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        for who in [self.sender_12_1, self.receiver_12_1]:
            #self.reportingFns.waitForReportInfoNotification(who, notifCrit, venue=CAN, reportType='STATE:PTC')
            self.reportingFns.waitForReportInfoNotification(who, notifCrit, venue=CAN, reportType='STATE:CONF')
            self.reportingFns.waitForReportInfoNotification(who, notifCrit, venue=CAN, reportType='STATE:CONF')

        """baseline comparisons"""
        self.log.info('Comparing report baselines')
        for name, who in [('Sender', self.sender_12_1),
                          ('Receiver', self.receiver_12_1)]:
            baseline = os.path.join('RATES', 'pyapi', 'test_CAN_AmendPartialTermination_1',
                                    '{0}_PartialTerm.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=CAN, baseline=baseline)

        self.log.info('Check MSO XML Baselines for CAN STATE:CONF onBehalfOf partyA')
        expected = os.path.join('PyAPI', 'test_CAN_AmendPartialTermination_1', 'SenderReports_CONF.xml')
        actual = '{0}.Actual.xml'.format(expected)
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:CONF',
                                  onBehalfOf='partyA')

        self.processFns.CloseProgram('sender_12_1')
        self.processFns.CloseProgram('receiver_12_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml'), action=['B_PkupWdraw', 'B_Reject', 'A_Wdraw'])
    def test_CAN_RejectWithdraw_1(self, trade, action):
        """
        AREG-194: Python: Duplicate ESMA reporting test cases for use with Canada
        Duplicate of TSF-6346: ESMA: Rates - Reject/Withdraw test in pyapi
        """
        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.sender_13_1.bic = self.sender_13_1.defaultLE = self.senderLE_13_1.LEBIC
        self.receiver_13_1.bic = self.receiver_13_1.defaultLE = self.receiverLE_13_1.LEBIC
        self.sender_13_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_13_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.ExecutePermissionFile(RunPermFile=[os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_Rates_1',
                                                                        'test_CAN_RejectWithdraw_1.txt'),])

        self.processFns.Login('sender_13_1')
        self.processFns.Login('receiver_13_1')

        """New deal to released"""
        self.log.info('Submitting new direct deal')
        deal = CompleteDirectDeal(self.sender_13_1, self.receiver_13_1, trade, submitOnly=True)
        self.log.info('Deal Details: {0}'.format(deal))

        """check reports"""
        if self.doExecuteThisBit:
            self.log.info('Checking for CAN STATE:PTC report triggers')
            notifCrit = {'dealId':   deal['dealId'],
                         'majorVer': 1}
            self.reportingFns.waitForReportInfoNotification(self.sender_13_1, notifCrit, venue=CAN,
                                                            reportType='STATE:PTC', reportStatus='Requested')
            self.reportingFns.assertReports(self.sender_13_1, deal['dealId'], ['NTR'], reportType='STATE:PTC',
                                            venue=CAN, reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
            self.reportingFns.assertReports(self.receiver_13_1, deal['dealId'], [], reportType='STATE:PTC', venue=CAN,
                                            reportStatus='Requested')

        """Reject/withdraw"""
        self.log.info('Performing action: {0}'.format(action))
        if action == 'B_PkupWdraw':
            deal['receiver_13_1'] = self.receiver_13_1.DealPickup(deal['receiver'], self.receiver_13_1.pd)
            deal['receiver_13_1'] = self.receiver_13_1.DealWithdraw(deal['receiver_13_1'])
            self.sender_13_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Withdrawn', 'contractState': 'New'})
            deal['sender_13_1'] = self.sender_13_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Cancelled'})['dvh']
            deal['sender_13_1'] = self.sender_13_1.DealAcknowledge(deal['sender_13_1'])
        if action == 'B_Reject':
            deal['receiver_13_1'] = self.receiver_13_1.DealReject(deal['receiver'], "Rejected")
            self.sender_13_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Withdrawn', 'contractState': 'New'})
            deal['sender_13_1'] = self.sender_13_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Cancelled'})['dvh']
            deal['sender_13_1'] = self.sender_13_1.DealAcknowledge(deal['sender_13_1'])
        if action == 'A_Wdraw':
            deal['sender_13_1'] = self.sender_13_1.DealWithdraw(deal['sender'])
            self.sender_13_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Withdrawn', 'contractState': 'New'})

        """check reports"""
        if self.doExecuteThisBit:
            self.log.info('Checking for CAN STATE:PTC report triggers')
            notifCrit = {'dealId':   deal['dealId'],
                         'majorVer': 1}
            self.reportingFns.waitForReportInfoNotification(self.sender_13_1, notifCrit, venue=CAN,
                                                            reportType='STATE:PTC', reportStatus='Requested',
                                                            assetClass='InterestRate', transType='Trade',
                                                            transMode='Cancel')
            self.reportingFns.assertReports(self.sender_13_1, deal['dealId'], ['NTR', 'CTR'], reportType='STATE:PTC',
                                            venue=CAN, reportChecks={'MajorVersion': ['1', '1']},
                                            reportStatus='Requested')
            self.reportingFns.assertReports(self.receiver_13_1, deal['dealId'], [], reportType='STATE:PTC', venue=CAN,
                                            reportStatus='Requested')

        self.log.info('Checking for CAN STATE:CONF report triggers')
        self.reportingFns.assertReports(self.sender_13_1, deal['dealId'], [], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.receiver_13_1, deal['dealId'], [], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        if self.doExecuteThisBit:
            self.log.info('Waiting for Completed reports before proceeding')
            notifCrit = {'dealId':   deal['dealId'],
                         'majorVer': 1}
            self.reportingFns.waitForReportInfoNotification(self.sender_13_1, notifCrit, venue=CAN,
                                                            reportType='STATE:PTC', assetClass='InterestRate',
                                                            transType='Trade', transMode='New')
            self.reportingFns.waitForReportInfoNotification(self.sender_13_1, notifCrit, venue=CAN,
                                                            reportType='STATE:PTC', assetClass='InterestRate',
                                                            transType='Trade', transMode='Cancel')

        """baseline comparisons"""
        self.log.info('Comparing report baselines')
        for name, who in [('Sender', self.sender_13_1),
                          ('Receiver', self.receiver_13_1)]:
            baseline = os.path.join('RATES', 'pyapi', 'test_CAN_RejectWithdraw_1', '{0}_RejectWithdraw.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=CAN, baseline=baseline)

        self.processFns.CloseProgram('sender_13_1')
        self.processFns.CloseProgram('receiver_13_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml'))
    def test_CAN_Direct2SingleSided_1(self, trade):
        """
        AREG-194: Python: Duplicate ESMA reporting test cases for use with Canada
        Duplicate of TSF-6351 ESMA: Rates - Direct Deal to SSP in pyapi
        """
        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.sender_14_1.bic = self.sender_14_1.defaultLE = self.senderLE_14_1.LEBIC
        self.receiver_14_1.bic = self.receiver_14_1.defaultLE = self.receiverLE_14_1.LEBIC
        self.sender_14_1.pd = PrivateData(swTradingBookId='Book1', swOffPlatformConfirmationType='Electronic').toxml()
        self.receiver_14_1.pd = PrivateData(swTradingBookId='Book1', swOffPlatformConfirmationType='Electronic').toxml()

        self.processFns.ExecutePermissionFile(RunPermFile=[os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_Rates_1',
                                                                        'test_CAN_Direct2SingleSided_1.txt'),])
        self.processFns.Login('sender_14_1')

        """New deal to released"""
        self.log.info('Submitting new direct deal')
        deal = CompleteDirectDeal(self.sender_14_1, self.receiver_14_1, trade, submitOnly=True,
                                  override=lambda swdml: SetValue(swdml, '//swml:swManualConfirmationRequired', 'true'))
        self.log.info('Deal Details: {0}'.format(deal))

        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        """check reports"""
        if self.doExecuteThisBit:
            self.log.info('Checking for CAN STATE:PTC report triggers')
            self.reportingFns.waitForReportInfoNotification(self.sender_14_1, notifCrit, venue=CAN,
                                                            reportType='STATE:PTC',
                                                            reportStatus='Requested')
            self.reportingFns.assertReports(self.sender_14_1, deal['dealId'], ['NTR'], reportType='STATE:PTC',
                                            venue=CAN, reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        self.log.info('Checking for CAN STATE:CONF report triggers')
        self.reportingFns.assertReports(self.sender_14_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                            reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                            checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Waiting for Completed reports before proceeding')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        #self.reportingFns.waitForReportInfoNotification(self.sender_14_1, notifCrit, venue=CAN, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_14_1, notifCrit, venue=CAN, reportType='STATE:CONF')

        """baseline comparisons"""
        self.log.info('Comparing report baselines')
        for name, who in [('Sender', self.sender_14_1)]:
            baseline = os.path.join('RATES', 'pyapi', 'test_CAN_Direct2SingleSided_1',
                                    '{0}_Direct2SingleSided.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=CAN, baseline=baseline)

        self.log.info('Check MSO XML Baselines for CAN STATE:CONF onBehalfOf partyA')
        expected = os.path.join('PyAPI', 'test_CAN_Direct2SingleSided_1', 'SenderReports_CONF.xml')
        actual = '{0}.Actual.xml'.format(expected)
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:CONF',
                                  onBehalfOf='partyA')

        self.processFns.CloseProgram('sender_14_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml'))
    def test_CAN_AmendToPB_1(self, trade):
        """
        AREG-194: Python: Duplicate ESMA reporting test cases for use with Canada
        duplicate of TSF-6349: ESMA: Rates - Biamend to PB test in pyapi
        """
        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.sender_15_1.bic = self.sender_15_1.defaultLE = self.senderLE_15_1.LEBIC
        self.receiver_15_1.bic = self.receiver_15_1.defaultLE = self.receiverLE_15_1.LEBIC
        self.incoming_15_1.bic = self.incoming_15_1.defaultLE = self.incomingLE_15_1.LEBIC
        self.sender_15_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_15_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.incoming_15_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.ExecutePermissionFile(RunPermFile=[os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_Rates_1',
                                                                        'test_CAN_AmendToPB_1.txt'),])
        self.processFns.Login('sender_15_1')
        self.processFns.Login('receiver_15_1')
        self.processFns.Login('incoming_15_1')

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.sender_15_1, self.receiver_15_1, trade)
        self.log.info('Deal Details: {0}'.format(deal))

        """waitFor completed reports"""
        self.log.info('Waiting for completed reports for Major 1')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        #self.reportingFns.waitForReportInfoNotification(self.sender_15_1, notifCrit, venue=CAN, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_15_1, notifCrit, venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver_15_1, notifCrit, venue=CAN,
                                                        reportType='STATE:CONF')

        """amendment to primebrokered deal"""
        self.log.info('Submitting amendment to prime brokered deal')
        eb, pb, eu = self.sender_15_1, self.incoming_15_1, self.receiver_15_1
        deal = CompleteAmendToPrimeBrokered(eb, eu, pb, deal['sender'], trade, submitOnly=True)
        self.log.info('Deal Details: {0}'.format(deal))
        parent, ebchild, euchild = deal['parent'], deal['ebchild'], deal['euchild']

        """check reports"""
        # self.log.info('Checking for CAN STATE:PTC report triggers')
        # notifCrit = {'dealId':   parent['dealId'],
        #              'majorVer': 1}
        # self.reportingFns.waitForReportInfoNotification(eb, notifCrit, venue=CAN, reportType='STATE:PTC',
        #                                                 reportStatus='Requested')
        # self.reportingFns.assertReports(eb, parent['dealId'], ['NTR'], reportType='STATE:PTC', venue=CAN,
        #                                reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
        # self.reportingFns.assertReports(eu, parent['dealId'], [], reportType='STATE:PTC', venue=CAN,
        #                                 reportStatus='Requested')
        # self.reportingFns.assertReports(pb, parent['dealId'], [], reportType='STATE:PTC', venue=CAN,
        #                                 reportStatus='Requested')

        self.log.info('Continuing PB trades')
        parent['primeBroker'] = pb.DealPickup(parent['primeBroker'], pb.pd)
        parent['endUser'] = eu.waitFor({'dealId': parent['dealId'],
                                        'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']
        parent['endUser'] = eu.DealPickup(parent['endUser'], eu.pd)
        parent['endUser'] = eu.DealAffirm(parent['endUser'], '', eu.pd, '')
        parent['primeBroker'] = pb.waitFor({'dealId': parent['dealId'],
                                            'newState': swig_pyapi.SWDS_PrimeBrokerAgreed})['dvh']
        parent['primeBroker'] = pb.DealAccept(parent['primeBroker'], pb.pd)
        #parent['primeBroker'] = pb.DealAffirm(parent['primeBroker'], '', pb.pd, '')
        ebchild['dealId'] = eb.waitFor({'swPrimeBrokerTradeId': parent['dealId'], 'contractState': 'New-PrimeBrokered',
                                        'newState': swig_pyapi.SWDS_AwaitingCptyAction,
                                        'newStateStr': 'Pending'})['dealId']
        euchild['dealId'] = eu.waitFor({'swPrimeBrokerTradeId': parent['dealId'], 'contractState': 'New-PrimeBrokered',
                                        'newState': swig_pyapi.SWDS_AwaitingCptyAction,
                                        'newStateStr': 'Pending'})['dealId']

        """check reports"""
        self.log.info('Checking for CAN STATE:PTC and STATE:CONF report triggers for PB Trade')
        notifCrit = {'dealId':   parent['dealId'],
                     'majorVer': 2}
        # self.reportingFns.waitForReportInfoNotification(eb, notifCrit, venue=CAN, reportType='STATE:PTC',
        #                                                    reportStatus='Requested', assetClass='InterestRate',
        #                                                    transType='Trade', transMode='Cancel')
        self.reportingFns.assertReports(eb, parent['dealId'], ['NTR', 'NEX'], reportType='STATE:CONF', venue=CAN,
                                        reportChecks={'MajorVersion': ['1', '1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(eu, parent['dealId'], ['NTR', 'NEX'], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(pb, parent['dealId'], [], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        if self.doExecuteThisBit:
            self.log.info('Checking for CAN STATE:PTC report triggers for EB Child Trade')
            notifCrit = {'dealId':   ebchild['dealId'],
                         'majorVer': 1}
            self.reportingFns.waitForReportInfoNotification(pb, notifCrit, venue=CAN, reportType='STATE:PTC',
                                                            reportStatus='Requested', assetClass='InterestRate',
                                                            transType='Trade', transMode='New')
            self.reportingFns.assertReports(eb, ebchild['dealId'], [], reportType='STATE:PTC', venue=CAN,
                                            reportStatus='Requested')
            self.reportingFns.assertReports(pb, ebchild['dealId'], ['NTR'], reportType='STATE:PTC', venue=CAN,
                                            reportStatus='Requested')

            self.log.info('Checking for CAN STATE:PTC report triggers for EU Child Trade')
            notifCrit = {'dealId':   euchild['dealId'],
                         'majorVer': 1}
            self.reportingFns.waitForReportInfoNotification(pb, notifCrit, venue=CAN, reportType='STATE:PTC',
                                                            reportStatus='Requested', assetClass='InterestRate',
                                                            transType='Trade', transMode='New')
            self.reportingFns.assertReports(eu, euchild['dealId'], [], reportType='STATE:PTC', venue=CAN,
                                            reportStatus='Requested')
            self.reportingFns.assertReports(pb, euchild['dealId'], ['NTR'], reportType='STATE:PTC', venue=CAN,
                                            reportStatus='Requested')

        """pb affirm child trades"""
        self.log.info('Affirming child trades')
        ebchild['primeBroker'] = self.dealFns.GetLatestDVH(pb, ebchild['dealId'], major=swig_pyapi.SWS_LATESTVERSION)
        ebchild['primeBroker'] = pb.DealAffirm(ebchild['primeBroker'], '', pb.pd, '')

        euchild['primeBroker'] = self.dealFns.GetLatestDVH(pb, euchild['dealId'], major=swig_pyapi.SWS_LATESTVERSION)
        euchild['primeBroker'] = pb.DealAffirm(euchild['primeBroker'], '', pb.pd, '')

        ebchild['execBroker'] = eb.waitFor({'dealId': ebchild['dealId'], 'contractState': 'New-PrimeBrokered',
                                            'newStateStr': 'Done'})['dvh']
        euchild['endUser'] = eu.waitFor({'dealId': euchild['dealId'], 'contractState': 'New-PrimeBrokered',
                                         'newStateStr': 'Done'})['dvh']

        """check reports"""
        self.log.info('Checking for CAN STATE:CONF report triggers')
        notifCrit = {'dealId':   ebchild['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(eb, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(eb, ebchild['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(pb, ebchild['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        notifCrit = {'dealId':   euchild['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(eu, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(eu, euchild['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(pb, euchild['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Waiting for Completed reports before proceeding')
        for who, dealId, majorVersion in [(eb, parent['dealId'], 2),
                                          (eb, ebchild['dealId'], 1),
                                          (eu, euchild['dealId'], 1)]:
            notifCriteria = {'dealId':   dealId,
                             'majorVer': majorVersion}
            self.reportingFns.waitForReportInfoNotification(who, notifCriteria, venue=CAN, reportType='STATE:CONF')

        """baseline comparisons"""
        self.log.info('Comparing report baselines')
        for name, who in [('eb', eb),
                          ('eu', eu),
                          ('pb', pb)]:
            baseline = os.path.join('RATES', 'pyapi', 'test_CAN_AmendToPB_1', '{0}_parent.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, parent['dealId'], venue=CAN, baseline=baseline)

        for name, who in [('eb', eb),
                          ('pb', pb)]:
            baseline = os.path.join('RATES', 'pyapi', 'test_CAN_AmendToPB_1', '{0}_ebchild.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, ebchild['dealId'], venue=CAN, baseline=baseline)

        for name, who in [('eu', eu),
                          ('pb', pb)]:
            baseline = os.path.join('RATES', 'pyapi', 'test_CAN_AmendToPB_1', '{0}_euchild.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, euchild['dealId'], venue=CAN, baseline=baseline)

        #FIXME: No MSO Checks!

        self.processFns.CloseProgram('sender_15_1')
        self.processFns.CloseProgram('receiver_15_1')
        self.processFns.CloseProgram('incoming_15_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml'))
    def test_CAN_Uniamend_1(self, trade):
        """
        AREG-194: Python: Duplicate ESMA reporting test cases for use with Canada
        Duplicate of TSF-6348: ESMA: Rates - Uniamend test in pyapi
        """
        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.sender_16_1.bic = self.sender_16_1.defaultLE = self.senderLE_16_1.LEBIC
        self.receiver_16_1.bic = self.receiver_16_1.defaultLE = self.receiverLE_16_1.LEBIC
        self.sender_16_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_16_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.ExecutePermissionFile(RunPermFile=[os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_Rates_1',
                                                                        'test_CAN_Uniamend_1.txt'),])

        self.processFns.Login('sender_16_1')
        self.processFns.Login('receiver_16_1')

        def doAndCheckDealUpdate(who, whoText, deal, newStateStr, salesCredit, privTradeId):
            """do and check uniamend"""
            deal[whoText] = who.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION,
                                                     swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            deal[whoText] = who.DealUpdate(deal[whoText], SinkUpdate(swPrivateData(swSalesCredit=salesCredit,
                                                                                   swPrivateTradeId=privTradeId)))
            who.waitFor({'dealId': deal['dealId'], 'newStateStr': newStateStr, 'newState': swig_pyapi.SWDS_DealUpdated})

            deal[whoText] = who.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION,
                                                     swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal[whoText])
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), salesCredit)
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), privTradeId)

        """New deal to released"""
        self.log.info('Submitting new direct deal')
        deal = CompleteDirectDeal(self.sender_16_1, self.receiver_16_1, trade, submitOnly=True)
        self.log.info('Deal Details: {0}'.format(deal))

        """check reports"""
        if self.doExecuteThisBit:
            self.log.info('Checking for CAN STATE:PTC report triggers')
            notifCrit = {'dealId':   deal['dealId'],
                         'majorVer': 1}
            self.reportingFns.waitForReportInfoNotification(self.sender_16_1, notifCrit, venue=CAN,
                                                            reportType='STATE:PTC', reportStatus='Requested')
            self.reportingFns.assertReports(self.sender_16_1, deal['dealId'], ['NTR'], reportType='STATE:PTC',
                                            venue=CAN, reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
            self.reportingFns.assertReports(self.receiver_16_1, deal['dealId'], [], reportType='STATE:PTC', venue=CAN,
                                            reportStatus='Requested')

        """do and check uniamend"""
        self.log.info('Performing uniamendments and checking updates')
        doAndCheckDealUpdate(self.sender_16_1, 'sender', deal, 'Pending', '11', 'Uniamend_A1')

        """ receiver picksup """
        deal['receiver'] = self.receiver_16_1.DealPickup(deal['receiver'], self.receiver_16_1.pd)
        self.receiver_16_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})

        """do and check uniamend"""
        self.log.info('Performing uniamendments and checking updates')
        doAndCheckDealUpdate(self.receiver_16_1, 'receiver', deal, 'Pending', '21', 'Uniamend_B1')

        """ receiver affirms """
        deal['receiver'] = self.receiver_16_1.DealAffirm(deal['receiver'], '', self.receiver_16_1.pd, '')
        self.receiver_16_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})

        """ sender done """
        self.sender_16_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})

        """check reports"""
        self.log.info('Checking for CAN STATE:CONF report triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_16_1, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_16_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.receiver_16_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        """do and check uniamend"""
        self.log.info('Performing uniamendments and checking updates')
        doAndCheckDealUpdate(self.receiver_16_1, 'receiver', deal, 'Done', '22', 'Uniamend_B2')

        """do and check uniamend"""
        self.log.info('Performing uniamendments and checking updates')
        doAndCheckDealUpdate(self.sender_16_1, 'sender', deal, 'Done', '12', 'Uniamend_A2')

        self.log.info('Waiting for Completed reports before proceeding')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        # self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=CAN, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_16_1, notifCrit, venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.sender_16_1, notifCrit, venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver_16_1, notifCrit, venue=CAN,
                                                        reportType='STATE:CONF')

        """baseline comparisons"""
        self.log.info('Comparing report baselines')
        for name, who in [('Sender', self.sender_16_1),
                          ('Receiver', self.receiver_16_1)]:
            baseline = os.path.join('RATES', 'pyapi', 'test_CAN_Uniamend_1', '{0}_Uniamend.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=CAN, baseline=baseline)

        self.log.info('Check MSO XML Baselines for CAN STATE:CONF onBehalfOf partyA')
        expected = os.path.join('PyAPI', 'test_CAN_Uniamend_1', 'SenderReports_CONF.xml')
        actual = '{0}.Actual.xml'.format(expected)
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:CONF',
                                  onBehalfOf='partyA')

        self.processFns.CloseProgram('sender_16_1')
        self.processFns.CloseProgram('receiver_16_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml'))
    def test_CAN_Transfer_1(self, trade):
        """
        AREG-194: Python: Duplicate ESMA reporting test cases for use with Canada
        Duplicate of TSF-6347 - Test ESMA Rates Transfer
        """
        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.sender_17_1.bic = self.sender_17_1.defaultLE = self.senderLE_17_1.LEBIC
        self.sender_17_2.bic = self.sender_17_2.defaultLE = self.sender_17_1.bic
        self.receiver_17_1.bic = self.receiver_17_1.defaultLE = self.receiverLE_17_1.LEBIC
        self.receiver_17_2.bic = self.receiver_17_2.defaultLE = self.receiver_17_1.bic
        self.sender_17_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.sender_17_2.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_17_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_17_2.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.ExecutePermissionFile(RunPermFile=[os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_Rates_1',
                                                                        'test_CAN_Transfer_1.txt'),])
        self.processFns.Login('sender_17_1')
        self.processFns.Login('sender_17_2')
        self.processFns.Login('receiver_17_1')
        self.processFns.Login('receiver_17_2')

        """New deal to released"""
        self.log.info('Submitting new direct deal')
        deal = CompleteDirectDeal(self.sender_17_1, self.receiver_17_1, trade, submitOnly=True)
        self.log.info('Deal Details: {0}'.format(deal))
        self.sender_17_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Sent'})

        """Sender transfers trade"""
        self.log.info('sender_17_1 transfers trade to SenderTransfer')
        deal['sender_17_1'] = self.sender_17_1.DealTransfer(deal['sender'], self.sender_17_1.pd, self.sender_17_2,
                                                            'Transfer')
        deal['sender_17_2'] = self.sender_17_2.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                        'newStateStr': 'Transferred'})['dvh']

        """check reports"""
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        if self.doExecuteThisBit:
            self.log.info('Checking for CAN STATE:PTC Requested ReportInfo notifications')
            self.reportingFns.waitForReportInfoNotification(self.sender_17_2, notifCrit, venue=CAN,
                                                            reportType='STATE:PTC', reportStatus='Requested')

        """SenderTransfer picks up transferred trade"""
        self.log.info('sender_17_2 picks up transferred trade')
        deal['sender_17_2'] = self.sender_17_2.DealPickup(deal['sender_17_2'], self.sender_17_2.pd)
        self.sender_17_2.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'TransferPickUp'})

        """ receiver picks up """
        self.log.info('receiver_17_1 picks up')
        deal['receiver_17_1'] = self.receiver_17_1.DealPickup(deal['receiver'], self.receiver_17_1.pd)
        self.receiver_17_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'PickedUp'})

        """Receiver transfers trade"""
        self.log.info('receiver_17_1 transfers trade to ReceiverTransfer')
        deal['receiver_17_1'] = self.receiver_17_1.DealTransfer(deal['receiver_17_1'], self.receiver_17_1.pd,
                                                                self.receiver_17_2, 'Please take this deal')
        deal['receiver_17_2'] = self.receiver_17_2.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                            'newStateStr': 'Transferred'})['dvh']

        """ReceiverTransfer picks up transferred trade"""
        self.log.info('receiver_17_2 picks up transferred trade')
        deal['receiver_17_2'] = self.receiver_17_2.DealPickup(deal['receiver_17_2'], self.receiver_17_2.pd)
        self.receiver_17_2.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'TransferPickUp'})

        """ReceiverTransfer affirms trade"""
        self.log.info('receiver_17_2 affirms trade')
        deal['receiver_17_2'] = self.receiver_17_2.DealAffirm(deal['receiver_17_2'], '', self.receiver_17_2.pd, '')
        deal['sender_17_2'] = self.sender_17_2.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                        'newStateStr': 'Done'})['dvh']

        """check reports"""
        self.log.info('Checking for CAN STATE:CONF Requested ReportInfo notifications')
        self.reportingFns.waitForReportInfoNotification(self.sender_17_2, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.waitForReportInfoNotification(self.receiver_17_2, notifCrit, venue=CAN,
                                                        reportType='STATE:CONF', reportStatus='Requested')

        """ReceiverTransfer releases trade"""
        self.log.info('receiver_17_2 releases trade')
        deal['receiver_17_2'] = self.receiver_17_2.DealRelease(deal['receiver_17_2'], self.receiver_17_2.pd)
        self.receiver_17_2.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})

        """SenderTransfer releases trade"""
        self.log.info('sender_17_2 releases trade')
        deal['sender_17_2'] = self.sender_17_2.DealRelease(deal['sender_17_2'], self.sender_17_2.pd)

        """waitFor completed reports"""
        self.log.info('Waiting for completed reports')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        #self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=CAN, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_17_2, notifCrit, venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.sender_17_2, notifCrit, venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver_17_2, notifCrit, venue=CAN,
                                                        reportType='STATE:CONF')

        """baseline comparisons"""
        self.log.info('Comparing report baselines')
        for name, who in [('Sender2', self.sender_17_2),
                          ('Receiver2', self.receiver_17_2)]:
            baseline = os.path.join('RATES', 'pyapi', 'test_CAN_Transfer_1', '{0}_Transfer.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=CAN, baseline=baseline)

        """mso xml baseline comparison"""
        #self.log.info('Comparing MSOXML baselines for CAN STATE:PTC')
        basePath = os.path.join('pyapi', 'test_CAN_Transfer_1')

        #expected = os.path.join(basePath, 'CAN_PTC.xml')
        #actual = expected + '.Actual.xml'
        #self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:PTC')

        self.log.info('Comparing MSOXML baselines for CAN STATE:CONF on BehalfOf partyA')
        expected = os.path.join(basePath, 'CAN_CONF_PtyA.xml')
        actual = expected + '.Actual.xml'
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:CONF',
                                  onBehalfOf='partyA')

        self.log.info('Comparing MSOXML baselines for CAN STATE:CONF on BehalfOf partyB')
        expected = os.path.join(basePath, 'CAN_CONF_PtyB.xml')
        actual = expected + '.Actual.xml'
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:CONF',
                                  onBehalfOf='partyB')

        self.processFns.CloseProgram('sender_17_1')
        self.processFns.CloseProgram('sender_17_2')
        self.processFns.CloseProgram('receiver_17_1')
        self.processFns.CloseProgram('receiver_17_2')

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml'))
    def test_CAN_AmendErrorCorrection_UTIChange(self, trade):
        """
        Test amendment (ErrorCorrection UTI Change)
        AREG-194: Python: Duplicate ESMA reporting test cases for use with Canada
        """
        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.sender_18_1.bic = self.sender_18_1.defaultLE = self.senderLE_18_1.LEBIC
        self.receiver_18_1.bic = self.receiver_18_1.defaultLE = self.receiverLE_18_1.LEBIC
        self.sender_18_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_18_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.ExecutePermissionFile(RunPermFile=[os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_Rates_1',
                                                                        'test_CAN_AmendErrorCorrection_UTIChange.txt'),])
        self.processFns.Login('sender_18_1')
        self.processFns.Login('receiver_18_1')

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.sender_18_1, self.receiver_18_1, trade)
        self.log.info('Deal Details: {0}'.format(deal))

        deal['sender_18_1'] = self.sender_18_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                        'newStateStr': 'Released'})['dvh']
        deal['receiver_18_1'] = self.receiver_18_1.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                            'newStateStr': 'Released'})['dvh']
        swdml = self.sender_18_1.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender_18_1'])

        if self.doExecuteThisBit:
            self.log.info('Testing for CAN STATE:PTC report triggers')
            notifCrit = {'dealId': deal['dealId'], 'majorVer': 1}
            self.reportingFns.waitForReportInfoNotification(self.sender_18_1, notifCrit, venue=CAN,
                                                            reportType='STATE:PTC', reportStatus='Requested')
            self.reportingFns.assertReports(self.sender_18_1, deal['dealId'], ['NTR'], reportType='STATE:PTC',
                                            venue=CAN, reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        self.log.info('Testing for CAN STATE:CONF report triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_18_1, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_18_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        """amendment Error Correction """
        self.log.info('Perform amendment error correction')
        ecgenerateUTI = uuid4().hex.upper()
        values = {'//fpml:swTradeEventReportingDetails//fpml:swReportingRegimeInformation//fpml:swUniqueTransactionId//fpml:swTradeId': ecgenerateUTI,
                  '//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swAmendmentType': 'ErrorCorrection'}
        deal = CompleteAmendment(self.sender_18_1, self.receiver_18_1, deal['sender_18_1'], swdml, override=values)
        self.log.info('Deal Details: {0}'.format(deal))

        notifCrit2 = {'dealId':   deal['dealId'],
                      'majorVer': 2}
        if self.doExecuteThisBit:
            self.log.info('Testing for CAN STATE:PTC Reports')

            self.reportingFns.waitForReportInfoNotification(self.sender_18_1, notifCrit2, venue=CAN,
                                                            reportType='STATE:PTC', reportStatus='Requested')
            self.reportingFns.assertReports(self.sender_18_1, deal['dealId'], ['NTR', 'CTR', 'NTR'],
                                            reportType='STATE:PTC', venue=CAN,
                                            reportChecks={'MajorVersion': ['1', '1', '2']}, reportStatus='Requested')
            self.reportingFns.assertReports(self.receiver_18_1, deal['dealId'], [], reportType='STATE:PTC', venue=CAN,
                                            reportStatus='Requested')

        self.log.info('Testing for CAN STATE:CONF Reports')
        self.reportingFns.waitForReportInfoNotification(self.sender_18_1, notifCrit2, venue=CAN,
                                                        reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_18_1, deal['dealId'], ['NTR', 'CTR', 'NTR'],
                                        reportType='STATE:CONF', venue=CAN,
                                        reportChecks={'MajorVersion': ['1', '1', '2']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.receiver_18_1, deal['dealId'], ['NTR', 'CTR', 'NTR'],
                                        reportType='STATE:CONF', venue=CAN,
                                        reportChecks={'MajorVersion': ['1', '1', '2']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Waiting for Completed Report Info Notifications')
        if self.doExecuteThisBit:
            for reportType, transMode in [('STATE:PTC', 'New'),
                                          ('STATE:PTC', 'Cancel')]:
                self.reportingFns.waitForReportInfoNotification(self.sender_18_1, notifCrit, venue=CAN,
                                                                reportType=reportType, assetClass='InterestRate',
                                                                transType='Trade', transMode=transMode)

        for reportType, transMode in [('STATE:CONF', 'New'),
                                      ('STATE:CONF', 'Cancel'),
                                      ('STATE:CONF', 'Cancel')]:
            self.reportingFns.waitForReportInfoNotification(self.sender_18_1, notifCrit, venue=CAN,
                                                            reportType=reportType, assetClass='InterestRate',
                                                            transType='Trade', transMode=transMode)
        self.reportingFns.waitForReportInfoNotification(self.sender_18_1, notifCrit2, venue=CAN, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_18_1, notifCrit2, venue=CAN,
                                                        reportType='STATE:CONF')

        """mso check baselines"""
        #Check cancelled CONF Party A
        basePath = os.path.join('pyapi', 'test_CAN_AmendErrorCorrection_UTIChange')
        if self.doExecuteThisBit:
            self.log.info('Check MSO XML Baselines for CAN STATE:PTC')
            for reportType, version, expected, transactionMode in [('STATE:PTC',  1, 'PTC_Cancel.xml',   'Cancel'),
                                                                   ('STATE:PTC',  2, 'PTC_ErrCorr.xml',  '')]:
                expected = os.path.join(basePath, expected)
                actual = '{0}.Actual.xml'.format(expected)
                self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType=reportType,
                                          onBehalfOf='partyA', version=version, transactionMode=transactionMode)

        self.log.info('Check MSO XML Baselines for CAN STATE:CONF')
        for reportType, version, expected, transactionMode in [('STATE:CONF', 1, 'CONF_Cancel.xml',  'Cancel'),
                                                               ('STATE:CONF', 2, 'CONF_ErrCorr.xml', '')]:
            expected = os.path.join(basePath, expected)
            actual = '{0}.Actual.xml'.format(expected)
            self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType=reportType,
                                      onBehalfOf='partyA', version=version, transactionMode=transactionMode)

        """baseline comparisons"""
        self.log.info('Comparing report baselines')
        baseline = os.path.join('RATES', 'pyapi', 'test_CAN_AmendErrorCorrection_UTIChange',
                                'UTIChangeErrorCorrection.csv')
        self.reportingFns.compareReportingDetails(self.sender_18_1, deal['dealId'], venue=CAN, baseline=baseline)

        self.processFns.CloseProgram('sender_18_1')
        self.processFns.CloseProgram('receiver_18_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml'))
    def test_CAN_AmendErrorCorrection_PtyADoNotReport(self, trade):
        """
        Test amendment (ErrorCorrection Party A changes reportPTC and reportCONF to Do Not Report)
        AREG-194: Python: Duplicate ESMA reporting test cases for use with Canada
        """
        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.sender_19_1.bic = self.sender_19_1.defaultLE = self.senderLE_19_1.LEBIC
        self.receiver_19_1.bic = self.receiver_19_1.defaultLE = self.receiverLE_19_1.LEBIC
        self.sender_19_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_19_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.ExecutePermissionFile(RunPermFile=[os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_Rates_1',
                                                'test_CAN_AmendErrorCorrection_PtyADoNotReport.txt'),])

        self.processFns.Login('sender_19_1')
        self.processFns.Login('receiver_19_1')

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.sender_19_1, self.receiver_19_1, trade)
        self.log.info('Deal Details: {0}'.format(deal))
        swdml = self.sender_19_1.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

        notifCrit = {'dealId': deal['dealId'], 'majorVer': 1}
        if self.doExecuteThisBit:
            self.log.info('Testing for CAN STATE:PTC report trigger')
            self.reportingFns.waitForReportInfoNotification(self.sender_19_1, notifCrit, venue=CAN,
                                                            reportType='STATE:PTC', reportStatus='Requested')
            self.log.info('Testing for CAN STATE:PTC Reports')
            self.reportingFns.assertReports(self.sender_19_1, deal['dealId'], ['NTR'], reportType='STATE:PTC',
                                            venue=CAN, reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        self.log.info('Testing for CAN STATE:CONF report trigger')
        self.reportingFns.waitForReportInfoNotification(self.sender_19_1, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.waitForReportInfoNotification(self.sender_19_1, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                        reportStatus='Requested')

        self.log.info('Testing for CAN STATE:CONF Reports major 1')
        self.reportingFns.assertReports(self.sender_19_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Verify reports have gone to completed before proceeding')
        #self.reportingFns.waitForReportInfoNotification(self.sender_19_1, notifCrit, venue=CAN, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_19_1, notifCrit, venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.sender_19_1, notifCrit, venue=CAN, reportType='STATE:CONF')

        """amendment Error Correction """
        self.log.info('Completing Error Correction Amendment')
        values = {'//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swAmendmentType': 'ErrorCorrection'}

        # TODO: Fix it
        # Commented out as current version of PrivateData does not support CAN Tags
        #self.sender.pd = PrivateData(swCANReporting(swReportPTC='Do Not Report', swReportCONF='Do Not Report')).toxml()
        self.sender_19_1.pd = """
            <PrivateData>
                <swCANReporting>
                    <swReportPTC>Do Not Report</swReportPTC>
                    <swReportCONF>Do Not Report</swReportCONF>
                </swCANReporting>
            </PrivateData>
            """

        deal = CompleteAmendment(self.sender_19_1, self.receiver_19_1, deal['sender'], swdml, override=values)
        self.log.info('Deal Details: {0}'.format(deal))
        swdml = self.sender_19_1.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

        self.log.info('Testing for CAN STATE:CONF report trigger')
        self.reportingFns.waitForReportInfoNotification(self.receiver_19_1, {'dealId': deal['dealId'], 'majorVer': 2},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.waitForReportInfoNotification(self.sender_19_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Requested',
                                                        assetClass='InterestRate', transType='Exit', transMode='New')

        self.log.info('Testing for CAN STATE:CONF Reports major 2')
        self.reportingFns.assertReports(self.receiver_19_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=CAN, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.sender_19_1, deal['dealId'], ['NTR', 'NEX'], reportType='STATE:CONF',
                                        venue=CAN, reportChecks={'MajorVersion': ['1', '1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Verify reports have gone to completed before proceeding')
        self.reportingFns.waitForReportInfoNotification(self.sender_19_1, {'dealId': deal['dealId'], 'majorVer': 1},
                                                        venue=CAN, reportType='STATE:CONF', assetClass='InterestRate',
                                                        transType='Exit', transMode='New')
        self.reportingFns.waitForReportInfoNotification(self.sender_19_1, {'dealId': deal['dealId'], 'majorVer': 2},
                                                        venue=CAN, reportType='STATE:CONF')

        """mso xml baseline comparison"""
        self.log.info('Check MSO XML Baselines for CAN STATE:CONF onBehalfOf partyB')
        expected = os.path.join('PyAPI', 'test_CAN_AmendErrorCorrection_PtyADoNotReport', 'CAN_CONF.xml')
        actual = '{0}.Actual.xml'.format(expected)
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:CONF', version=2,
                                  onBehalfOf='partyB')

        """Check only reports are now sent from side B"""
        self.log.info('Check only reports are now sent from side B')
        baseline = os.path.join('RATES', 'pyapi', 'test_CAN_AmendErrorCorrection_PtyADoNotReport',
                                'ErrorCorrec_OnlyPtyBReports.csv')
        self.reportingFns.compareReportingDetails(self.receiver_19_1, deal['dealId'], venue=CAN, baseline=baseline)

        self.processFns.CloseProgram('sender_19_1')
        self.processFns.CloseProgram('receiver_19_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml'))
    def test_CAN_AmendErrorCorrection_CounterpartyChange(self, trade):
        """
        Test amendment (ErrorCorrection to change counterparty )
        AREG-194: Python: Duplicate ESMA reporting test cases for use with Canada
        """
        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.sender_20_1.bic = self.sender_20_1.defaultLE = self.senderLE_20_1.LEBIC
        self.receiver_20_1.bic = self.receiver_20_1.defaultLE = self.receiverLE_20_1.LEBIC
        self.sender_20_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_20_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.ExecutePermissionFile(RunPermFile=[os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_Rates_1',
                                                'test_CAN_AmendErrorCorrection_CounterpartyChange.txt'),])

        self.processFns.Login('sender_20_1')
        self.processFns.Login('receiver_20_1')

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.sender_20_1, self.receiver_20_1, trade)
        self.log.info('Deal Details: {0}'.format(deal))
        swdml = self.sender_20_1.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

        notifCrit = {'dealId': deal['dealId'], 'majorVer': 1}
        if self.doExecuteThisBit:
            self.log.info('Testing for CAN STATE:PTC Sent report notification')
            self.reportingFns.waitForReportInfoNotification(self.sender_20_1, notifCrit, venue=CAN,
                                                            reportType='STATE:PTC', reportStatus='Requested')
            self.log.info('Testing for CAN STATE:PTC Requested reports')
            self.reportingFns.assertReports(self.sender_20_1, deal['dealId'], ['NTR'], reportType='STATE:PTC',
                                            venue=CAN, reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        self.log.info('Testing for CAN STATE:CONF Requested report notification')
        self.reportingFns.waitForReportInfoNotification(self.sender_20_1, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                        reportStatus='Requested')

        self.log.info('Testing for CAN STATE:CONF Requested reports')
        self.reportingFns.assertReports(self.sender_20_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        """waitFor completed reports"""
        self.log.info('Waiting for completed reports for Major 1')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        # self.reportingFns.waitForReportInfoNotification(self.sender_20_1, notifCrit, venue=CAN,
        #                                                 reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_20_1, notifCrit, venue=CAN,
                                                        reportType='STATE:CONF')

        """amendment Error Correction """
        self.log.info('Completing Error Correction Amendment')
        values = {'//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swAmendmentType': 'ErrorCorrection',
                  '//fpml:party[@id=\'partyB\']/fpml:partyId': self.receiverLE_20_2.LEBIC,
                  '//fpml:party[@id=\'partyB\']/fpml:partyName': self.receiverLE_20_2.LEName,
        }
        """changing counterparty to counterparty within jurisdiction but is set to Do Not Report for CAN"""
        deal = CompleteAmendment(self.sender_20_1, self.receiver_20_1, deal['sender'], swdml, override=values)
        self.log.info('Deal Details: {0}'.format(deal))

        swml = self.sender_20_1.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        self.assertEqual(GetValue(swml, '//swml:party[@id=\'partyB\']/fpml:partyId'), self.receiverLE_20_2.LEBIC)

        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        if self.doExecuteThisBit:
            self.log.info('Testing for CAN STATE:PTC Requested report notifications')
            self.reportingFns.waitForReportInfoNotification(self.sender_20_1, notifCrit, venue=CAN,
                                                            reportType='STATE:PTC', reportStatus='Requested')
            self.log.info('Testing for CAN STATE:PTC Requested reports')
            self.reportingFns.assertReports(self.sender_20_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:PTC',
                                            venue=CAN, reportChecks={'MajorVersion': ['1', '2']},
                                            reportStatus='Requested')

        self.log.info('Testing for CAN STATE:CONF Requested report notifications')
        self.reportingFns.waitForReportInfoNotification(self.sender_20_1, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                        reportStatus='Requested')

        self.log.info('Testing for CAN STATE:CONF Requested reports')
        self.reportingFns.assertReports(self.sender_20_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=CAN, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Verify reports have been generated before proceeding')
        self.reportingFns.waitForReportInfoNotification(self.sender_20_1, {'dealId': deal['dealId'], 'majorVer': 2},
                                                        venue=CAN, reportType='STATE:CONF', reportStatus='Generated')

        """Check mso """
        # self.log.info('Check MSO XML Baselines for CAN STATE:PTC')
        # expected = os.path.join('PyAPI', 'test_CAN_AmendErrorCorrection_CounterpartyChange', 'CptyChange_PTC.xml')
        # actual = '{0}.Actual.xml'.format(expected)
        # self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:PTC', version=2)

        self.log.info('Check MSO XML Baselines for CAN STATE:CONF onBehalfOf partyA')
        expected = os.path.join('PyAPI', 'test_CAN_AmendErrorCorrection_CounterpartyChange', 'CptyChange_CONF.xml')
        actual = '{0}.Actual.xml'.format(expected)
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:CONF', version=2,
                                  onBehalfOf='partyA')

        self.log.info('Verify reports have gone to completed before proceeding')
        self.reportingFns.waitForReportInfoNotification(self.sender_20_1, {'dealId': deal['dealId'], 'majorVer': 2},
                                                        venue=CAN, reportType='STATE:CONF')

        """Check only reports are now sent from side A"""
        self.log.info('Check only reports are now sent from side A')
        for name, who in [('Sender', self.sender_20_1),
                          ('Receiver', self.receiver_20_1)]:
            baseline = os.path.join('RATES', 'pyapi', 'test_CAN_AmendErrorCorrection_CounterpartyChange',
                                    '{0}_ErrorCorr_CptyChange.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=CAN, baseline=baseline)

        self.processFns.CloseProgram('sender_20_1')
        self.processFns.CloseProgram('receiver_20_1')

if __name__ == "__main__":
    runAutoTest()
