#!/usr/bin/env python

import sys

import pyscal
import pyscal.factoryplus
import _pyscal
from pyscal import util
from pyscal.test import Checker
from pyscal.test import PyscalTestProgram, PyscalTestCase

class MyServerFactory(_pyscal.ServerEntityFactory):
    """Create my own server factory which overrides the GetOwner method.

    TODO: Should either move this into pyscal framework or at least only
          expose it if want to really allow a hook on GetOwner().
    """

    def __init__(self):
        dbUpdates = False
        _pyscal.ServerEntityFactory.__init__(self, _pyscal.RunFromDefault, dbUpdates)
        self.mockUser = pyscal.static_data.traderA.user
        self.transaction = _pyscal.ComnTransaction(_pyscal.DBTM_READONLY)

    def GetCurrentParticipant(self):
        return _pyscal.GroupId('2'*32)

    def GetCurrentUserName(self):
        return self.mockUser.GetName()

    def GetOwner(self):
        return self.mockUser

fw = pyscal.factoryplus.FactoriesWrapper(isServerFactory=True, createFn=lambda:MyServerFactory())

class CdsIndex(PyscalTestCase):

    def createEntity(self):
        """Create an entity.

        This method would ideally take the usual template selection parameters as input
        and would supply sensible defaults. However,
        the database search requires user-level permissioning so for now just
        hardcoding return values for a search with
        user = "JDRIVER"."""

        entity = pyscal.Entity("CDS Index;1", fw.factories, userName = _pyscal.UserName("<system>"))

        self.entity = entity
        return self.entity

    def populateNA(self, entity):
        """Populate entity with CDX NA data"""

        # following from call to SWise_ops.open_details_cur

        # res_name
        entity["Index Source"] = "RED Index"

        # ise_name
        entity["Index Name"] = "Dow Jones CDX.NA.HY.4-V1"

        # ise_index_series
        entity["Index Series"] = 4

        # ise_index_version
        entity["Index Version"] = 1

        # ise_internal_identifier
        entity["Index ID"] = "2I65BRAE02005-04-08"

        # ise_red_identifier
        entity["Index Std ID"] = "2I65BRAE0"

        # ise-fixed_rate
        entity["Fixed Rate"] = 3.60000
        entity["Default Fixed Rate"] = 3.60000

        # ise_effective_date
        entity["Start Date"] = "14/04/2005"

        # ist_period
        entity["Index Term"] = "5y"

        # ist_maturity_date
        entity["End Date"] = "20/06/2010"

        # ccy_code
        entity["Currency"] = "USD"
        entity["Default Currency"] = "USD"

        # ise_annex_date
        entity["Index Annex Date"] = "08/04/2005"

        # ise_index_family
        entity["Index Family"] = "CDX"

        # mdt_name
        entity["Docs Type"] = "CDX NA"
        entity["Default Docs Type"] = "CDX NA"

        # mdt_external_name
        entity["Docs Type External Name"] = "CDX.NA"

        # ic_name
        entity["Index Category"] = "CDX NA"

        # is_trancheable_ind
        entity["Index Is Trancheable"] = "true"


        entity.nextButton()

        entity["Party A"] = "ONBBKLEA1"
        entity["Party B"] = "ONBBKLEB1"

        self.entity = entity
        return self.entity

    def populateEM(self, entity):
        """Populate entity with CDX EM data"""

        # following from call to SWise_ops.open_details_cur

        # res_name
        entity["Index Source"] = "RED Index"

        # ise_name
        entity["Index Name"] = "CDX.EM.10"

        # ise_index_series
        entity["Index Series"] = 10

        # ise_index_version
        entity["Index Version"] = 1

        # ise_internal_identifier
        entity["Index ID"] = "2I65BZAJ12008-10-02"

        # ise_red_identifier
        entity["Index Std ID"] = "2I65BZAJ1"

        # ise-fixed_rate
        entity["Fixed Rate"] = 3.35000
        entity["Default Fixed Rate"] = 3.35000

        # ise_effective_date
        entity["Start Date"] = "21/09/2008"

        # ist_period
        entity["Index Term"] = "5y"

        # ist_maturity_date
        entity["End Date"] = "20/12/2013"

        # ccy_code
        entity["Currency"] = "USD"
        entity["Default Currency"] = "USD"

        # ise_annex_date
        entity["Index Annex Date"] = "02/10/2008"

        # ise_index_family
        entity["Index Family"] = "CDX"

        # mdt_name
        entity["Docs Type"] = "CDX EM"
        entity["Default Docs Type"] = "CDX EM"

        # mdt_external_name
        entity["Docs Type External Name"] = "CDX.EM"

        # ic_name
        entity["Index Category"] = "CDX EM"

        # is_trancheable_ind
        entity["Index Is Trancheable"] = "false"

        entity.nextButton()

        entity["Party A"] = "ONBBKLEA1"
        entity["Party B"] = "ONBBKLEB1"

        self.entity = entity
        return self.entity

    def populateAEJ(self, entity):
        """Populate entity with iTraxx AEJ data"""

        # following from call to SWise_ops.open_details_cur

        # res_name
        entity["Index Source"] = "RED Index"

        # ise_name
        entity["Index Name"] = "iTraxx Asia ex-Japan HY Series Number 10 Version 1"

        # ise_index_series
        entity["Index Series"] = 10

        # ise_index_version
        entity["Index Version"] = 1

        # ise_internal_identifier
        entity["Index ID"] = "4ABCAGAC32008-09-24"

        # ise_red_identifier
        entity["Index Std ID"] = "4ABCAGAC3"

        # ise-fixed_rate
        entity["Fixed Rate"] = 5.000000
        entity["Default Fixed Rate"] = 5.000000

        # ise_effective_date
        entity["Start Date"] = "29/09/2008"

        # ist_period
        entity["Index Term"] = "5y"

        # ist_maturity_date
        entity["End Date"] = "20/12/2013"

        # ccy_code
        entity["Currency"] = "USD"
        entity["Default Currency"] = "USD"

        # ise_annex_date
        entity["Index Annex Date"] = "24/09/2008"

        # ise_index_family
        entity["Index Family"] = "ITRAXX-Asian"

        # mdt_name
        entity["Docs Type"] = "iTraxx AEJ"
        entity["Default Docs Type"] = "iTraxx AEJ"

        # mdt_external_name
        entity["Docs Type External Name"] = "iTraxx.AEJ"

        # ic_name
        entity["Index Category"] = "iTraxx AEJ"

        # is_trancheable_ind
        entity["Index Is Trancheable"] = "true"

        entity.nextButton()

        entity["Party A"] = "ONBBKLEA1"
        entity["Party B"] = "ONBBKLEB1"

        self.entity = entity
        return self.entity

    def populateSDI(self, entity):
        """Populate entity with iTraxx SDI data"""

        # following from call to SWise_ops.open_details_cur

        # res_name
        entity["Index Source"] = "RED Index"

        # ise_name
        entity["Index Name"] = "iTraxx SDI-75 Series 1 Version 1"

        # ise_index_series
        entity["Index Series"] = 1

        # ise_index_version
        entity["Index Version"] = 1

        # ise_internal_identifier
        entity["Index ID"] = "4ABCAIAA32005-11-28"

        # ise_red_identifier
        entity["Index Std ID"] = "4ABCAIAA3"

        # ise-fixed_rate
        entity["Fixed Rate"] = 0.45000
        entity["Default Fixed Rate"] = 0.45000

        # ise_effective_date
        entity["Start Date"] = "29/11/2005"

        # ist_period
        entity["Index Term"] = "10Y"

        # ist_maturity_date
        entity["End Date"] = "20/12/2015"

        # ccy_code
        entity["Currency"] = "GBP"
        entity["Default Currency"] = "GBP"

        # ise_annex_date
        entity["Index Annex Date"] = "28/11/2005"

        # ise_index_family
        entity["Index Family"] = "ITRAXX-SDI"

        # mdt_name
        entity["Docs Type"] = "iTraxx Europe"
        entity["Default Docs Type"] = "iTraxx Europe"

        # mdt_external_name
        entity["Docs Type External Name"] = "iTraxx.Europe"

        # ic_name
        entity["Index Category"] = "iTraxx SDI"

        # is_trancheable_ind
        entity["Index Is Trancheable"] = "false"

        entity.nextButton()

        entity["Party A"] = "ONBBKLEA1"
        entity["Party B"] = "ONBBKLEB1"

        self.entity = entity
        return self.entity

    def testInitalData(self):
        """Simple test of common data elements
        Just spot-test population of things that might be passed back into procedures """

        entity = self.createEntity()
        entity = self.populateNA(entity)

        self.check("Index Category", "CDX NA")
        self.check("Default Docs Type", "CDX NA",)
        self.check("Index Is Trancheable", True)
        self.checkRelevant("Manual Confirm")
        self.checkNotEnabled("Manual Confirm")
        self.check("Manual Confirm", True)
        self.checkRelevant("Master Agreement")
        self.checkNotEnabled("Master Agreement")
        self.check("Master Agreement", "ISDA")
        self.checkRelevant("Docs Type Used")
        self.checkEnabled("Docs Type Used")
        self.check("Docs Type Used", "STS")
        self.checkRelevant("Start Date")
        self.checkNotEnabled("Start Date")
        self.checkRelevant("End Date")
        self.checkNotEnabled("End Date")
        self.checkRelevant("Independent Amount Required")
        self.checkEnabled("Independent Amount Required")
        self.check("Independent Amount Required", False)
        self.checkNotRelevant("Cancellation Effective Date")
        self.checkNotEnabled("Cancellation Fee")


        entity = self.createEntity()
        entity = self.populateEM(entity)
        self.check("Index Category", "CDX EM")
        self.check("Default Docs Type", "CDX EM")
        self.check("Index Is Trancheable", False)
        self.check("Currency", "USD")
        self.checkRelevant("Manual Confirm")
        self.checkNotEnabled("Manual Confirm")
        self.check("Manual Confirm", True)
        self.checkRelevant("Master Agreement")
        self.checkNotEnabled("Master Agreement")
        self.check("Master Agreement", "ISDA")
        self.checkRelevant("Docs Type Used")
        self.checkEnabled("Docs Type Used")
        self.check("Docs Type Used", "STS")
        self.checkRelevant("Start Date")
        self.checkNotEnabled("Start Date")
        self.checkRelevant("End Date")
        self.checkNotEnabled("End Date")
        self.checkRelevant("Independent Amount Required")
        self.checkEnabled("Independent Amount Required")
        self.check("Independent Amount Required", False)
        self.checkNotRelevant("Cancellation Effective Date")
        self.checkNotEnabled("Cancellation Fee")


        entity = self.createEntity()
        entity = self.populateAEJ(entity)
        self.check("Index Category", "iTraxx AEJ")
        self.check("Default Docs Type", "iTraxx AEJ")
        self.check("Index Is Trancheable", True)
        self.check("Currency", "USD")
        self.checkRelevant("Manual Confirm")
        self.checkNotEnabled("Manual Confirm")
        self.check("Manual Confirm", True)
        self.checkRelevant("Master Agreement")
        self.checkNotEnabled("Master Agreement")
        self.check("Master Agreement", "ISDA")
        self.checkRelevant("Docs Type Used")
        self.checkEnabled("Docs Type Used")
        self.check("Docs Type Used", "STS")
        self.checkRelevant("Start Date")
        self.checkNotEnabled("Start Date")
        self.checkRelevant("End Date")
        self.checkNotEnabled("End Date")
        self.checkRelevant("Independent Amount Required")
        self.checkEnabled("Independent Amount Required")
        self.check("Independent Amount Required", False)
        self.checkNotRelevant("Cancellation Effective Date")
        self.checkNotEnabled("Cancellation Fee")


        entity = self.createEntity()
        entity = self.populateSDI(entity)
        self.check("Index Category", "iTraxx SDI")
        self.check("Default Docs Type", "iTraxx Europe")
        self.check("Index Is Trancheable", False)
        self.check("Currency", "GBP")
        self.checkRelevant("Manual Confirm")
        self.checkNotEnabled("Manual Confirm")
        self.check("Manual Confirm", True)
        self.checkRelevant("Master Agreement")
        self.checkNotEnabled("Master Agreement")
        self.check("Master Agreement", "ISDA")
        self.checkRelevant("Docs Type Used")
        self.checkEnabled("Docs Type Used")
        self.check("Docs Type Used", "STS")
        self.checkRelevant("Start Date")
        self.checkNotEnabled("Start Date")
        self.checkRelevant("End Date")
        self.checkNotEnabled("End Date")
        self.checkRelevant("Independent Amount Required")
        self.checkEnabled("Independent Amount Required")
        self.check("Independent Amount Required", False)
        self.checkNotRelevant("Cancellation Effective Date")
        self.checkNotEnabled("Cancellation Fee")

    def testNotTrancheable(self):
        """Test that "Tranche" is correctly disabled when not index not "trancheable"""

        # Create a non-trancheable entity
        entity = self.createEntity()
        entity = self.populateEM(entity)

        # Check not trancheable and tranche attrs disabled
        self.check("Index Is Trancheable", False)
        self.check("Tranche", False)
        self.checkNotEnabled("Tranche")
        self.checkNotRelevant("Tranche Attachment Point")
        self.checkNotRelevant("Tranche Exhaustion Point")

    def testTranche(self):
        """Test that "Tranche" features behave correctly"""
        ruleTranchePointsValid = "Tranche Exhaustion Point must be greater than Tranche Attachment Point for CDS Index Tranche trades."

        # Create a trancheable entity
        entity = self.createEntity()
        entity = self.populateNA(entity)

        # Check that it is trancheable but tranche attrs disabled by default
        self.check("Index Is Trancheable", True)
        self.check("Tranche", False)
        self.checkEnabled("Tranche")
        self.checkNotRelevant("Tranche Attachment Point")
        self.checkNotRelevant("Tranche Exhaustion Point")
        self.checkNotEnabled("Fixed Rate")

        # Set the Docs-Type-Used to MCA
        self.checkRelevant("Docs Type Used")
        self.checkEnabled("Docs Type Used")
        entity["Docs Type Used"] = "STS"
        self.check("Docs Type Used", "STS")
        entity["Docs Type Used"] = "MCA"
        self.check("Docs Type Used", "MCA")

        # Set tranche and reveal the extra attrs
        entity["Tranche"] = "true"
        self.check("Tranche", True)
        self.checkEnabled("Tranche")
        self.checkRelevant("Tranche Attachment Point")
        self.checkEnabled("Tranche Attachment Point")
        self.checkRelevant("Tranche Exhaustion Point")
        self.checkEnabled("Tranche Exhaustion Point")
        self.checkEnabled("Fixed Rate")

        # Check Docs-Type-Used has flipped to STS and is fixed
        self.checkRelevant("Docs Type Used")
        self.checkNotEnabled("Docs Type Used")
        self.check("Docs Type Used", "STS")

        # If we "force" MCA, we get a rule failure
        entity["Docs Type Used"] = "MCA"
        self.checkError("Docs Type Used", "CDS Index Tranche trades must be confirmed under an STS")

        # Check range of Tranche Points are ok so long as attach < exhaust
        entity["Tranche Exhaustion Point"] = "99.9"
        self.checkRange("Tranche Attachment Point", [ 0.001, 1.0, 15, 68, 99 ])
        entity["Tranche Attachment Point"] = "0.001"
        self.checkRange("Tranche Exhaustion Point", [ 0.1, 1.0, 15, 68, 99 ])

        # Check limits
        entity["Tranche Attachment Point"] = "-1"
        self.checkLowerLimitError("Tranche Attachment Point")
        entity["Tranche Exhaustion Point"] = "-0.1"
        self.checkLowerLimitError("Tranche Exhaustion Point")
        entity["Tranche Attachment Point"] = "100.1"
        self.checkUpperLimitError("Tranche Attachment Point")
        entity["Tranche Exhaustion Point"] = "101"
        self.checkUpperLimitError("Tranche Exhaustion Point")

        # Check crossover failure
        entity["Tranche Exhaustion Point"] = "50"
        entity["Tranche Attachment Point"] = "30"
        self.checkNotError("Tranche Attachment Point", ruleTranchePointsValid)
        self.checkNotError("Tranche Exhaustion Point", ruleTranchePointsValid)
        entity["Tranche Attachment Point"] = "70"
        self.checkError("Tranche Attachment Point", ruleTranchePointsValid)
        self.checkError("Tranche Exhaustion Point", ruleTranchePointsValid)

        # Check identical is not allowed either
        entity["Tranche Attachment Point"] = "50"
        self.checkError("Tranche Attachment Point", ruleTranchePointsValid)
        self.checkError("Tranche Exhaustion Point", ruleTranchePointsValid)

    def testCalculationAgent(self):
        """Test that Calculation Agent and City are relevant/editable/default as necessary"""

        # Create an entity that has Calc. Agent, but not Calc. Agent City
        entity = self.createEntity()
        entity = self.populateNA(entity)

        # Choose STS and see that Calc. Agent editable, and that Calc. Agent City is not
        entity["Docs Type Used"] = "STS"
