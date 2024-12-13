import eservimpl
from pyapi.swxml import MockSession, ReaddressDirectDeal, GetRecipientXml, Print
import pyscal
import os

sender, receiver = pyscal.static_data.traderA, pyscal.static_data.traderB
senderMock, receiverMock = [MockSession(who.participant.shortName, who.defaultLE.bic, who.name) for who in (sender, receiver)]

srcroot = os.getenv('SW_UNIT_TEST_SRCROOT')
swdml = open(srcroot + 'sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/42_IRS_DKK.xml.swdml.xml').read()

swdml = Print(ReaddressDirectDeal(swdml, senderMock, receiverMock, senderLE=sender.defaultLE.bic, receiverLE=receiver.defaultLE.bic))

recipientXml = Print(GetRecipientXml('foo', receiver.participant.shortName, [receiver.name]))
privateDataXml = '<PrivateData><swTradingBookId>%s</swTradingBookId></PrivateData>' % 'Book1'
entityId = eservimpl.createEntityFromSwdml(swdml, recipientXml, privateDataXml)

swml = eservimpl.getSwml(entityId)
swdml = eservimpl.getSwdml(entityId)
