#! /usr/bin/env python

import strategytestbase

import pyscal
import _pyscal

import difflib
import sys
from pyscal.test import PyscalTestProgram, PyscalTestCase

g_entityFactory = strategytestbase.EntityFactory()

# Tests will iterate through these
g_regions = ['americas', 'europe', 'aej', 'japan']
g_equityTypes = ['index', 'share']
g_docsSubTypes = ['2004 ISDA', '2007 ISDA', '2008 ISDA']

g_clientByType = {
    'Bank':         ('onb_madeup_trader_a',
                     _pyscal.UserId('11111111111111111111111111111111'),
                     'ONBbankA',
                     _pyscal.GroupId('5628AE06015E6FEFE0440003BA4739A3')),
    'Prime Broker': ('onb_madeup_trader_a',
                     _pyscal.UserId('11111111111111111111111111111111'),
                     'ONBbankA',
                     _pyscal.GroupId('5628AE06015E6FEFE0440003BA4739A3')),
    'Broker':       ('onb_madeup_broker_a',
                     _pyscal.UserId('22222222222222222222222222222222'),
                     'ONBbrokerA',
                     _pyscal.GroupId('5628AE067D016FEFE0440003BA4739A3')),
    'End User':     ('onb_madeup_enduser_a',
                     _pyscal.UserId('33333333333333333333333333333333'),
                     'ONBenduserA',
                     _pyscal.GroupId('5628AE06A0B16FEFE0440003BA4739A3'))
                 }


