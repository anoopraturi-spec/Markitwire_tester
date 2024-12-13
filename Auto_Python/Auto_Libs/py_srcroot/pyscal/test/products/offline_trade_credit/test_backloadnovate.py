import pyscal
import pyscal.factoryplus
import _pyscal

import copy
import datetime
from pyscal.test import PyscalTestProgram, PyscalTestCase

import gc

"""
The cast:

- The 'meta-trade'. Of type 'Offline Trade Credit'. Is basically a combination
  of the old trade plus a novation.
- The old trade. This is synthesised during backload and novate and represents
  the trade we're trying to novate, which was never on MarkitWire. Also of
  type 'Offline Trade Credit'.
- The novation confirmation. Created during backload and novate from details
  in the meta-trade.
- The novation fee. Created during backload and novate from details
  in the meta-trade.
- The new trade. Results from the normal novation process. Also of type
  'Offline Trade Credit'
"""

fw = pyscal.factoryplus.FactoriesWrapper()

def linkAsEntity(entity, attributeName):
    """Return a wrapped entity for a given link"""
    # TODO: Move into pyscal wrapper class
    entityId = _pyscal.VersionIdType(entity[attributeName])
    raw_entity = entity.entityFactory.FindInCache(entityId)
    return pyscal.Entity(raw_entity, fw.factories)

# Define the fake user/participant info
originatorParticipantId = _pyscal.GroupId('a'*32)
incomingParticipantId = _pyscal.GroupId('b'*32)
reminaingParticipantId = _pyscal.GroupId('c'*32)

participantInfo = _pyscal._sw_user_PartyInfo(
    _pyscal.RT_PARTICIPANT,
    _pyscal.TIT_NA, originatorParticipantId,
    "origpart", "Originator Participant", "The originator's participant",
    originatorParticipantId
    )
userInfo = _pyscal._sw_user_PartyInfo(
    _pyscal.RT_USER,
    _pyscal.TIT_AI,
    incomingParticipantId,
    "origuser", "Originator User", "The originator user",
    originatorParticipantId
    )
user = _pyscal.MockIUser(participantInfo, userInfo, 0)

