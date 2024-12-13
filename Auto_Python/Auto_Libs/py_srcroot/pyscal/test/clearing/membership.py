
import _pyscal
from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *
from pyscal.test import PyscalTestProgram, PyscalTestCase

pcb = 'Private Clearing Broker'
pfle = 'Private Fund LE'
partyA = 'AAA12345'
partyB = 'METRO123'
defaultCB = 'BIC1'
additionalCB = 'BIC6'
## set parties and static data
clearingBrokers = ';'.join((defaultCB,additionalCB))
partyInfo = [
    ('Party A', partyA),
    ('Party B', partyB),
]

##
## KEY:
##  CB - Clearing Broker
##  CH - Clearing House
##  PCH - Private Clearing House
##  BCH - Bilateral Clearing House
##

## class to evaluate arbitrary mark pascal code
class CheckMembership(SetAndCheckEntity):

    rulebase = 'Clearing House LCH'
    chbic = 'LCH'
    clearingHouseData.update({
        'Clearing House': chbic,
        'Client Clearing Deal': True,
        'Auto Send For Clearing': True
    })
    d2c = [
        ('Intended Clearing House', chbic),
        ('Client Clearing Deal', True),
        ('Auto Send For Clearing', True),
        ('Clearing House Rules', rulebase),
    ] + partyInfo
    d2d = [
        ('Private Clearing House', chbic),
        ('Client Clearing Deal', False),
        ('Auto Send For Clearing', False),
        ('Pvt Clearing House Rules', rulebase)
    ] + partyInfo

    def membershipFn(self, user, params):
        try:
            return self.chMember[params[1]]
        except KeyError:
            return 'true'

    def testDefaultCB(self):
        """Check that the default CB is auto-selected if the trade is unsaved"""

        ## set the default CB
        cbLEs = {'Legal Entities': ( {}, {
            defaultCB: {'default': 'true'},
            partyA: {},
            partyB: {},
        })}

        ## use our own factory that overrides and allows us to reset
        c = fw.serverFunctionCache
        ## list includes default twice - once at head to show its default!
        self.cbMap = defaultCB + ';' + clearingBrokers
        ## where did I get these from...
        ## pysrcroot/pyscal/static/server_functions.py
        c[defArgs('GetAllowedClearingBrokers', 2)] = self.cbMap
        c[defArgs('GetAllowedClearingHouses', 3)] = ';LCH'
        c[defArgs('GetAllowedClearingHouses', 4)] = ';LCH'

        ## '.' is marker for blank and don't set
        for cb in ['.', None,'BIC6']:

            ## setup irs entity
            irs = IRS(factories=fw.factories)
            setMultiListValues(fw.factories, irs.entityType, cbLEs)
            irs.setAttributes(self.d2c)

            ## check the value of the CB if we set it to:
            ##  - a real value
            ##  - empty
            ##  - don't set it, ie should be default
            if cb != '.':
                irs.setAttributes({pcb: cb})
                ## empty string needs to match None in python
                matchCB = None if cb == None else cb
            else:
                matchCB = defaultCB
            ## test the CB while constructing
            self.assertEqual(matchCB, irs[pcb])

            ## TODO: cannot simulate state change, use pyscal
            ## simulate save->change state->load and check pcb test asserts
            ## that CB remains blank if that is what was selected
            #for state in [_pyscal.ES_Saving,
            #              _pyscal.ES_Uncommitted,
            #              _pyscal.ES_Saved]:
            #    irs.entity.SetState(_pyscal.EntityState(state), True)
            ### test the CB while loading
            #self.assertEqual(matchCB, irs[pcb])

            del irs

    ## TODO: extend to check clearing house fields and fund le
    def testClearingFields(self):
        """Aims of this test:
            check that
                - Clearing Broker
                - Private Fund LE
                - Clearing House[s] (CH/PCH/BCH)
                are relevant/enabled/mandatory for all cases
        """

        ## create and amend clearing houses list (global data)
        chList = {'Clearing Houses': ( {}, {
        self.chbic: {'client clearing workflow': 'BilateralBrokerHidden',
                     'allow cb on d2d trades': True,
                     'clearing rules': self.chbic,
                     'data': 'Single Currency Interest Rate Swap'},
        })}
        ## use our own factory that overrides and allows us to reset
        ## the static data to determine IsClearingMember (static data)
        c = fw.serverFunctionCache
        ## select the cb for each side
        for membership in ['true', 'false']:
            ## membership + cb mapping
            membershipA = membership

            ## use our own factory that overrides and allows us to reset
            ## the static data to determine IsClearingMember (static data)
            self.chMember = {partyA: membershipA}
            self.cbMap = defaultCB + ';' + clearingBrokers

            ## where did I get these from...
            ## pysrcroot/pyscal/static/server_functions.py
            c[defArgs('IsClearingMember', 2)] = self.membershipFn
            c[defArgs('GetAllowedClearingBrokers', 2)] = self.cbMap
            c[defArgs('GetAllowedClearingHouses', 3)] = ';LCH'
            c[defArgs('GetAllowedClearingHouses', 4)] = ';LCH'

            ## create 2 sides
            irs = IRS(factories=fw.factories)

            ## D2C / D2D
            for clearType in [self.d2c, self.d2d]:

                ## set list and d2d/d2c attributes
                setMultiListValues(fw.factories, irs.entityType, chList)
                irs.setAttributes(clearType)

                ## "press" 'Check Current Elibigiblity' button to execute clearing workflow
                irs.checkClearingButtonAction()

                ## assert the relevance/enabledness/mandatoryness of CB field
                self.assertEqual(irs.isRelevant(pcb), True,
                                 msg=pcb + ' should be relevant')
                self.assertEqual(irs.isEnabled(pcb), True,
                                 msg=pcb + ' should be enabled')
                # FIXME: Someone fix this dammit, its been 2 months already
                print 'FIXME: Private Clearing Broker should be mandatory'
                #self.assertEqual(irs.isMandatory(pcb), membershipA != 'true',
                #                 msg=pcb + ' should be mandatory')

                ##
                ## TODO: the assumptions made for 'require' variable are WRONG, speak
                ##       with BA fund is related to the client and not membership
                ##

                ## only see fund if we are not a member for d2c trades
                ## NOTE: this doesn't take into account that only the client sees the fund
                require = ( membershipA != 'true' and clearType == self.d2c )
                # FIXME: Someone fix this dammit, its been 2 months already
                print 'FIXME: Private Fund LE should be mandatory'
                #self.assertEqual(irs.isRelevant(pfle), require,
                #                 msg=pfle + ' should be relevant')
                #self.assertEqual(irs.isEnabled(pfle), require,
                #                 msg=pfle + ' should be enabled')
                ## TODO: need to set originator <> $MYSIDE to test this -- seems wrong!
                #irs["Private Version Number"] = 1.0
                #self.assertEqual(irs.isMandatory(pfle), require,
                #                 msg=pfle + ' should be mandatory')

        ## TODO: test broker initiated trades
        ## 'EB' attributes are for broker initiated trades
        #print 'pcb relevant eb = ', irs.isRelevant('Private Clearing Broker EB')
        #print 'pcb enabled eb = ', irs.isEnabled('Private Clearing Broker EB')
        #print 'pcb mandatory eb = ', irs.isMandatory('Private Clearing Broker EB')


    ## TODO: enable testing of the other side
    def testCBforEB(self):
        """Aims of this test:
            NOTE: only 1 side is checked currently
            check CB for the following cases:
                member-member,
                non member-member,
                member-non member,
                non member-non member
            check trades are valid for clearing based on participant
            clearing rules, LE-LE eligibility and check 'Check Clearing
            Eligibility' button results
            check that CB is relevant/enabled/mandatory for all cases
        """

        ## create and amend clearing houses list (global data)
        ## TODO: loop over allow cb on d2d trades = false
        chList = {'Clearing Houses': ( {}, {
            self.chbic: {'client clearing workflow': 'BilateralBrokerHidden',
                         'allow cb on d2d trades': True,
                         'clearing rules': self.chbic,
                         'data': 'Single Currency Interest Rate Swap'},
        })}

        ## create a factory
        ## use our own factory that overrides and allows us to reset
        ## the static data to determine IsClearingMember (static data)
        c = fw.serverFunctionCache
        ## select the cb for each side
        member, nonmember = True, False
        ## TODO: when LE-LE eligibility checks are fixed enable checking both sides
        #cbs    = [(None,None), (defaultCB,None), (None,defaultCB), (defaultCB,defaultCB)]
        #mships = [(nonmember,nonmember), (member,nonmember), (nonmember,member), (member,member)]
        cbs    = [None, defaultCB]
        mships = [member,nonmember]

        for cb in cbs:
            for mship in mships:

                ## use our own factory that overrides and allows us to reset
                ## the static data to determine IsClearingMember (static data)
                self.chMember = {partyA: 'true' if mship else 'false'}
                self.cbMap = defaultCB + ';' + clearingBrokers

                ## where did I get these from...
                ## pysrcroot/pyscal/static/server_functions.py
                c[defArgs('IsClearingMember', 2)] = self.membershipFn
                c[defArgs('GetAllowedClearingBrokers', 2)] = self.cbMap
                c[defArgs('GetAllowedClearingHouses', 3)] = ';LCH'
                c[defArgs('GetAllowedClearingHouses', 4)] = ';LCH'

                ## create product
                irs = IRS(factories=fw.factories)
                setMultiListValues(fw.factories, irs.entityType, chList)

                ## D2C / D2D
                for clearAttr in [self.d2c, self.d2d]:

                    ## set list and d2d/d2c attributes
                    irs.setAttributes(clearAttr)
                    irs['Private Clearing Broker'] = cb

                    ## select if the test should pass or fail
                    assertType = self.assertFalse if (not mship and cb == None) else self.assertTrue
                    #CPTY side will always succeed as we don't check CPTY side in set: MarkitWire Rules For Clients Adding CB Data
                    assertTypeOther = self.assertTrue

                    result, message = irs.checkClearingRules('Participant Clearing',
                                                             side=_pyscal.EvalThisSide)
                    self.doAssert(irs, result, message, assertType)

                    result, message = irs.checkClearingRules('Participant Clearing',
                                                             side=_pyscal.EvalOtherSide)
                    self.doAssert(irs, result, message, assertTypeOther)

    def testCheckClearingButtonAction(self):

        ## TODO: use these to test the check current eligibility logic, ie when
        ## you press "Check Current Eligibility" button
        ## this should enable a full test of the clearing eligibility logic

        #sides[0].entity.checkClearingButtonAction()

        ### assert all 4 clearing tests pass
        #parties = sides[0]['Clearing Check Parties']
        #self.assertEqual(parties, 'Yes', msg="Parties are not set up to clear with this clearing house")
        #private = sides[1]['Clearing Check Private']
        #self.assertEqual(private, 'Yes', msg=sides[1]['Clearing Check Private Msg')]
        #clearer = sides[0]['Clearing Check Clearer']
        #self.assertEqual(clearer, 'Yes', msg=sides[0]['Clearing Check Clearer Msg')]
        #system = sides[0]['Clearing Check System']
        #self.assertEqual(system, 'Yes', msg=sides[0]['Clearing Check System Msg')]

                #print 'Clearing Check Parties - ', parties
                #print 'Clearing Check Private - ', private
                #if private == 'No': print sides[0]['Clearing Check Private Msg']
                #print 'Clearing Check Clearer - ', clearer
                #if clearer == 'No': print sides[0]['Clearing Check Clearer Msg']
                #print 'Clearing Check System - ', system
                #if system == 'No': print sides[0]['Clearing Check System Msg']
                #print 'Private Eligible For Clearing - ', sides[0]['Private Eligible For Clearing']

        pass


if __name__ == "__main__":
    PyscalTestProgram()