class TestLayouts(PyscalTestCase):

    def setGroupSubType(self, type):
        client_data = g_clientByType[type]
        ef = g_entityFactory.factories.entityFactory

        ef.SetCurrentUserName(_pyscal.UserName(client_data[0]))
        ef.SetCurrentParticipant(client_data[3])
        ef.SetCurrentUser(_pyscal._sw_user_PartyInfo(_pyscal.RT_USER,
                                                     _pyscal.TIT_AI,
                                                     client_data[1],
                                                     client_data[0],
                                                     client_data[0],
                                                     "Some user or other",
                                                     client_data[3]),
                          _pyscal._sw_user_PartyInfo(_pyscal.RT_PARTICIPANT,
                                                     _pyscal.TIT_NA,
                                                     client_data[3],
                                                     client_data[2],
                                                     client_data[2],
                                                     client_data[2],
                                                     client_data[3]))



    def checkCollisions(self, entity):
        """Iterate through all of the 'shown' controls making sure none of them collide"""

        return pyscal.util.validateViews(entity, entity.sideId)

    def findStrategyGrids(self, entity, sideId):

        view = entity.entityType.FindViewDef('LFDT')
        page = view.FindPage('Main')
        env = _pyscal.ExpressionEnvironment(entity.entity, sideId)

        shown_controls = [ctrl for ctrl in page.Controls if ctrl.IsShownFor(env)]
        return [ctrl for ctrl in shown_controls if ctrl.GetName().startswith('Strategy Grid') and ctrl.GetControlType() == _pyscal.CT_Grid]

    def checkMainControls(self, controls, entity, sideId):

        view = entity.entityType.FindViewDef('LFDT')
        page = view.FindPage('Main')
        env = _pyscal.ExpressionEnvironment(entity.entity, sideId)

        shown_controls = [ctrl for ctrl in page.Controls if ctrl.IsShownFor(env)]
        shown_bound_controls = [_pyscal.ControlDefToBoundControlDef(ctrl) for ctrl in shown_controls]
        shown_bound_controls = [ctrl for ctrl in shown_bound_controls if ctrl]

        shown_bound_control_names = [(ctrl.GetAttributeName().__str__(), ctrl.GetPrompt(env)) for ctrl in shown_bound_controls]
        shown_bound_control_names.sort()
        controls.sort()

        if controls != shown_bound_control_names:

            # Compile a diff description
            x = [str(e) for e in controls]
            y = [str(e) for e in shown_bound_control_names]
            diff = '\n'.join([e for e in difflib.unified_diff(x, y)])
            msg = 'Differences found between the expected list of controls for the main page and those found:\n%s' % diff
            return diff

        return None

    def _test_equity_option(self, region, type, docsSubType, groupSubType, tradeType, emulateSide='Originator', strategyType=None, classCorporateActionEnabled=False):

        assert(tradeType in ['Direct', 'Prime Brokered', 'Brokered', 'Single Sided'])
        assert(emulateSide in ['Originator', 'Recipient', 'Broker', 'Prime Broker'])

        primeBrokered = tradeType == 'Prime Brokered'

        # Create the trade
        #
        # Need to set the group sub type before creating the entity
        # because it affects whether MYSIDE is the {Originator}
        self.setGroupSubType(groupSubType)
        entity = g_entityFactory.createOption(region, type, primeBrokered)

        self.assertEqual(primeBrokered, entity.PB_IsPrimeBrokeredDeal())
        if tradeType == 'Single Sided':
            entity['Single Sided Docs Sub Type'] = docsSubType
        if tradeType == 'Prime Brokered':
            entity['PB Docs Sub Type A'] = docsSubType
            entity['PB Docs Sub Type B'] = docsSubType
        entity['Docs Sub Type'] = docsSubType

        if tradeType == 'Brokered':
            entity['Broker Submitted'] = True

        if strategyType is not None:
            entity['Is Strategy Trade'] = True
            entity['Strategy Type'] = strategyType

            # Check that there is exactly one strategy grid
            #
            self.assertEqual(1, len(self.findStrategyGrids(entity, entity.sideId)))

        #print region, type, docsSubType, groupSubType, {True: 'PB', False: 'Not PB'}[primeBrokered], entity['Contract State'], entity['Originator'], entity.evaluate('$MYSIDE'), entity.evaluate('$MYSIDE = {Originator}'), entity.evaluate('$MYSIDE = {Prime Broker Side}')

        if groupSubType == 'Broker':
            self.assert_(entity.IsBroker())
        else:
            self.assert_(not entity.IsBroker())

        if primeBrokered:
            self.assert_(entity.PB_IsPrimeBrokeredDeal())

        if groupSubType == 'End User':
            self.assert_(entity.IsEndUser())

        if entity.entityType.FindAttribute('Futures Price Valuation'):
            futuresPriceValuations = [True, False]
        else:
            futuresPriceValuations = [None]

        # Deal with sides
        myside = entity.evaluate('$MYSIDE')

        if emulateSide == 'Originator':
            if tradeType == 'Brokered':
                entity['Originator'] = myside

            self.assert_(not entity.IsBroker())
            self.assert_(not entity.IsPrimeBroker())
            self.assertEqual(entity['Originator'], myside)
            self.assert_(entity['Recipient'] != myside)
            self.assert_(entity['Broker'] != myside)
            self.assert_(entity['Prime Broker Side'] != myside)

        if emulateSide == 'Recipient':
            tmp = entity['Originator']
            entity['Originator'] = entity['Recipient']
            entity['Recipient'] = tmp

            self.assert_(not entity.IsBroker())
            self.assert_(not entity.IsPrimeBroker())
            self.assertEqual(entity['Recipient'], myside)
            self.assert_(entity['Originator'] != myside)
            self.assert_(entity['Broker'] != myside)
            self.assert_(entity['Prime Broker Side'] != myside)

        elif emulateSide == 'Broker':
            entity['Broker'] = myside

            self.assert_(entity.IsBroker())
            self.assert_(not entity.IsPrimeBroker())
            self.assertEqual(entity['Broker'], myside)
            self.assert_(entity['Originator'] != myside)
            self.assert_(entity['Recipient'] != myside)
            self.assert_(entity['Prime Broker Side'] != myside)

        elif emulateSide == 'Prime Broker':
            entity['Originator'] = '98'*16
            entity['Prime Broker Side'] = myside

            self.assert_(not entity.IsBroker())
            self.assert_(entity.IsPrimeBroker())
            self.assertEqual(entity['Prime Broker Side'], myside)
            self.assert_(entity['Originator'] != myside)
            self.assert_(entity['Recipient'] != myside)
            self.assert_(entity['Broker'] != myside)

        if tradeType == 'Single Sided':
            entity['Manual Confirm'] = True
            entity['Single Sided Docs Sub Type'] = docsSubType

