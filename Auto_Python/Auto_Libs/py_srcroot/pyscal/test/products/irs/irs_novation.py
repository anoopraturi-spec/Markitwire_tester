import pyscal
import pyscal.factoryplus
import _pyscal

from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()
factories = fw.factories

class TestIrsNovation(PyscalTestCase):

    def test1(self):

        # Create the old trade
        old_trade = pyscal.Entity('Single Currency Interest Rate Swap', fw.factories)
        old_trade['Currency'] = 'USD'
        old_trade['Tenor'] = '1y'
        old_trade.nextButton()
        old_trade['Party A'] = pyscal.static_data.traderA.defaultLE.bic
        old_trade['Party B'] = pyscal.static_data.traderB.defaultLE.bic
        old_trade['Book ID'] = 'Book1'
        old_trade['Direction A'] = 'Pay'
        old_trade['Fixed Rate'] = 5.1
        old_trade['Notional'] = 5000000
        self.assertEqual(old_trade.validate()[0], _pyscal.ErrorSeverity.ES_NoError)

        # Create an IRS novation consent
        novation_confirmation = old_trade.createNovationConfirmation()
        novation_confirmation['Old Trade'] = str(old_trade.versionId)
        novation_confirmation['Old Trade Side'] = str(old_trade.sideId)
        novation_confirmation['Old Trade Outgoing Side'] = str(old_trade.sideId)
        novation_confirmation['Party A'] = pyscal.static_data.traderA.defaultLE.bic
        novation_confirmation['Party B'] = pyscal.static_data.traderB.defaultLE.bic
        novation_confirmation['Party B'] = pyscal.static_data.traderC.defaultLE.bic
        novation_confirmation['Book ID'] = 'Book1'
        novation_confirmation['Book ID' ] = 'Book 1'
        novation_confirmation['Participant B'] = 'AAEC72D257460354E034080020E5AB90'

        # Assert that everything is valid
        self.assert_(novation_confirmation.isValid())

        # Get PDF to do the novating
        new_trade = old_trade.novate(pyscal.static_data.traderB.userName, pyscal.static_data.traderB.participant.groupId, novation_confirmation)
        new_trade['Book ID'] = 'Book1' # Must one have a default book to novate?
        self.assert_(new_trade.isValid())

if __name__ == "__main__":
    PyscalTestProgram()