class TestBackloadNovate(PyscalTestCase):

    def test_full_novation(self):
        notional = 1000000
        self._test_novation(notional, notional)

    def test_partial_novation(self):
        notional = 1000000
        self._test_novation(notional, notional/2)

    def _test_novation(self, notional, novated_notional):

        self.meta_trade_values_ordered = (
            ('Currency', 'USD'),
            ('Fee Currency', 'USD'),
            ('Is Fee Required', True),
            ('Fee Date', datetime.date(2001, 1, 3) + datetime.timedelta(30)),
            ('Block ID', 'MY BLOCK'),
            ('Book ID', 'Book 1'),
            ('Participant A', pyscal.static_data.bka.id),
            ('Participant B', pyscal.static_data.bkb.id),
            ('Party A', pyscal.static_data.traderA.defaultLE.bic),
            ('Party B', pyscal.static_data.traderB.defaultLE.bic),
            ('Direction A', 'Buy'),
            ('Ref Ent Name', 'FOOBAR'),
            ('Notional', notional),
            ('Docs Type', 'AsiaCorporate'),
            ('Trade Date', datetime.date(2001, 1, 1)),
            ('Start Date', datetime.date(2001, 1, 2)),
            ('End Date', datetime.date(2001, 1, 2) + datetime.timedelta(60)),
            ('Backload Novation Type', 'Partial'),
            ('Backload Novation Amount', novated_notional),
            ('Backload Novation Start Date', datetime.date(2001, 1, 4)),
            ('Backload Novation Currency', 'GBP'),
            )
        # A dict is useful too though
        self.meta_trade_values = dict(self.meta_trade_values_ordered)

        # old trade contains everything the meta trade does
        self.old_trade_values = copy.deepcopy(self.meta_trade_values)
        if novated_notional < notional:
            self.old_trade_values['Notional'] = notional - novated_notional
        self.old_trade_values['Contract State'] = 'Novated-Partial'

        self.novation_confirmation_values = {
            'Start Date': self.meta_trade_values['Backload Novation Start Date'],
            'Notional': self.meta_trade_values['Backload Novation Amount'],
            'Novation Type': {True: 'Partial', False: 'Full'}[novated_notional < notional]
            }

        self.novation_fee_values = {
            'Novation Fee Date': self.meta_trade_values['Fee Date'],
            'Novation Fee Currency': self.meta_trade_values['Fee Currency'],
            }

        self.new_trade_values = {
            'Start Date': self.meta_trade_values['Start Date'],
            }

        self._test()

    def _test(self):

        # Create the backload and novate 'meta-trade'
        meta_trade = pyscal.Entity("Offline Trade Credit", fw.factories)
        meta_trade['Offline Product Type'] = 'CDS Single Name'
        meta_trade.nextButton()
        for key, value in self.meta_trade_values_ordered:
            meta_trade[key] = value

        # Double check that nothing in the meta-trade has been
        # recalculated
        def checkValues(values, entity):
            """Given a name/value pair map and an entity assert
            that the attributes have the specified values and produce
            a helpful diagnostic if they don't
            """
            for key, value in values.iteritems():
                self.assertEqual(entity[key], value, '%s: %s != %s' % (key, entity[key], value))

        checkValues(self.meta_trade_values, meta_trade)

        # Because we're faking the workflow, need to force
        # private booking state to keep c++ code happy
        meta_trade['Private Booking State'] = 'Released'

        # meta-trade should be valid at this point
        self.assertEqual(meta_trade.validate(), (_pyscal.ErrorSeverity.ES_NoError, []))
        meta_trade.save()

        # Perform backload and novate (this usually occurs in
        # chat_svr_lib). During backload and novate the novation
        # confirmation, novation fee and old trade are created.
        context = _pyscal.Context(fw.factories.entityFactory, 'Offline Trade Credit')
        _pyscal.BackloadNovateDeal(
            context,
            _pyscal.Link(meta_trade.versionId, meta_trade.sideId),
            meta_trade.entity,
            _pyscal.SideIdType(meta_trade['Originator']),
            user,
            originatorParticipantId,
            incomingParticipantId,
            reminaingParticipantId)

        novation_confirmation = pyscal.Entity(context.GetActiveEntity(), fw.factories)
        old_trade = linkAsEntity(novation_confirmation, 'Old Trade')
        novation_fee = linkAsEntity(novation_confirmation, 'Assignment Fee')

        checkValues(self.novation_confirmation_values, novation_confirmation)
        checkValues(self.novation_fee_values, novation_fee)
        checkValues(self.old_trade_values, old_trade)

        # Create the novated entity (new trade)
        new_trade = fw.factories.entityFactory.CreateNovatedEntity(
            _pyscal.UserName("system"),
            incomingParticipantId,
            novation_confirmation.entity,
            old_trade.entity,
            _pyscal.NIR_Transferor)
        new_trade = pyscal.Entity(new_trade, fw.factories)

        #checkValues(self.new_trade_values, new_trade)

        # {New Trade} is only visible to the incoming and remaining sides.
        # You can only test that by explicitly calling GetAttributeAsLink
        # however because a) PDF expression nodes return links as string
        # rather than links and b) if you call GetAttributeAsString on a
        # link it doesn't apply the "visible to sides" property - that
        # only happens if you call GetAttributeAsLink.
        def getAsLinkString(entity, attr, side):
            return str(entity.entity.GetAttributeAsLink(_pyscal.AttributeId(attr),
                _pyscal.SideIdType(entity[side])))
        self.assertEqual(getAsLinkString(novation_confirmation, 'New Trade', 'Originator'), '')
        self.assertNotEqual(getAsLinkString(novation_confirmation, 'New Trade', 'Recipient'), '')
        self.assertNotEqual(getAsLinkString(novation_confirmation, 'New Trade', 'Remaining Side'), '')

        # Simulate what happens when the OR pulls and then affirms
        # with changes. This results in the novation confirmation
        # being updated on the client side in the context of the OR
        # before being sent to the server. Note that the values in
        # the new trade are not (cannot) be updated at this point
        # because the new trade isn't visible in the context of the
        # OR
        or_novation_confirmation = pyscal.Entity(
            novation_confirmation.entity.CreateCopy(
                _pyscal.UserName("luser"),
                _pyscal.SideIdType(novation_confirmation['Originator'])), fw.factories)
        or_novation_confirmation = novation_confirmation
        or_novation_confirmation['Block ID'] = 'A DIFFERENT BLOCK'

        #checkValues(self.new_trade_values, new_trade)

        # If/when the EE asks for the SWML for the new trade there
        # is a workaround in the server that ensures that a new
        # minor version of the new trade is created (and then
        # discarded) in the context of the EE. This causes the
        # updated values from the novation confirmation to get copied
        # across
        # This simulates the code in
        # DealerAPIMessageHandler::ProcessGetSwml
        ee_novation_confirmation = novation_confirmation.createNewMinorVersion(_pyscal.UserName("luser"), 'Recipient')

        new_trade = pyscal.Entity(
            fw.factories.entityFactory.FindInCache(
                _pyscal.VersionIdType(
                    ee_novation_confirmation['New Trade'])), fw.factories)

        self.new_trade_values['Block ID'] = 'A DIFFERENT BLOCK'
        checkValues(self.new_trade_values, new_trade)

if __name__ == "__main__":
    PyscalTestProgram()