#       print '$USER = ', entity.evaluate('$USER')
#       print '$MYSIDE = ', myside
#       print '{Originator} = ', entity['Originator']
#       print '{Recipient} = ', entity['Recipient']
#       print '{Broker} = ', entity['Broker']
#       print '{Prime Broker Side} = ', entity['Prime Broker Side']

        if classCorporateActionEnabled:
            entity['Contract State'] = 'Amended'
            entity['Amendment Reason'] = 'Corporate Action'

        for futuresPriceValuation in futuresPriceValuations:

            if futuresPriceValuation:
                entity['Futures Price Valuation'] = futuresPriceValuation

            #print entity.compoundTypeName

            # Construct the set of controls we expect to find on the main page.
            # Controls for all combinations are based on commonMainControls with
            # extra controls added depending on the various attributes of the trade.
            #
            # The list elements are (attribute name, prompt).
            #
            if not strategyType:
                mainControls = [('Amendment Reason', 'Amendment Type'), ('Broker', 'Broker'), ('Contract State', 'Contract State'), ('Direction A', 'Direction'), ('Direction B', 'Direction'), ('Docs Type', 'Docs Type'), ('Equity RIC', 'RIC'), ('Is Strategy Trade', 'Strategy Trade'), ('Option Expiration Date', 'Expiration Date'), ('Option Quantity', 'No. of Options'), ('Option Settlement', 'Settlement'), ('Option Style', 'Style'), ('Option Type', 'Option Type'), ('Parent Template', 'Template'), ('Premium', 'Price'), ('Premium Payment Amount', 'Premium'), ('Premium Payment Currency', 'Premium Payment Currency'), ('Strike', 'Strike'), ('Trade Date', 'Trade')]
            else:
                mainControls = [('Amendment Reason', 'Amendment Type'), ('Broker', 'Broker'), ('Contract State', 'Contract State'), ('Docs Type', 'Docs Type'), ('Equity RIC', 'RIC'), ('Is Strategy Trade', 'Strategy Trade'), ('Option Settlement', 'Settlement'), ('Option Style', 'Style'), ('Parent Template', 'Template'), ('Premium Payment Currency', 'Premium Currency'), ('Strategy Type', 'Strategy Type'), ('Trade Date', 'Trade')]

                if region == 'japan' and type == 'index':
                    mainControls.append(('Premium Payment Currency', 'Premium Payment Currency'))

            if emulateSide == 'Broker':
                mainControls.append(('User Auto Actions','Auto Processing'))
                mainControls.append(('OTV Confirmation','OTV Confirmation'))

            if primeBrokered:
                if not strategyType:
                    mainControls.append(('Direction A', 'Direction'))
                    mainControls.append(('Direction B', 'Direction'))
                if emulateSide == 'Prime Broker':
                    mainControls.append(('PB Docs Sub Type A', 'D. Sub-Type A.'))
                    mainControls.append(('PB Docs Sub Type B', 'D. Sub-Type B.'))
                    mainControls.append(('PB Master Conf Date A', 'Master Confirm. A'))
                    mainControls.append(('PB Master Conf Date B', 'Master Confirm. B'))
                    mainControls.append(('Party D', 'We'))
                    mainControls.append(('Party E', 'We'))
                elif emulateSide == 'Recipient':
                    mainControls.append(('PB Docs Sub Type B', 'Docs Sub-Type'))
                    mainControls.append(('PB Master Conf Date B', 'Master Confirmation'))
                else:
                    if emulateSide == 'Recipient':
                        mainControls.append(('PB Docs Sub Type B', 'Docs Sub-Type'))
                        mainControls.append(('PB Master Conf Date B', 'Master Confirmation'))
                    else:
                        mainControls.append(('PB Docs Sub Type A', 'Docs Sub-Type'))
                        mainControls.append(('PB Master Conf Date A', 'Master Confirmation'))
                #if groupSubType == 'Bank' and emulateSide != 'Prime Broker':
                #    mainControls.append(('Different Client Facing LE', 'Different Client facing LE'))
                if emulateSide != 'Prime Broker':
                    mainControls.append(('Party D', 'Intermediary'))
                    mainControls.append(('Party E', 'Intermediary'))
                    mainControls.append(('Reaffirm Not Required', 'Re-affirm NOT required'))
                    mainControls.append(('Different Client Facing LE', 'Different Client facing LE'))
                mainControls.append(('Private Eligible For PB', 'Eligible Trade'))
            else:
                if tradeType == 'Single Sided':
                    mainControls.append(('Single Sided Docs Sub Type', 'Docs Sub-Type'))
                else:
                    mainControls.append(('Docs Sub Type', 'Docs Sub-Type'))
                mainControls.append(('Master Confirmation Date', 'Master Confirmation'))

            if groupSubType != 'Broker':
                # Things that are present for non-broker trades
                mainControls.append(('Book ID', 'Book'))
                mainControls.append(('Brokerage Amount', 'Brokerage'))
                mainControls.append(('Brokerage Amount Currency', 'Brokerage Currency'))
                if not strategyType:
                    if emulateSide == 'Prime Broker':
                        mainControls.append(('Direction B', 'Direction'))
                    elif emulateSide == 'Recipient':
                        mainControls.append(('Direction B', 'Direction'))
                    else:
                        mainControls.append(('Direction A', 'Direction'))
                if emulateSide == 'Prime Broker':
                    mainControls.append(('Party A', 'Pty A'))
                    mainControls.append(('Party B', 'Pty B'))
                elif emulateSide == 'Recipient':
                    mainControls.append(('Party B', 'We'))
                    mainControls.append(('Party A', 'Cpty'))
                else:
                    mainControls.append(('Party A', 'We'))
                    mainControls.append(('Party B', 'Cpty'))
            else:
                mainControls.append(('Party A', 'LE A'))
                mainControls.append(('Party B', 'LE B'))

            if type == 'index':
                mainControls.append(('Equity Name', 'Index'))

            if type == 'share':
                mainControls.append(('Equity ISIN', 'ISIN'))
                mainControls.append(('Equity Name', 'Shares'))
                if not strategyType:
                    mainControls.append(('Implied Number Of Options', 'No. of Shares'))
                mainControls.append(('Option Entitlement', 'Option Entitlement'))
                mainControls.append(('Premium Payment Date', 'Premium Payment Date'))


            if ((docsSubType == '2007 ISDA' and region == 'europe') or (docsSubType == '2008 ISDA' and region == 'aej')) and not strategyType:
                if docsSubType == '2008 ISDA':
                    fspPrompt = 'Forward Strike %'
                else:
                    fspPrompt = 'Strike %'
                mainControls = mainControls + [
                          ('Forward Strike %', fspPrompt),
                          ('Strike Date', 'Strike Date'),
                          ]

            # Equity Exchange shows up as "Exchange" for everything but AEJ where
            # it is shown as "Exchange(s)"
            #
            if region == 'aej':
                mainControls = mainControls + [
                    ('Equity Exchange', 'Exchange(s)'),
                    ]
            else:
                mainControls = mainControls + [
                    ('Equity Exchange', 'Exchange'),
                    ]

            # Related Exchange applies to everything except japanese share
            #
            if region == 'japan' and type == 'share':
                pass
            else:
                mainControls = mainControls + [
                    ('Related Exchange', 'Related Exchange')
                    ]

            # Option expiry month/year applies to everything except aej share
            #
            if region == 'aej' and type == 'share':
                pass
            else:
                if groupSubType != 'End User' and not strategyType and not (region == 'americas' and (docsSubType == '2009 ISDA' or docsSubType == 'Private')):
                    mainControls = mainControls + [
                        ('Option Expiration Month', 'Expiry'),
                        ('Option Expiration Year', 'Expiration Year'),
                        ]

            if region == 'aej' and type =='index':
                mainControls = mainControls + [
                        ('Multiple Exch Index Fallback', 'Multiple Exchange Index Fallback'),
                     ]

            if region == 'americas':

                if type == 'index':
                    mainControls = mainControls + [
                        ('Futures Price Valuation', 'Futures Price Valuation'),
                        ('Option Expiry Time', 'Valuation Time'),
                        ('Premium Payment Date', 'Premium Pay Date'),
                        ]

                if type == 'share':
                    mainControls = mainControls + [
                        ('Settlement Method Election', 'Settlement Method Election'),
                        ]

            if region == 'europe':
                mainControls.append(('Option Expiry Time', 'Expiry Time'))

                if type == 'index':
                    mainControls = mainControls + [
                        ('Multiple Exch Index Fallback', 'Multiple Exchange Index Annex Fallback'),
                        ('Premium Payment Date', 'Premium Payment Date'),
                        ]

                if type == 'share':
                    mainControls = mainControls + [
                        ('Adjustment Method', 'Adjustment Method'),
                        ('Exchange Look-alike', 'Exchange Look-alike'),
                        ]

            # According to the template code, if you're an American Index Option with
            # {Docs Sub Type} = ISDA 2008 then you have an {Exchange Look-alike} which is
            # true and an {Index Multiplier}
            if region == 'americas' and docsSubType == '2008 ISDA':
                if type == 'share':
                    exchangeLalPrompt = 'Designated Contract'
                    mainControls = mainControls + [
                        ('Exchange Look-alike', exchangeLalPrompt),
                        ]
                else:
                    exchangeLalPrompt = 'Exchange-traded Contract'
                    mainControls = mainControls + [
                        ('Exchange Look-alike', exchangeLalPrompt),
                        ]

            if region in ['aej', 'japan']:

                # ANOMALY: The prompt for Strike % differs between aej/japan
                #
                if region == 'aej':
                    strike_pcent_prompt = 'Strike Level %'
                else:
                    strike_pcent_prompt = 'Strike %'

                if region == 'japan':
                    ppo_prompt = 'Premium %'
                else:
                    ppo_prompt = 'Premium per Option %'

                mainControls = mainControls + [('Hedge Level', 'Hedge Level')]

                if not strategyType:

                    mainControls = mainControls + [
                        ('Premium %', ppo_prompt),
                        ('Premium Payment Currency', 'Premium Payment Currency'),
                        ('Strike %', strike_pcent_prompt),
                        ('USD Notional', 'USD Notional'),
                        ]

                if type == 'index':
                    mainControls = mainControls + [
                        ('Basis', 'Basis'),
                        ('Implied Level', 'Implied Level'),
                        ('Premium Payment Date', 'Premium Payment Date'),
                        ]

                if type == 'share':
                    mainControls = mainControls + [
                        ('Strike Currency', 'Strike Currency'),
                        ]

            if region == 'aej':
                mainControls = mainControls + [
                    ('FX Rate', 'FX Rate'),
                    ('Settlement Type', 'Settlement Type'),
                    ]

            if type == 'index':
                mainControls = mainControls + [
                    ('Index Multiplier', 'Multiplier'),
                    ]

            if type == 'index':
                    mainControls.append(('Valuation Date Convention','Convention'))

            # The 'Notional Input %' checkbox is visible for americas options only
            if region == 'americas' and not strategyType:
                    exchangeLalPrompt = 'Designated Contract'
