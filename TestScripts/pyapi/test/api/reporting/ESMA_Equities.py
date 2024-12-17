__author__ = 'Stephen.Swannell'

from auto_reporting_base import *
from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompletePositionChange, CompletePostTradeEvent, CompleteNovationDeal
from pyapi.swxml import GeneratePositionChangeXML
from pyapi.mwxml.mwExercise import GetEquityExerciseXml

class ESMA_Equities(AutoReportingBase):
    users = { 'sender'        : 'SRTbankAdapi1_ES2',
              'receiver'      : 'SRTbankBdapi1_ES2',
              'incoming'      : 'SRTbankCdapi1_ES2'}

    eso_trades  = ('{{' + os.path.join(MARKITWIRE_QTP_PATH, r'TradeData\SWDML\EqShOp\4.9\ESO.xml.swdml.xml') + '}}',)
    eio_trades  = ('{{' + os.path.join(MARKITWIRE_QTP_PATH, r'TradeData\SWDML\EquityIndex\4_9\49_EIO_AmericanStyle.xml.swdml.xml') + '}}',)
    eis_trades  = ('{{' + os.path.join(MARKITWIRE_QTP_PATH, r'TradeData\SWDML\EquityIndexSwap\4.9\DF_Regression\EIS_Eur_2007_ESMA.xml') + '}}',)
    svs_trades  = ('{{' + os.path.join(MARKITWIRE_QTP_PATH, r'TradeData\SWDML\ShareVarianceSwap\4.9\ShareVarianceSwapDataEurop2005.xml.swdml.xml') + '}}',)
    eivs_trades = ('{{' + os.path.join(MARKITWIRE_QTP_PATH, r'TradeData\SWDML\IndexVarianceSwap\4.9\DF_Regression\EIVS_Amer_2007_ESMA.xml') + '}}',)
    esds_trades = ('{{' + os.path.join(MARKITWIRE_QTP_PATH, r'TradeData\SWDML\ShareDividendSwap\4.9\ShareDividendSwapDataEuro2006.xml.swdml.xml') + '}}',)
    eids_trades = ('{{' + os.path.join(MARKITWIRE_QTP_PATH, r'TradeData\SWDML\IndexDividendSwap\4.9\DF_Regression\EIDS_Europe_2006.xml') + '}}',)
    ess_trades  = ('{{' + os.path.join(MARKITWIRE_QTP_PATH, r'TradeData\SWDML\EquityShareSwap\4.9\ESSAEJMaster2008ISDA.xml.swdml.xml') + '}}',)
    eids_trades = ('{{' + os.path.join(MARKITWIRE_QTP_PATH, r'TradeData\SWDML\IndexDividendSwap\4.9\DF_Regression\EIDS_Europe_2006.xml') + '}}',)

    equity_trades = svs_trades + eio_trades + eso_trades + eis_trades + esds_trades + eids_trades

    permissionFiles = [os.path.join(MARKITWIRE_QTP_PATH, r'TestPermissions\Reporting\pyapi\ESMA\ESMA_PartSetup.txt'),
                       os.path.join(MARKITWIRE_QTP_PATH, r'TestPermissions\Reporting\pyapi\ESMA\ESMA_RepSetup.txt'),
                       os.path.join(MARKITWIRE_QTP_PATH, r'TestPermissions\Reporting\pyapi\ESMA\ESMA_Increase.txt'),
                       os.path.join(MARKITWIRE_QTP_PATH, r'TestPermissions\Reporting\pyapi\ESMA\ESMA_Exercise.txt'),
                       os.path.join(MARKITWIRE_QTP_PATH, r'TestPermissions\Reporting\pyapi\ESMA\ESMA_Novate.txt'),
                       os.path.join(MARKITWIRE_QTP_PATH, r'TestPermissions\Reporting\pyapi\ESMA\ESMA_Cancel_Equities.txt'),
                       ]
    
    permissionDelay = 5
    
    @gen_curried_tests(trade=eso_trades)
    def test_ESMA_Increase(self, trade):
        """
        TSF-5765: ESMA Equities - Increase - ESO
        """
        try:
            """Setup reporting"""
            #self.sender.verbose = True
            
            self.log.info("test_ESMA_Increase")
            			
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA_ES2', 'SRTBKLEB_ES2'
            self.setRCP(self.sender, self.receiver)
            self.sender.reportingESMA, self.receiver.reportingESMA = True, False

            with SetDFData(self, everyESMA='Yes if ESMA'):
                self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
                for who in (self.sender, self.receiver):
                    del who.pd.swDFReporting.swRegulatoryReportable
                    del who.pd.swHKMAReporting.swReportPTC
                    del who.pd.swHKMAReporting.swReportCONF

                """New deal to released"""
                deal = CompleteDirectDeal(self.sender, self.receiver, trade, **self.fnArgs(venues=(ESMA)))

                """increase"""
                swdml = self.sender.DealGetSWDML('4.9', deal['sender'])
                pcxml = GeneratePositionChangeXML(swdml, amendmentType='Increase', numberOfUnits='500', newNumberOfUnits='1000')
                deal = CompletePositionChange(self.sender, self.receiver, deal['sender'], pcxml, submitOnly=True)

                """check reports"""
                self.delayForReports(10)
                reportChecks = {'MajorVersion': ['1',            '2'],
                                'AssetClass':   ['Equity',       'Equity'],
                                'Verification': ['Unverified',   'Unverified'],
                                'EventID':      ['',             'MWMV2']}
                self.assertESMAReports(self.sender, deal['dealId'], ['NTR', 'NTR'], 'STATE:PTC', reportChecks=reportChecks, reportStatus='Requested')

                """affirm increase"""
                deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
                deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', self.receiver.pd, '')
                deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done', 'majorVer':2, 'newState':swig_pyapi.SWDS_AffirmedDeal})['dvh']

                """check reports"""
                self.delayForReports(20)
                reportChecks = {'MajorVersion': ['1',            '2'],
                                'AssetClass':   ['Equity',       'Equity'],
                                'Verification': ['Electronic',   'Electronic'],
                                'EventID':      ['',             'MWMV2']}

                self.assertESMAReports(self.sender, deal['dealId'], ['NTR', 'NTR'], 'STATE:CONF', reportChecks=reportChecks, reportStatus='Requested')

            """baseline comparisons"""
            self.delayForReports(120)
            kwargs = {'venues': [ESMA]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'EQUITY\pyapi\test_ESMA_Increase\Sender_Increase.csv')})
            self.compareESMAReportingDetails(self.sender, deal['dealId'], **kwargs)
        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()

    @gen_curried_tests(trade=eio_trades)
    def test_ESMA_Exercise(self, trade):
        """
        TSF-5769: ESMA Equities - Exercise - EIO
        """
        try:
            """Setup reporting"""
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA_ES2', 'SRTBKLEB_ES2'
            self.setRCP(self.sender, self.receiver)
            self.sender.reportingESMA, self.receiver.reportingESMA = True, False

            with SetDFData(self, everyESMA='Yes if ESMA'):
                self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
                for who in (self.sender, self.receiver):
                    del who.pd.swDFReporting.swRegulatoryReportable
                    del who.pd.swHKMAReporting.swReportPTC
                    del who.pd.swHKMAReporting.swReportCONF

                """New deal to released"""
                deal = CompleteDirectDeal(self.sender, self.receiver, trade, **self.fnArgs(venues=(ESMA)))

                """exercise"""
                eexml = GetEquityExerciseXml('FullExercise', '46000', '0', '2012-12-21')
                deal = CompletePostTradeEvent(self.sender, self.receiver, deal['sender'], eexml, submitOnly=True)

                """check reports"""
                self.delayForReports(10)
                reportChecks = {'MajorVersion': ['1',            '2'],
                                'AssetClass':   ['Equity',       'Equity'],
                                'Verification': ['Unverified',   'Unverified'],
                                'EventID':      ['',             'MWMV2']}
                self.assertESMAReports(self.sender, deal['dealId'], ['NTR', 'NTR'], 'STATE:PTC', reportChecks=reportChecks, reportStatus='Requested')

                """affirm increase"""
                deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
                deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', self.receiver.pd, '')
                deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done', 'majorVer':2, 'newState':swig_pyapi.SWDS_AffirmedDeal})['dvh']

                """check reports"""
                self.delayForReports(20)
                reportChecks = {'MajorVersion': ['1',            '2'],
                                'AssetClass':   ['Equity',       'Equity'],
                                'Verification': ['Electronic',   'Electronic'],
                                'EventID':      ['',             'MWMV2']}

                self.assertESMAReports(self.sender, deal['dealId'], ['NTR', 'NTR'], 'STATE:CONF', reportChecks=reportChecks, reportStatus='Requested')

            """baseline comparisons"""
            self.delayForReports(120)
            kwargs = {'venues': [ESMA]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'EQUITY\pyapi\test_ESMA_Exercise\Sender_Exercise.csv')})
            self.compareESMAReportingDetails(self.sender, deal['dealId'], **kwargs)
        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()

    @gen_curried_tests(trade=ess_trades + svs_trades, isPartial=[True] )
    def test_ESMA_Novate(self, trade, isPartial):
        """
        TSF-5766: ESMA Equities - Partial Novation - ESVS
        """
        try:
            """Setup reporting"""
            self.sender.defaultLE, self.receiver.defaultLE, self.incoming.defaultLE = 'SRTBKLEA_ES2', 'SRTBKLEB_ES2', 'SRTBKLEC_ES2'
            self.sender.bic, self.receiver.bic, self.incoming.bic = self.sender.defaultLE, self.receiver.defaultLE, self.incoming.defaultLE
            remaining = self.receiver
            remaining.pd = self.incoming.pd = '<PrivateData/>'
            """New deal to released"""
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)

            """partial novate"""
            outgoing = self.sender
            remaining = self.receiver
            incoming = self.incoming
            self.setIncomingRCP(outgoing, remaining, incoming, None)

            novData = CompleteNovationDeal(outgoing, incoming, remaining, (deal['sender'], trade), partial=isPartial, submitOnly=True)
            oldDeal, novConf, newDeal = novData['olddeal'], novData['confirmation'],  novData['newdeal']
            outgoing.waitFor({'dealId':oldDeal['dealId'], 'contractState': 'Novated-Partial' if isPartial else 'Novated'})

            self.delayForReports(10)
            reportChecks = {'MajorVersion':['1', '2'] if isPartial else ['1']}
            
            self.assertESMAReports(outgoing, oldDeal['dealId'], ['NTR', 'NTR'] if isPartial else ['NTR'], 'STATE:PTC', reportChecks=reportChecks, reportStatus='Requested')

            novConf['incoming'] = incoming.DealPickup(novConf['incoming'], incoming.pd)
            novConf['incoming'] = incoming.DealAffirm(novConf['incoming'], '', incoming.pd, '')

            for i in xrange(2):
                novConf['remaining'] = remaining.waitFor({'dealId':novConf['dealId'],
                                                 'newState':swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']
            novConf['remaining'] = remaining.DealPickup(novConf['remaining'], remaining.pd)
            novConf['remaining'] = remaining.DealAffirm(novConf['remaining'], '', remaining.pd, '')

            self.delayForReports(10)
            reportChecks = {'MajorVersion': ['1']}
            self.assertESMAReports(remaining, oldDeal['dealId'], [], 'STATE:PTC', reportStatus='Requested')
            self.assertESMAReports(incoming, newDeal['dealId'], ['NTR'], 'STATE:PTC', reportChecks=reportChecks, reportStatus='Requested')
            reportChecks = {'MajorVersion': ['1']}
            self.assertESMAReports(outgoing, oldDeal['dealId'], ['NTR','NTR'] if isPartial else ['NTR', 'NEX'], 'STATE:CONF', reportChecks={'MajorVersion': ['1','2']}, reportStatus='Requested')
            self.assertESMAReports(remaining, oldDeal['dealId'], ['NTR', 'NTR'] if isPartial else ['NTR', 'NEX'], 'STATE:CONF', reportStatus='Requested')

            for who in (outgoing, incoming):
                WaitForDoneThenRelease(who, novConf['dealId'])
            novConf['remaining'] = remaining.waitFor({'dealId':newDeal['dealId'], 'newStateStr':'Done', 'contractState':'New-Novated'})['dvh']
            novConf['remaining'] = GetLatestDVH(remaining, novConf['dealId'], major=swig_pyapi.SWS_LATESTVERSION)
            remaining.DealRelease(novConf['remaining'], remaining.pd)

            self.assertESMAReports(remaining, newDeal['dealId'], ['NTR'], 'STATE:CONF', reportChecks=reportChecks, reportStatus='Requested')
            self.assertESMAReports(incoming, newDeal['dealId'], ['NTR'], 'STATE:CONF', reportChecks=reportChecks, reportStatus='Requested')

            """baseline comparisons"""
            self.delayForReports(120)
            kwargs = {'venues': [ESMA]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, 'EQUITY', 'pyapi', 'test_ESMA_Novate%s' % ('Partial' if isPartial else 'Full'), 'Remaining_OldDeal.csv')})
            self.compareESMAReportingDetails(remaining, oldDeal['dealId'], **kwargs)
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, 'EQUITY', 'pyapi', 'test_ESMA_Novate%s' %('Partial' if isPartial else 'Full'), 'Outgoing_OldDeal.csv')})
            self.compareESMAReportingDetails(outgoing, oldDeal['dealId'], **kwargs)
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, 'EQUITY', 'pyapi', 'test_ESMA_Novate%s' %('Partial' if isPartial else 'Full'), 'Remaining_NewDeal.csv')})
            self.compareESMAReportingDetails(remaining, newDeal['dealId'], **kwargs)
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, 'EQUITY', 'pyapi', 'test_ESMA_Novate%s' %('Partial' if isPartial else 'Full'), 'Incoming_NewDeal.csv')})
            self.compareESMAReportingDetails(incoming, newDeal['dealId'], **kwargs)

        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()
    
    @gen_curried_tests(trade=eio_trades)
    def test_ESMA_Amendment(self, trade):
        try:
            """
            TSF-5762: ESMA Equities - Amendment - EIO
            """
            """Setup reporting"""
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA_ES2', 'SRTBKLEB_ES2'
            self.setRCP(self.sender, self.receiver)
            self.sender.reportingESMA, self.receiver.reportingESMA = True, True

            with SetDFData(self, everyESMA='Yes if ESMA'):
                self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
				
                for who in (self.sender, self.receiver):
                    del who.pd.swDFReporting.swRegulatoryReportable
                    del who.pd.swHKMAReporting.swReportPTC
                    del who.pd.swHKMAReporting.swReportCONF


                """New deal to released"""
                deal = CompleteDirectDeal(self.sender, self.receiver, trade, **self.fnArgs(venues=(ESMA)))

                values = {  '//fpml:maximumNumberOfOptions': 47000,
                            '//fpml:numberOfOptions': 47000,
                            '//fpml:paymentAmount/fpml:amount': 282000}

                deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], trade, override=values, submitOnly=True)

                reportChecks = {'PTC_Requested':  {'MajorVersion': ['1',            '2'],
                                                   'AssetClass':   ['Equity',       'Equity'],
                                                   'Verification': ['Unverified',   'Unverified'],
                                                   'EventID':      ['',             'MWMV2']},}

                print str(deal['dealId'])
                self.assertESMAReports(self.sender,   deal['dealId'], ['NTR', 'NTR'], 'STATE:PTC', reportChecks=reportChecks['PTC_Requested'], reportStatus='Requested', showReports=True)

                """affirm amendment"""
                deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
                deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', self.receiver.pd, '')
                deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done', 'majorVer':2, 'newState':swig_pyapi.SWDS_AffirmedDeal})['dvh']

                reportChecks = {'CONF_Requested': {'MajorVersion': ['1',            '2'],
                                                   'AssetClass':   ['Equity',       'Equity'],
                                                   'Verification': ['Electronic',   'Electronic'],
                                                   'EventID':      ['',             'MWMV2']},}

                self.assertESMAReports(self.sender, deal['dealId'], ['NTR', 'NTR'], 'STATE:CONF', reportChecks=reportChecks['CONF_Requested'], reportStatus='Requested', showReports=True)

                self.assertESMAReports(self.receiver, deal['dealId'], ['NTR', 'NTR'], 'STATE:CONF', reportChecks=reportChecks['CONF_Requested'], reportStatus='Requested', showReports=True)
				
            """baseline comparisons"""
            self.delayForReports(120)
            kwargs = {'venues': [ESMA]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'EQUITY\pyapi\test_ESMA_Amendment\Sender_Amend.csv')})
            self.compareESMAReportingDetails(self.sender, deal['dealId'], **kwargs)
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'EQUITY\pyapi\test_ESMA_Amendment\Receiver_Amend.csv')})
            self.compareESMAReportingDetails(self.receiver, deal['dealId'], **kwargs)
        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()
    
    @gen_curried_tests(trade=equity_trades)
    def test_ESMA_new_trade(self, trade):
        try:
            """
            TSF-6211: ESMA Equities - New - EIO
			TSF-5758: ESMA Equities - New - ESDS
            """
            """Setup reporting"""
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA_ES2', 'SRTBKLEB_ES2'
            self.setRCP(self.sender, self.receiver)
            self.sender.reportingESMA, self.receiver.reportingESMA = True, True

            with SetDFData(self, everyESMA='Yes if ESMA'):
                self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
                for who in (self.sender, self.receiver):
                    del who.pd.swDFReporting.swRegulatoryReportable
                    del who.pd.swHKMAReporting.swReportPTC
                    del who.pd.swHKMAReporting.swReportCONF
                
                """New deal to released"""
                deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True, **self.fnArgs(venues=(ESMA)))

                reportChecks = {'PTC_Requested':  {'MajorVersion': ['1'],
                                                   'AssetClass':   ['Equity'],
                                                   'Verification': ['Unverified'],
                                                   'EventID':      ['']},}

                self.assertESMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:PTC', reportChecks=reportChecks['PTC_Requested'], reportStatus='Requested', showReports=True)

                """affirm deal"""
                deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
                deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', self.receiver.pd, '')
                deal['sender']   = self.sender.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done', 'majorVer':1, 'newState':swig_pyapi.SWDS_AffirmedDeal})['dvh']
                                  
                reportChecks = {'CONF_Requested': {'MajorVersion': ['1'],
                                                   'AssetClass':   ['Equity'],
                                                   'Verification': ['Electronic'],
                                                   'EventID':      ['']},}

                self.assertESMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:CONF', reportChecks=reportChecks['CONF_Requested'], reportStatus='Requested', showReports=True)
                self.assertESMAReports(self.receiver, deal['dealId'], ['NTR'], 'STATE:CONF', reportChecks=reportChecks['CONF_Requested'], reportStatus='Requested', showReports=True)
                
            """baseline comparisons"""
            self.delayForReports(120)
            kwargs = {'venues': [ESMA]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'EQUITY\pyapi\test_ESMA_New\Sender_New.csv')})
            self.compareESMAReportingDetails(self.sender, deal['dealId'], **kwargs)
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'EQUITY\pyapi\test_ESMA_New\Receiver_New.csv')})
            self.compareESMAReportingDetails(self.receiver, deal['dealId'], **kwargs)
        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()
    
    @gen_curried_tests(trade=eivs_trades)
    def test_ESMA_PartialTermination(self, trade):
        """Test amendment (PartialTermination)"""
        try:
            """Setup reporting"""
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA_ES2', 'SRTBKLEB_ES2'
            self.setRCP(self.sender, self.receiver)
            self.sender.reportingESMA, self.receiver.reportingESMA = True, True

            with SetDFData(self, everyESMA='Yes if ESMA'):
                self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
                for who in (self.sender, self.receiver):
                    del who.pd.swDFReporting.swRegulatoryReportable
                    del who.pd.swHKMAReporting.swReportPTC
                    del who.pd.swHKMAReporting.swReportCONF

                """New deal to released"""
                deal = CompleteDirectDeal(self.sender, self.receiver, trade, **self.fnArgs(venues=(ESMA)))

                swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

                posChange = GeneratePositionChangeXML(swdml, amendmentType='Termination', terminationType='Partial', numberOfUnits='1', newNumberOfUnits='999')

                deal = CompletePostTradeEvent(self.sender, self.receiver, deal['sender'], posChange, submitOnly=True)
                
                """check reports"""
                self.delayForReports(10)
                reportChecks = {'PTC_Requested':  {'MajorVersion': ['1',            '2'],
                                                   'AssetClass':   ['Equity',       'Equity'],
                                                   'Verification': ['Unverified',   'Unverified'],
                                                   'EventID':      ['',             'MWMV2']},}
                
                self.assertESMAReports(self.sender,   deal['dealId'], ['NTR', 'NTR'], 'STATE:PTC', reportChecks=reportChecks['PTC_Requested'], reportStatus='Requested', showReports=True)
                
                deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
                deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', self.receiver.pd, '')
                deal['sender']   = self.sender.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done', 'majorVer':2, 'newState':swig_pyapi.SWDS_AffirmedDeal})['dvh']
                                  
                reportChecks = {'CONF_Requested': {'MajorVersion': ['1',            '2'],
                                                   'AssetClass':   ['Equity',       'Equity'],
                                                   'Verification': ['Electronic','Electronic'],
                                                   'EventID':      ['',             'MWMV2']},}

                self.assertESMAReports(self.sender, deal['dealId'], ['NTR', 'NTR'], 'STATE:CONF', reportChecks=reportChecks['CONF_Requested'], reportStatus='Requested', showReports=True)

                self.assertESMAReports(self.receiver, deal['dealId'], ['NTR', 'NTR'], 'STATE:CONF', reportChecks=reportChecks['CONF_Requested'], reportStatus='Requested', showReports=True)

            """baseline comparisons"""
            self.delayForReports(120)
            kwargs = {'venues': [ESMA]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'EQUITY\pyapi\test_ESMA_PartialTermination\Sender_PartialTerm.csv')})
            self.compareESMAReportingDetails(self.sender, deal['dealId'], **kwargs)
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'EQUITY\pyapi\test_ESMA_PartialTermination\Receiver_PartialTerm.csv')})
            self.compareESMAReportingDetails(self.receiver, deal['dealId'], **kwargs)
        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()
    
    @gen_curried_tests(trade=eis_trades)
    def test_ESMA_FullTermination(self, trade):
        """Test amendment (FullTermination)"""
        try:
            """Setup reporting"""
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA_ES2', 'SRTBKLEB_ES2'
            self.setRCP(self.sender, self.receiver)
            self.sender.reportingESMA, self.receiver.reportingESMA = True, True

            with SetDFData(self, everyESMA='Yes if ESMA'):
                self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
                for who in (self.sender, self.receiver):
                    del who.pd.swDFReporting.swRegulatoryReportable
                    del who.pd.swHKMAReporting.swReportPTC
                    del who.pd.swHKMAReporting.swReportCONF

                """New deal to released"""
                deal = CompleteDirectDeal(self.sender, self.receiver, trade, **self.fnArgs(venues=(ESMA)))

                swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

                # Have to set newNumberOfUnits to a string containing '0 in order that it sets the Fee
                posChange = GeneratePositionChangeXML(swdml, amendmentType='Termination', terminationType='Full', numberOfUnits=1000,newNumberOfUnits='0')
                print str(posChange)

                deal = CompletePostTradeEvent(self.sender, self.receiver, deal['sender'], posChange, submitOnly=True)
                print str(deal)
                """check reports"""
                self.delayForReports(10)
                reportChecks = {'PTC_Requested':  {'MajorVersion': ['1'],
                                                   'AssetClass':   ['Equity'],
                                                   'Verification': ['Unverified'],
                                                   'EventID':      ['']},}
                
                self.assertESMAReports(self.sender,   deal['dealId'], ['NTR'], 'STATE:PTC', reportChecks=reportChecks['PTC_Requested'], reportStatus='Requested', showReports=True)
                
                deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
                deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', self.receiver.pd, '')
                deal['sender']   = self.sender.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done', 'majorVer':2, 'newState':swig_pyapi.SWDS_AffirmedDeal})['dvh']
                                  
                reportChecks = {'CONF_Requested': {'MajorVersion': ['1','2'],
                                                   'AssetClass':   ['Equity','Equity'],
                                                   'Verification': ['Electronic','Electronic'],
                                                   'EventID':      ['','MWMV2']},}

                self.assertESMAReports(self.sender,   deal['dealId'], ['NTR','NEX'], 'STATE:CONF', reportChecks=reportChecks['CONF_Requested'], reportStatus='Requested', showReports=True)
                self.assertESMAReports(self.receiver, deal['dealId'], ['NTR','NEX'], 'STATE:CONF', reportChecks=reportChecks['CONF_Requested'], reportStatus='Requested', showReports=True)

            """baseline comparisons"""
            self.delayForReports(120)
            kwargs = {'venues': [ESMA]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'EQUITY\pyapi\test_ESMA_FullTermination\Sender_FullTerm.csv')})
            self.compareESMAReportingDetails(self.sender, deal['dealId'], **kwargs)
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'EQUITY\pyapi\test_ESMA_FullTermination\Receiver_FullTerm.csv')})
            self.compareESMAReportingDetails(self.receiver, deal['dealId'], **kwargs)
        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()


    @gen_curried_tests(trade=eids_trades)
    def test_ESMA_Cancel(self, trade):
        """
        TSF-5768: ESMA Equities - Cancel - EIDS
        """
        try:
            """Setup reporting"""
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA_ES2', 'SRTBKLEB_ES2'
            self.sender.bic, self.receiver.bic, = self.sender.defaultLE, self.receiver.defaultLE
            self.sender.pd = self.receiver.pd = '<PrivateData/>'
            """New deal to released"""
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)

            """Cancel"""
            cancelFee = ''
            deal['sender'] = self.sender.SubmitCancellation(deal['sender'], cancelFee, self.sender.pd, self.receiver, 'cancel msg')
            self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Sent'})

            """check reports"""
            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 1}
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Requested')
            #FIXME: Shouldnt cancel create a PTC?
            self.assertESMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:PTC', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
            self.assertESMAReports(self.receiver, deal['dealId'], [], 'STATE:PTC', reportStatus='Requested')

            """affirm cancellation"""
            deal['receiver'] = self.receiver.waitFor({'dealId':deal['dealId'], 'contractState':'Cancelled', 'newState':swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', self.receiver.pd, '')
            deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done', 'contractState':'Cancelled', 'newState':swig_pyapi.SWDS_AffirmedDeal})['dvh']

            """check reports"""
            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 2}
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Requested')
            reportChecks = {'MajorVersion': ['1',            '2'],
                            'AssetClass':   ['Equity', 'Equity'],
                            'Verification': ['Electronic',   'Electronic'],
                            'EventID':      ['',             'MWMV2']}
            self.assertESMAReports(self.sender, deal['dealId'], ['NTR', 'NGC'], 'STATE:CONF', reportChecks=reportChecks, reportStatus='Requested')
            self.assertESMAReports(self.receiver, deal['dealId'], ['NTR', 'NGC'], 'STATE:CONF', reportChecks=reportChecks, reportStatus='Requested')

            deal['sender'] = self.sender.DealRelease(deal['sender'], self.sender.pd)
            deal['receiver'] = self.receiver.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Done'})['dvh']
            deal['receiver'] = self.receiver.DealRelease(deal['receiver'], self.receiver.pd) 

            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 1}
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC')
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF')
            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 2}
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF')

            """baseline comparisons"""
            self.delayForReports(120)
            kwargs = {'venues': [ESMA]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH, r'EQUITY\pyapi\test_ESMA_Cancellation\Sender_Cancellation.csv')})
            self.compareESMAReportingDetails(self.sender, deal['dealId'], **kwargs)

        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()


if __name__ == "__main__":
    main_test()
