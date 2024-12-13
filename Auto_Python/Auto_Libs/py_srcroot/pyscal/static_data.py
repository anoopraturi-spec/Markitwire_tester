""" Static data for Users and Groups """

from _pyscal import _sw_user_PartyInfo, _sw_user_Group, _sw_user_CacheGroup
from _pyscal import GroupId, GroupType, GroupSubType, LegalEntity, UserName, UserId, MockIUser
from _pyscal import RT_PARTICIPANT, RT_UNKNOWN, RT_USER, TIT_NA, TIT_AI
from _pyscal import _sw_api_NewMockSession, _sw_api_AddressBookWrapper
from pyscal.static.server_functions import GetDefaultServerFunctions
from pyscal.static.global_attributes import GetDefaultGlobalAttributes
from os import getenv

class StaticData(object):
    # FIXME: Generate the data for this file from admin data or the community gen script.

    srcroot = getenv('SW_UNIT_TEST_SRCROOT')
    bldroot = getenv('SW_UNIT_TEST_BLDROOT')

    def __init__(self):
        class ObjDict(object):
            def __init__(self, name, repr_field, dct):
                self.__dict__.update(dct)
                self.__name__ = name
                self._repr_field = repr_field
            def __repr__(self):
                return '<%s %s>' % (self.__name__, getattr(self, self._repr_field))

        # Participants
        def p(vals):
            obj = ObjDict('Participant', 'shortName',
                          {'shortName': vals[0], 'longName': vals[1], 'id': vals[2], 'subType': vals[3]})
            # FIXME: Why do all participants get this parent participant id?
            # Because that is the 'Master Group' (which has no parent itself...) No idea what it's all about though.
            pid = GroupId('A248CA15548C5FCFE0340003BA092B9B')
            obj.groupId = GroupId(obj.id)
            obj.partyInfo = _sw_user_PartyInfo(RT_PARTICIPANT, TIT_NA, obj.groupId, obj.shortName, obj.longName, 'desc', pid)
            g = _sw_user_Group(obj.partyInfo, GroupType('Part'), GroupSubType(obj.subType), LegalEntity(''), True, True)
            _sw_user_CacheGroup(g)
            return obj

        #             ShortName   LongName                 Id                                  SubType
        self.bka  = p(['ONBBKA',   'ONBbankA',                  '5628AE06015E6FEFE0440003BA4739A3', 'Bank'])
        self.bkb  = p(['ONBBKB',   'ONBbankB',                  '5628AE061A186FEFE0440003BA4739A3', 'Bank'])
        self.bkc  = p(['ONBBKC',   'ONBbankC',                  '5628AE0632D26FEFE0440003BA4739A3', 'Bank'])
        self.bra  = p(['ONBBRA',   'ONBbrokerA',                '5628AE067D016FEFE0440003BA4739A3', 'Broker'])
        self.lch  = p(['lch le',   'London Clearing House',     'C2BB326E3E955DB5E034080020E5AB90', 'ClearingHouse'])
        self.anon = p(['NDPCT',    'Non-Disclosed Participant', 'E00EF06E4F07494EE0436803150AB9C0', 'Bank'])
        self.participants = [self.bka, self.bkb, self.bkc, self.bra, self.lch, self.anon]

        # Legal Entities
        def le(participant, vals):
            obj = ObjDict('LegalEntity', 'shortName',
                          {'shortName': vals[0], 'longName': vals[1], 'id': vals[2], 'bic': vals[3]})
            obj.groupId = GroupId(obj.id)
            obj.partyInfo = _sw_user_PartyInfo(RT_UNKNOWN, TIT_NA, obj.groupId, obj.shortName, obj.longName, 'desc', participant.groupId)
            g = _sw_user_Group(obj.partyInfo, GroupType('LE'), GroupSubType('Default'), LegalEntity(obj.bic), True, True)
            _sw_user_CacheGroup(g)
            return obj

        #                            ShortName              LongName                 Id                                  BIC
        self.lch_le1 = le(self.lch,  ['LCHLE1',    'London Clearing House',      'C2BC759FEBCC6862E034080020E5AB90', 'LCH'])
        self.bka_le1 = le(self.bka,  ['ONBBKLEA1', 'ONBbklegalentityA1',         '5628AE0601BC6FEFE0440003BA4739A3', 'ONBBKLEA1'])
        self.bkb_le1 = le(self.bkb,  ['ONBBKLEB1', 'ONBbklegalentityB1',         '5628AE061A766FEFE0440003BA4739A3', 'ONBBKLEB1'])
        self.bkb_le2 = le(self.bkb,  ['ONBBKLEB2', 'ONBbklegalentityB2',         '5628AE061A826FEFE0440003BA4739A3', 'ONBBKLEB2'])
        self.bkc_le1 = le(self.bkc,  ['ONBBKLEC1', 'ONBbklegalentityC1',         '5628AE0633306FEFE0440003BA4739A3', 'ONBBKLEC1'])
        self.bkc_le2 = le(self.bkc,  ['ONBBKLEC2', 'ONBbklegalentityC2',         '7628AE0633306FEFE0440003BA4739A3', 'ONBBKLEC2']) # FIXME: Id is fake
        self.bra_le1 = le(self.bra,  ['ONBBRLEA1', 'ONBbrlegalentityA1',         '9628AE0633306FEFE0440003BA4739A3', 'ONBBKLEA1']) # FIXME: Id is fake
        self.anon_le = le(self.anon, ['NDLEXXXX',  'Non-Disclosed Legal Entity', 'E00EF06E4F1D494EE0436803150AB9C0', 'NDLEXXXX'])  # Matches the 'global attribute' which specifies the 'AnonymousCounterparty' BIC

        self.les = [self.lch_le1, self.bka_le1, self.bkb_le1, self.bkb_le2, self.bkc_le1, self.bkc_le2, self.bra_le1, self.anon_le]

        # Users
        def user(name, part, le, id):
            u = ObjDict('User', 'name',
                        {'name': name, 'userName': UserName(name), 'id': id,
                         'userId': UserId(id), 'participant': part, 'defaultLE': le,
                         'description': 'desc'})
            u.partyInfo = _sw_user_PartyInfo(RT_USER, TIT_AI, u.userId, u.name, u.name, u.description, part.groupId)
            u.user = MockIUser(u.partyInfo, part.partyInfo, 0)
            return u

        self.traderA  = user('onb_swdml_send_1',     self.bka, self.bka_le1, '9' * 32)
        self.traderB  = user('onb_swdml_recv_1',     self.bkb, self.bkb_le1, '8' * 32)
        self.traderC  = user('ONBBankCReporter_3',   self.bkc, self.bkc_le1, '7' * 32)
        self.traderC2 = user('ONBBankCDFReporter_5', self.bkc, self.bkc_le2, '6' * 32)
        self.brokerA  = user('swbml_test',           self.bra, self.bra_le1, '5' * 32)
        self.users = [self.traderA, self.traderB, self.traderC, self.traderC2, self.brokerA]

    def setCurrentUser(self, fw, currentUser = None):
        """ Set up the entity factory owner, address book and other static """
        self.currentUser = currentUser or self.traderA
        fw.factories.entityFactory.SetCurrentUser(self.currentUser.partyInfo, self.currentUser.participant.partyInfo)
        fw.factories.entityFactory.SetCurrentUserName(self.currentUser.userName)
        fw.factories.entityFactory.SetCurrentParticipant(self.currentUser.participant.groupId)

        self.currentUserSession = _sw_api_NewMockSession()
        self.currentUserAddressBook = _sw_api_AddressBookWrapper(self.currentUserSession)

        for participant in self.participants:
            self.currentUserAddressBook.AddParticipant(participant.partyInfo)

        for who in self.users:
            if who != currentUser:
                self.currentUserAddressBook.AddRecipient(who.participant.groupId, who.partyInfo)

        if not hasattr(fw, 'serverFunctionCache'):
            self.loadStaticData(fw)

    def loadStaticData(self, fw):
        import os
        # Holiday calendars/ Currency holidays
        static_path = os.path.join(self.srcroot, 'py_srcroot', 'pyscal', 'static')
        for line in open(os.path.join(static_path, 'holidays.txt'), 'r').read().splitlines():
            centre, dates = line.split(',')
            fw.factories.typeFactory.SetSerialisedEntries(centre, dates)

        for line in open(os.path.join(static_path, 'ccy_holidays.txt'), 'r').read().splitlines():
            ccy, spot, centre = line.split(',')
            fw.factories.typeFactory.SetSingleCurrencyInfo(ccy, int(spot), centre)
            if ccy == 'USD':
                # FIXME: Find out where this data comes from so we can load it properly
                fw.factories.typeFactory.SetSingleCurrencyInfo('IOM', int(spot), centre)

        # Global attributes and server function responses
        fw.serverFunctionCache = GetDefaultServerFunctions()
        fw.globalAttributeCache = GetDefaultGlobalAttributes()