#                    mainControls = mainControls + [
#                        ('Allow Strike %', 'Notional Input %'),
#                        ]

            # Calculate the difference between the set of expected controls
            # and those that actually appear in the template definition
            #
            diff = self.checkMainControls(mainControls, entity, entity.sideId)
            if diff:

                # Report differences
                #
                msg = """Controls on main page not as expected.
EntityType = "%s"
Docs Sub Type = %s
Trade Type = %s
Prime Brokered = %s
GroupSubType = "%s"
EmulateSide = %s
Strategy Type = %s

Following diff elements are (attribute name, prompt) and compares expected to found.

                """ % (entity.compoundTypeName, docsSubType, tradeType, primeBrokered, groupSubType, emulateSide, strategyType)
                self.assert_(False, msg + diff)

            # Check for collisions
            #
            collisions = self.checkCollisions(entity)
            if len(collisions) > 0:
                msg = """Collisions detected
EntityType = "%s"
Docs Sub Type = %s
Trade Type = %s
Prime Brokered = %s
GroupSubType = "%s"
EmulateSide = %s
Strategy Type = %s
                """ % (entity.compoundTypeName, docsSubType, tradeType, primeBrokered, groupSubType, emulateSide, strategyType)
                for collision in collisions:
                    msg += '\n%s' % collision.description()
                self.assert_(False, msg)
        entity.purge()

if __name__ == "__main__":
    PyscalTestProgram()
