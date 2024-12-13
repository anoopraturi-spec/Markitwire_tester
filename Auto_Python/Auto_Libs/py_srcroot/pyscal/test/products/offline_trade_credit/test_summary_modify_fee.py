#! /usr/bin/env python
"""Unit test for bug 40464 based on rtapi
"""

import pyscal
import _pyscal
import pyscal.factoryplus
import _pyscal
from pyapi.swxml import MockSession, ReaddressDirectDeal, GetRecipientXml, EvalXPath, Parse, Print
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()
static = pyscal.static_data
static.setCurrentUser(fw)
static.currentUserSession.SetEntityFactory(fw.factories.entityFactory)

def createEntityFromSwdml(swdml):
    # This is basically copied and pasted from rtapi, should be
    # refactored somehow
    partyA, partyB, partyC = pyscal.static_data.traderA, pyscal.static_data.traderB, pyscal.static_data.traderC
    partyAMock, partyBMock, partyCMock = [MockSession(who.participant.shortName, who.defaultLE.bic, who.name) for who in (partyA, partyB, partyC)]
    swdml = Print(ReaddressDirectDeal(swdml, partyAMock, partyBMock, partyCMock,
                                      senderLE=partyA.defaultLE.bic, receiverLE=partyB.defaultLE.bic,
                                      thirdPartyLE=partyC.defaultLE.bic))
    recipientXml = Print(GetRecipientXml('foo', partyB.participant.shortName, [partyB.name]))
    privateDataXml = '<PrivateData><swTradingBookId>%s</swTradingBookId></PrivateData>' % 'Book1'
    return _pyscal._sw_api_SubmitNewDeal(static.currentUserSession, swdml, privateDataXml, recipientXml, '', _pyscal.SWDT_New)

def removeFeeFromSwdml(swdml):
    xml = Parse(swdml)
    novationElem = EvalXPath(xml, '//fpml:novation')[0]
    paymentElem = EvalXPath(novationElem, 'fpml:payment')[0]
    novationElem.remove(paymentElem)
    return Print(xml)

class TestRemoveFee(PyscalTestCase):

    def test_remove_fee(self):

        # Create entity from sample trade
        source_filename = 'sample_trades/valid/swdml/4.9/Offline_Trade_Credit_Summary/NC_MW_004_Summary_EE_CDS-Single-Name.xml.swdml.xml'
        swdml = open(source_filename).read()
        raw_entity = createEntityFromSwdml(swdml)
        entity = pyscal.Entity(raw_entity, fw.factories)

        # The fee is present in the sample trade
        self.assertEqual(entity['Is Fee Required'], True)

        # Generate swdml for affirm and remove the fee
        swml = entity.generateSWML()
        swdml = _pyscal._sw_api_GetSWDMLfromSWML(swml, static.currentUserSession)
        swdml = removeFeeFromSwdml(swdml)

        # Affirm with changes should remove the fee
        _pyscal._sw_api_AffirmDealWithChanges(static.currentUserSession, _pyscal.SWDT_New, swdml, "", entity.entity)
        self.assertEqual(entity['Is Fee Required'], False)

if __name__ == "__main__":
    PyscalTestProgram()