#        self.checkNotRelevant("Calculation Agent City")
        self.checkRelevant("Calculation Agent")
        self.checkEnabled("Calculation Agent")
        self.check("Calculation Agent", "Sell")
        entity["Calculation Agent"] = "Buy"
        self.check("Calculation Agent", "Buy")

        # Choose MCA and it should disappear
        entity["Docs Type Used"] = "MCA"
        self.checkNotRelevant("Calculation Agent City")
        self.checkNotRelevant("Calculation Agent")


        # Create an entity where Calc.Agent is locked to Sell (still no City)
        entity = self.createEntity()
        entity = self.populateSDI(entity)

        entity["Docs Type Used"] = "STS"
#        self.checkNotRelevant("Calculation Agent City")
        self.checkRelevant("Calculation Agent")
        self.checkNotEnabled("Calculation Agent")
        self.check("Calculation Agent", "Sell")

        # Choose MCA and it should disappear
        entity["Docs Type Used"] = "MCA"
        self.checkNotRelevant("Calculation Agent City")
        self.checkNotRelevant("Calculation Agent")


        # Create an entity where Calc. Agent City is go!
        entity = self.createEntity()
        entity = self.populateAEJ(entity)

        entity["Docs Type Used"] = "STS"
        self.checkRelevant("Calculation Agent City")
        self.checkEnabled("Calculation Agent City")
        self.checkNotRequired("Calculation Agent City")
        self.check("Calculation Agent City", None)
        self.checkRange("Calculation Agent City", [ "GBLO", "USNY", "JPTO", "NOOS", "GRAT", "RUMO", "FRPA", None ])
        self.checkRelevant("Calculation Agent")
        self.checkEnabled("Calculation Agent")
        self.check("Calculation Agent", "Sell")
        self.checkRange("Calculation Agent", [ "Sell", "Buy" ])

        # Choose MCA and it should disappear
        entity["Docs Type Used"] = "MCA"
        self.checkNotRelevant("Calculation Agent City")
        self.checkNotRelevant("Calculation Agent")

    def testSTSorMCA_NA(self):
        """Test STSs and MCAs for CDX NA"""

        entity = self.createEntity()
        entity = self.populateNA(entity)

        self.check("Docs Type Used", "STS")
        self.checkRelevant("STS Name")
        # There are now multiple available STS names (see bug#31700)
        # hence this previously read-only edit box is now a writable drop-down
        self.checkEnabled("STS Name")
        self.check("STS Name", "CDX")
        self.checkRelevant("STS Publication")
        self.checkEnabled("STS Publication")
        self.checkRelevant("Docs Type")
        self.checkNotEnabled("Docs Type")
        self.check("Docs Type", "Master Agreement")
        self.checkRelevant("Master Confirmation Date")
        self.checkNotEnabled("Master Confirmation Date")

        entity["Docs Type Used"] = "MCA"
        self.check("Docs Type Used", "MCA")
        self.checkNotRelevant("STS Name")
        self.checkNotRelevant("STS Publication")
        self.checkRelevant("Docs Type")
        self.checkNotEnabled("Docs Type")
        self.check("Docs Type", "CDX NA")
        self.checkRelevant("Master Confirmation Date")
        self.checkNotEnabled("Master Confirmation Date")

    def testSTSorMCA_AEJ(self):
        """Test STSs and MCAs for iTraxx AEJ"""

        entity = self.createEntity()
        entity = self.populateAEJ(entity)

        self.check("Docs Type Used", "STS")
        self.checkRelevant("STS Name")
        # There are now multiple available STS names (see bug#31700)
        # hence this previously read-only edit box is now a writable drop-down
        self.checkEnabled("STS Name")
        self.check("STS Name", "iTraxxAsiaExJapan")
        self.checkRelevant("STS Publication")
        self.checkEnabled("STS Publication")
        self.checkRelevant("Docs Type")
        self.checkNotEnabled("Docs Type")
        self.check("Docs Type", "Master Agreement")
        self.checkRelevant("Master Confirmation Date")
        self.checkNotEnabled("Master Confirmation Date")

        entity["Docs Type Used"] = "MCA"
        self.check("Docs Type Used", "MCA")
        self.checkNotRelevant("STS Name")
        self.checkNotRelevant("STS Publication")
        self.checkRelevant("Docs Type")
        self.checkNotEnabled("Docs Type")
        self.check("Docs Type", "iTraxx AEJ")
        self.checkRelevant("Master Confirmation Date")
        self.checkNotEnabled("Master Confirmation Date")

    def testFeesCurrencies(self):
        """Test currencies of fees"""

        entity = self.createEntity()
        entity = self.populateEM(entity)

        self.checkRelevant("Currency")
        self.checkEnabled("Currency")
        self.check("Currency", "USD")
        self.checkNotRelevant("Upfront Fee Currency")
        self.check("Upfront Fee Currency", None)
        self.checkNotRelevant("Independent Amount Currency")
        self.checkNotRelevant("Cancellation Fee Currency")

        # Change the main trade ccy and these should update
        entity["Currency"] = "EUR"
        self.check("Currency", "EUR")
        self.checkNotRelevant("Upfront Fee Currency")
        self.check("Upfront Fee Currency", None)
        self.checkNotRelevant("Independent Amount Currency")
        self.checkNotRelevant("Cancellation Fee Currency")


        entity = self.createEntity()
        entity = self.populateAEJ(entity)

        self.checkRelevant("Currency")
        self.checkEnabled("Currency")
        self.check("Currency", "USD")
        self.checkNotRelevant("Upfront Fee Currency")
        self.check("Upfront Fee Currency", None)
        self.checkNotRelevant("Independent Amount Currency")
        self.checkNotRelevant("Cancellation Fee Currency")

        # Change the main trade ccy and these should update
        entity["Currency"] = "JPY"
        self.check("Currency", "JPY")
        self.checkNotRelevant("Upfront Fee Currency")
        self.check("Upfront Fee Currency", None)
        self.checkNotRelevant("Independent Amount Currency")
        self.checkNotRelevant("Cancellation Fee Currency")

        # Test one where currency is locked down
        entity = self.createEntity()
        entity = self.populateSDI(entity)

        self.checkRelevant("Currency")
        self.checkNotEnabled("Currency")
        self.check("Currency", "GBP")
        self.checkNotRelevant("Upfront Fee Currency")
        self.check("Upfront Fee Currency", None)
        self.checkNotRelevant("Independent Amount Currency")
        self.checkNotRelevant("Cancellation Fee Currency")

    def testIndependentAmount(self):
        """Test IA enabled/defaults correctly"""

        entity = self.createEntity()
        entity = self.populateSDI(entity)
        self.check("Currency", "GBP")

        self.checkRelevant("Independent Amount Required")
        self.checkEnabled("Independent Amount Required")
        self.check("Independent Amount Required", False)
        self.checkNotRelevant("Independent Amount Currency")
        self.checkNotRelevant("Independent Amount Amount")
        self.checkNotRelevant("Indep Amount Date Required")
        self.checkNotRelevant("Independent Amount Date")
        self.checkNotRelevant("Independent Amount Holidays")

        entity["Independent Amount Required"] = "true"
        self.check("Independent Amount Required", True, True)
        self.checkRelevant("Independent Amount Currency")
        self.checkNotEnabled("Independent Amount Currency")
        self.check("Independent Amount Currency", "GBP")
        self.checkRelevant("Independent Amount Amount")
        self.checkEnabled("Independent Amount Amount")
        self.check("Independent Amount Amount", None, True)
        self.checkRelevant("Indep Amount Date Required")
        self.checkEnabled("Indep Amount Date Required")
        self.check("Indep Amount Date Required", False)
        self.checkNotRelevant("Independent Amount Date")
        self.checkNotRelevant("Independent Amount Holidays")

        entity["Indep Amount Date Required"] = "true"
        self.check("Indep Amount Date Required", True)
        self.checkRelevant("Independent Amount Date")
        self.checkEnabled("Independent Amount Date")
        self.checkRelevant("Independent Amount Holidays")
        self.checkNotEnabled("Independent Amount Holidays")
        self.check("Independent Amount Holidays", [ "GBLO" ] )

if __name__ == "__main__":
    PyscalTestProgram()
