__author__ = 'rachel.beth'

from Novation_helpers import *
from Trades import *
from auto_reporting_base import *
from pyapi.deal import CompleteNovationDeal, CompleteDirectDeal
from pyapi.mwxml.mwswAllocations import *


class CFTCESMA_NewAllocationNovate(AutoReportingBase): #AddNovationFee


    trades = TradeFiles.irs_swdml_42


    users = { 'outgoing'     : 'SRTbankAdapi3_ESDF2',
              'remaining'   : 'SRTbankBdapi3_ESDF2',
              'incoming'    :   'SRTbankCdapi3_ESDF2',
              }  #'sender'     : 'SRTbankAdapi3_ESDF2','receiver'   : 'SRTbankBdapi3_ESDF2


    swdmlVersion = swig_pyapi.SWDML_4_2


    feeXml = payment(paymentDate(dateAdjustments(businessCenters(businessCenter='USNY'),businessDayConvention='MODFOLLOWING'), unadjustedDate='2013-10-13'),
                     paymentAmount(currency='GBP', amount=123456),
                     payerPartyReference={'href':'partyB'},
                     receiverPartyReference={'href':'partyA'},
                     paymentType='Novation').toxml()


    #TODO Remove namespaces from permission files once TSF-6556 is complete
    #namespaces = {'outgoingnamespace':  generateNamespace(les('outgoingLE'))}


    permissionFiles =[os.path.join(MARKITWIRE_QTP_PATH,
                                   r'TestPermissions\Reporting\pyapi\MultiJ\CFTCESMA_Permissions.txt'),
                      os.path.join(MARKITWIRE_QTP_PATH,
                                   r'TestPermissions\Reporting\pyapi\MultiJ\ESMACFTC_PartSetup_Rates.txt')]
    permissionDelay = 20

    @gen_curried_tests(trade=trades)
    def test_ChildAllocNovate_DFESMA(self, trade):
        """Test ChildAllocNovate_DFESMA MWDEV-40578"""
        try:
            self.outgoing.defaultLE, self.remaining.defaultLE, self.outgoing.secondLE, self.remaining.secondLE, self.incoming.defaultLE = 'SRTBKLEA3_ESDF2','SRTBKLEB3_ESDF2', 'SRTBKLEA3_ESDF3', 'SRTBKLEB3_ESDF3','SRTBKLEC3_ESDF2'
            self.outgoing.bic, self.remaining.bic, self.incoming.bic  = self.outgoing.defaultLE, self.remaining.defaultLE, self.incoming.defaultLE
            self.outgoing.pd = self.remaining.pd = self.incoming.pd = '<PrivateData/>'

            allocs=[{'payerLE': self.outgoing.bic ,'receiverLE':self.remaining.secondLE},
                    {'payerLE': self.outgoing.secondLE,'receiverLE': self.remaining.secondLE}]

            kwargs = {'allocations': allocs}
            deal = CompleteDirectDeal(self.outgoing, self.remaining, trade, **kwargs)
            print deal
            swml = self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

            blockUSI = GetValue(swml,SW_USIDF + USIVALUE)

            #Check ESMA UTI matches USI
            self.assertEqual(GetValue(swml, SW_USIESMA + USIVALUE), blockUSI)

            """get new allocation child 1 and child 2, novate child 1"""

            deal['outgoing'] = [self.outgoing.waitFor({'productType':'IRS', 'contractState':'New-Allocation',
                                       'newStateStr':'Released', 'swAllocatedParentTradeId': deal['dealId']})for i in xrange(2)]


            childId1 = deal['outgoing'][0]['dealId']
            print 'New Allocation deal is ' + str(childId1)
            dvh = GetLatestDVH(self.outgoing, childId1)
            swdml = self.outgoing.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED,dvh)
            swml = self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)

            priorUSI = GetValue(swml,SW_USIDF + USIVALUE)

            #Check ESMA UTI matches USI
            self.assertEqual(GetValue(swml,SW_USIESMA + USIVALUE), priorUSI)


            #get correct bics for the novation from the child allocation - party B is outgoing bic (payer on fixed)
            self.outgoing.bic = GetValue(swdml, "//fpml:party[@id='partyB']/fpml:partyId")
            self.remaining.bic = GetValue(swdml, "//fpml:party[@id='partyA']/fpml:partyId")

            """Novate new allocation child 1"""

            feeLEs = [self.outgoing.bic, self.incoming.bic]
            myFee = AddNovationFee()
            args = myFee.fnArgsNovation(self.outgoing, submitOnly=False,addFee=True, feeXml=self.feeXml, feeLEs=feeLEs, remainingAffirmWithChanges=False)
            novdeal = CompleteNovationDeal(self.outgoing, self.incoming, self.remaining, (deal['outgoing'][0]['dvh'],''), **args)
            print 'Novation deal is: ' + str(novdeal)

            oldId, confId, newId = [novdeal[x]['dealId'] for x in ('olddeal', 'confirmation', 'newdeal')]


            """check for reports"""

            swmlnov = self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
            confdvh = novdeal['confirmation']['outgoing']
            swmlconf = self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, confdvh)
            """Check USI and Block USI on reg reporting tab on novated trade for DF and ESMA"""

            self.assertEqual(GetValue(swmlnov,SW_USIDF + USIVALUE), priorUSI)
            self.assertEqual(GetValue(swmlnov,SW_USIESMA + USIVALUE), priorUSI)
            self.assertEqual(GetValue(swmlnov,SW_BLOCKUSI + USIVALUE), blockUSI)
            self.assertEqual(GetValue(swmlnov,SW_BLOCKUTI_ES + USIVALUE), blockUSI)

            #Get fee usi (nov fee reg tab)
            feeUSI = GetValue(swmlconf,SW_USINOVFEE_DF + USIVALUE)

            """Check USI and Prior USI on the new novation and the fee reg reporting tab on new novated trade for DF and ESMA"""
            newNovdvh = novdeal['newdeal']['incoming']
            swmlNewNov = self.incoming.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, newNovdvh)
            """Working out what the new novation USI value should be by replacing an existing USI with the new novation trade Id"""
            newNovUSI = re.sub(str(childId1), str(newId),priorUSI)
            #check usi on the new novation
            self.assertEqual(GetValue(swmlNewNov,SW_USIDF + USIVALUE), newNovUSI)
            self.assertEqual(GetValue(swmlNewNov,SW_USIESMA + USIVALUE), newNovUSI)
            # check prior usi and uti on the new novation
            self.assertEqual(GetValue(swmlNewNov,SW_PRIORUSI + USIVALUE), priorUSI)
            self.assertEqual(GetValue(swmlNewNov,SW_PRIORUTI_ES + USIVALUE), priorUSI)
            #Check USI on fee reg tab, Note ESMA does not support a Novation Fee USI/UTI
            self.assertEqual(GetValue(swmlNewNov,SW_USINOVFEE_DF + USIVALUE),feeUSI)


            """Outgoing checks report New-Allocated/Novated DF"""

            notifCrit = {'dealId': oldId, 'majorVer': 2}

            self.waitForReportInfoNotification(self.outgoing, notifCrit, (DF), 'STATE', reportStatus='Completed')

            #Check DF reports of the new-allocated/novated trade
            self.assertDFReports(self.outgoing, oldId, ['NTR','NTR'], 'PET', reportChecks={'MajorVersion': ['1','1']}, reportStatus='Requested',showReports=True)
            self.assertDFReports(self.outgoing, oldId, ['NTR'], 'CONF', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',showReports=True)
            self.assertDFReports(self.outgoing, oldId, ['NNF'], 'RT', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',facets=['NovFee'],showReports=True)
            self.assertDFReports(self.outgoing, oldId, ['NFN'], 'STATE', reportChecks={'MajorVersion': ['2']}, reportStatus='Requested',showReports=True)

            self.waitForReportInfoNotification(self.outgoing, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Requested')

            #Check ESMA reports of the new-allocated/novated trade
            self.assertESMAReports(self.outgoing, oldId, ['NTR','NEX'], 'STATE:CONF', reportChecks={'MajorVersion': ['1','2']}, reportStatus='Requested',showReports=True)

            kwargs = {'venues': [DF]}

            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH,
                                                    r'RATES\pyapi\MultiJ\test_ChildAllocNovate_DFESMA\Outgoing_NewAlloc_Novated_DF.csv')})


            self.compareDFReportingDetails(self.outgoing, oldId, **kwargs)


            """Incoming checks report New-Novated DF"""
            notifCrit = {'dealId': newId, 'majorVer': 1}

            self.waitForReportInfoNotification(self.incoming, notifCrit, (DF), 'CONF', reportStatus='Completed')

            #Check DF reports of the new-novated trade
            self.assertDFReports(self.incoming, confId, [], 'RT', reportStatus='Requested',facets=['NovFee'],showReports=True)
            self.assertDFReports(self.incoming, newId, ['NNT'], 'PET', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',showReports=True)
            self.assertDFReports(self.incoming, newId, ['NNT'], 'CONF', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',showReports=True)

            kwargs = {'venues': [DF]}

            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH,
                                                    r'RATES\pyapi\MultiJ\test_ChildAllocNovate_DFESMA\Incoming_NewNovated_DF.csv')})

            self.compareDFReportingDetails(self.incoming, newId, **kwargs)

            """Remaining  checks report New-Allocated/Novated DF"""

            kwargs = {'venues': [DF]}

            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH,
                                                    r'RATES\pyapi\MultiJ\test_ChildAllocNovate_DFESMA\Remaining_NewAlloc_Novated_DF.csv')})

            self.compareDFReportingDetails(self.remaining, oldId, **kwargs)

            """Remaining checks report New Novated DF"""


            kwargs = {'venues': [DF]}

            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH,
                                                    r'RATES\pyapi\MultiJ\test_ChildAllocNovate_DFESMA\Remaining_NewNovated_DF.csv')})

            self.compareDFReportingDetails(self.remaining, newId, **kwargs)


            """Outgoing checks report New-Allocated/Novated ESMA"""


            'As ESMA takes a long time for reports - wait for the notification from the allocated and new-allocated trades'

            notifCrit = {'dealId': childId1, 'majorVer': 1} #New Allocated
            self.waitForReportInfoNotification(self.outgoing, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Completed')

            notifCrit = {'dealId': deal['dealId'], 'majorVer': 1} #Allocated
            self.waitForReportInfoNotification(self.outgoing, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Completed')
            self.waitForReportInfoNotification(self.outgoing, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Completed')

            notifCrit = {'dealId': oldId, 'majorVer': 2} #Novated
            self.waitForReportInfoNotification(self.outgoing, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Generated')
            self.waitForReportInfoNotification(self.outgoing, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Sent')
            self.waitForReportInfoNotification(self.outgoing, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Completed')


            kwargs = {'venues': [ESMA]}

            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH,
                                                    r'RATES\pyapi\MultiJ\test_ChildAllocNovate_DFESMA\Outgoing_NewAlloc_Novated_ESMA.csv')})

            self.compareESMAReportingDetails(self.outgoing, oldId, **kwargs)


            """Incoming checks report New-Novated - ESMA"""
            notifCrit = {'dealId': newId, 'majorVer': 1}


            self.waitForReportInfoNotification(self.incoming, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Requested')
            #Check ESMA reports of the new-novated trade
            self.assertESMAReports(self.incoming, newId, ['NTR'], 'STATE:PTC', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',showReports=True)

            self.waitForReportInfoNotification(self.incoming, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Requested')

            self.assertESMAReports(self.incoming, newId, ['NTR'], 'STATE:CONF', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',showReports=True)

            self.waitForReportInfoNotification(self.incoming, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Completed')

            kwargs = {'venues': [ESMA]}

            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH,
                                                    r'RATES\pyapi\MultiJ\test_ChildAllocNovate_DFESMA\Incoming_NewNovated_ESMA.csv')})

            self.compareESMAReportingDetails(self.incoming, newId, **kwargs)



            """Remaining  checks report New-Allocated/Novated and New Novated ESMA"""

            kwargs = {'venues': [ESMA]}

            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH,
                                                    r'RATES\pyapi\MultiJ\test_ChildAllocNovate_DFESMA\Outgoing_NewAlloc_Novated_ESMA.csv')})

            self.compareESMAReportingDetails(self.remaining, oldId, **kwargs)




            """Remaining  checks report New-Allocated/Novated and New Novated ESMA"""

            kwargs = {'venues': [ESMA]}

            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH,
                                                    r'RATES\pyapi\MultiJ\test_ChildAllocNovate_DFESMA\Incoming_NewNovated_ESMA.csv')})

            self.compareESMAReportingDetails(self.remaining, newId, **kwargs)



        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()

if __name__ == "__main__":
    main_test()

