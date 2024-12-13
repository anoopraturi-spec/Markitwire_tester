#! /usr/bin/env python
"""Run test trades through the API code to produce PDF entities, without
involving a server.
"""

from pyapi.swxml import ReaddressDirectDeal, GetRecipientsXml, GetRecipientXml, \
                        EvalXPath, Print, Parse, HasNode, MockSession, PrivateData
import swbml2entity
from lxml import etree

import _pyscal
import pyscal
import pyscal.factoryplus
from pyscal.tools.common import xmlFileDiff
from pyscal.tools.common import ListForker

from optparse import OptionParser

import copy
import datetime
import difflib
import os
import sys
import cStringIO
import traceback

static = pyscal.static_data

class DiffException(Exception):
    pass

def GetFixedTimeStamp():
    # Freeze the tests in time so that SWML doesn't change
    return _pyscal._sw_comn_DateTime(_pyscal._sw_comn_Date(1, 1, 2000),
                                     _pyscal._sw_comn_Time(0, 0, 0))

fw = pyscal.factoryplus.FactoriesWrapper()
fw.factories.entityFactory.SetClientType("SwapsWireAPI")
fw.factories.entityFactory.SetUserAttr('Amortising', 'T')
fw.factories.typeFactory.GetTimeStamp = GetFixedTimeStamp


def getDocsSelectionFromXml(xml):
    """Return docs selection given the xml for some swdml/swbml"""
    elems = EvalXPath(xml, '//fpml:swDocsSelection | /fpml:SWDML/fpml:swShortFormTrade/fpml:swDocsSelection')
    if len(elems) == 1:
        # else Not an equity and return None
        return str(elems[0].text)

def getDocsSubTypeFromXml(xml):
    """Return docs sub type given the xml for some swdml/swbml"""
    masterConfirmationType = EvalXPath(xml, '//fpml:masterConfirmationType | /fpml:SWDML/fpml:swShortFormTrade/fpml:swDocsType')
    if len(masterConfirmationType) != 0:
        # else Not an equity and return None
        masterConfirmationType = masterConfirmationType[0].text
        masterConfirmationAnnex = EvalXPath(xml, '//fpml:masterConfirmationAnnexType')
        if len(masterConfirmationAnnex) != 0:
            masterConfirmationAnnex = masterConfirmationAnnex[0].text
            masterConfirmationType = '%s+%s' % (masterConfirmationType, masterConfirmationAnnex)
        return docsTypesDict[masterConfirmationType][1]

def primeCDSIndex(xml):
    """Poke various things into the entity factory for CDS Index"""

    # CDS Index trades tend to have a <contractualTermsSupplement> element
    # which needs to correspond to the value returned by the server function
    # CDXGetSTSApplicablePublications. To get the return value we need
    # to look up the value of contractualTermsSupplement in the
    # "STS Publications" list in CDS Index
    key = ('CDXGetSTSApplicablePublications', '*', '*', '*', '*', '*', '*', '*')
    fw.serverFunctionCache[key] = ''
    entity = pyscal.Entity('CDS Index', fw.factories)
    pubsList = entity.entityType.FindList('STS Publications', True)
    entries = [x for x in pubsList.Values]
    elem = EvalXPath(xml, '//fpml:contractualTermsSupplement//fpml:type')[0]
    val = elem.text
    for entry in entries:
        if entry.GetData() == val:
            fw.serverFunctionCache[key] = '%s;%s;true' % (str(val), str(entry.GetDescription()))
    entity.purge()

def primeEquity(xml):
    """Poke various things into the entity factory for equities"""

    pyscal.factoryplus.shareDetails = copy.deepcopy(shareDetailsCopy)
    pyscal.factoryplus.indexDetails = copy.deepcopy(indexDetailsCopy)

    instrumentIdElems = EvalXPath(xml, '//fpml:instrumentId')
    if len(instrumentIdElems) == 0:
        # Not an equity
        return
    instrumentIds = [str(instrumentId.text) for instrumentId in instrumentIdElems if instrumentId.text]

    retval = {}

    def extractValue(xmlElemName, key, default=None):
        elems = EvalXPath(xml, xmlElemName)
        if len(elems) > 0:
            retval[key] = str(elems[0].text)
        else:
            if default:
                retval[key] = default

    extractValue('//fpml:masterConfirmationType', 'Equity Docs Type')
    extractValue('//fpml:referenceCurrency', 'Equity Currency')

    if 'Equity Currency' not in retval:
        extractValue('//fpml:currency', 'Equity Currency')

    extractValue('//fpml:exchangeId', 'Equity Exchange', 'NYS')
    extractValue('//fpml:relatedExchangeId', 'Equity Related Exchange')
    extractValue('//fpml:description', 'Equity Name', 'Made up equity name')

    if 'Equity Exchange' in retval:
        retval['Equity Holiday Centre'] = retval['Equity Exchange']

    mctElems = EvalXPath(xml, '//fpml:masterConfirmationType')

    if len(mctElems) == 0:
        return {}

    retval['Equity Docs Type'] = docsTypesDict[mctElems[0].text][0]

    swDelta = EvalXPath(xml, '//fpml:swDelta')
    swQuantity = EvalXPath(xml, '//fpml:swQuantity')
    numberOfOptions = EvalXPath(xml, '//fpml:numberOfOptions')

    if len(swDelta) and len(swQuantity) and len(numberOfOptions):
        swDelta = float(swDelta[0].text)
        swQuantity = float(swQuantity[0].text)
        numberOfOptions = float(numberOfOptions[0].text)
        retval['Futures Lot Size'] = str(numberOfOptions * swDelta / swQuantity)

    for instrumentId in instrumentIds:
        if instrumentId not in pyscal.factoryplus.shareDetails:
            pyscal.factoryplus.shareDetails[instrumentId] = retval
        if instrumentId not in pyscal.factoryplus.indexDetails:
            pyscal.factoryplus.indexDetails[instrumentId] = retval

def processShortFormSwdml(options, dealXml):
    shortFormTrade = EvalXPath(dealXml, '//fpml:swShortFormTrade')
    if len(shortFormTrade) == 0:
        return False

    assert not options.backloadnovate, '--backloadnovate is not supported for short form trades'

    # Add missing effective date to swap short form swdmls:
    swapParam = EvalXPath(dealXml,
                          "//fpml:swZCInflationSwapParameters | //fpml:swIrsParameters")

    if len(swapParam) and len(EvalXPath(shortFormTrade[0], '//fpml:adjustedEffectiveDate')) == 0:
        tradeDate = EvalXPath(shortFormTrade[0], '//fpml:tradeDate/text()')[0]

        # Create adjustedEffectiveDate equal to tradeDate
        aed = etree.Element('adjustedEffectiveDate')
        aed.text = tradeDate
        stt = EvalXPath(swapParam[0], '//fpml:swSwapTermTenor')[0]
        stt.addnext(aed)

    return True


def createEntityFromSwdml(options, dealXml, raw=True):
    if options.tradexml_in:
        is_short_form = False
        for tag, le in [('//fpml:PartyAId', senderSession.getALegalEntity()),
                        ('//fpml:PartyBId', receiverSession.getALegalEntity())]:

            elem = EvalXPath(dealXml, tag)[0]
            elem.text = le
    else:
        is_short_form = HasNode(dealXml, 'swShortFormTrade')
        if is_short_form:
            dealXml = ReaddressDirectDeal(dealXml, senderSession, receiverSession,
                                          senderLE=partyA.defaultLE.bic, receiverLE=partyB.defaultLE.bic)
        else:
            dealXml = ReaddressDirectDeal(dealXml, senderSession, receiverSession, partyCSession, partyC2Session,
                                          senderLE=partyA.defaultLE.bic, receiverLE=partyB.defaultLE.bic,
                                          thirdPartyLE=partyC.defaultLE.bic, fourthPartyLE=partyC2.defaultLE.bic)

    # Auto-detect C=C details trades and set backloadnovate flag
    def isCEQCDetailsTrade():
        productTypeElem = EvalXPath(dealXml, '//fpml:swProductType')
        if productTypeElem and len(productTypeElem) == 1:
            if productTypeElem[0].text in ['Offline Trade Credit', 'Offline Trade Rates']:
                return True
        return False

    if isCEQCDetailsTrade():
        if options.verbose:
            print 'setting backloadnovate mode = True'
        options.backloadnovate = True

    if options.backloadnovate:
        recipientXml = Print(GetRecipientsXml([receiverXml, partyCXml, partyDXml]))
    else:
        recipientXml = Print(receiverXml)

    # Examine the deal to find the specified docs sub type and poke it into our mock data
    try:
        global inPlaceMcas, inPlaceDocsSelections
        docsSubType = getDocsSubTypeFromXml(dealXml)
        docsSelection = getDocsSelectionFromXml(dealXml)

        if docsSubType == 'Private' and docsSelection:
            fw.inPlaceMcas = ';%s' % docsSubType
            fw.inPlaceDocsSelections = '9999-01-01;%s' % docsSelection
        else:
            fw.inPlaceMcas = '9999-01-01;%s' % docsSubType

        primeEquity(dealXml)

    except Exception as e:
        pass # Not an equity?

    try:
        primeCDSIndex(dealXml)
    except Exception as e:
        pass # Not a CDS Index?

    # Submit!
    if is_short_form and processShortFormSwdml(options, dealXml):
        dealType = _pyscal.SWDT_Draft
    else:
        dealType = _pyscal.SWDT_Novation if options.backloadnovate else _pyscal.SWDT_New

    privateDataXml = PrivateData(swPrivateTradeId='77777', swTradingBookId='Book1').toxml()
    raw_entity = _pyscal._sw_api_SubmitNewDeal(static.currentUserSession, Print(dealXml), privateDataXml, recipientXml, '', dealType)

    return raw_entity if raw else pyscal.Entity(raw_entity, fw.factories)

def getRootTagName(source):
    xml = Parse(source)
    tag = xml.tag
    if '}' in tag:
        tag = tag.split('}')[1] # remove namespace from tag
    return xml, tag.lower()

def getRawEntityFromSwXml(options, source, source_description):
    parsed, tag = getRootTagName(source)

    # this should work for now as generic product will live in the swml: namespace (being 5.3)
    # so even though we have trade reporting details on the generic products we should not actually
    # find them with the fpml namespaced xpath below (with the meaning of 'fpml:' worked out by swxml)
    if not options.allow_reporting_details and HasNode(parsed, '//fpml:swTradeEventReportingDetails'):
        raise Exception, 'You cannot include swTradeEventReportingDetails'

    if tag in ['swdml', 'swdmltrade']:
        try:
            return createEntityFromSwdml(options, parsed), tag
        except Exception, ex:
            raise Exception, 'source file "%s" failed %s' % (source_description, str(ex))

    elif tag == 'swbml':
        # Poke stuff needed for swbml into factories
        swbml2entity.SetUp(fw.factories)

        # guess this could lead to unexpected behaviour
        # if you run both swdml and swbml tests at the same time
        # but if you do not set this you do not get any helpful error messages
        _pyscal.API_CommonError_SetServerFactoryIndicator()

        if options.today:
            swbml2entity.SetToday(fw.factories, options.today)
        entity, readdressedDeal = swbml2entity.createEntityFromSwbml(options, parsed, source)
        return entity, tag

    else:
        raise Exception, 'Unknown root tag name "%s" in "%s"' \
                                % (tag, source_description)

def GenerateSDR(entity, swmlVersion, chat, sdr_action = 'Snapshot'):

    sdr_action = sdr_action[0].upper() + sdr_action[1:]

    usi = 'USI'
    messageId = 'M12345'
    fromDsMatchId = 'FROM'
    toDsMatchId = 'TO'
    fromBic = senderSession.getALegalEntity()
    toBic = receiverSession.getALegalEntity()
    return entity.generateSDRWithChat(
        chat = chat,
        usi = usi,
        workflow = sdr_action,
        messageId = messageId,
        fromDsMatchId = fromDsMatchId,
        toDsMatchId = toDsMatchId,
        fromBic = fromBic,
        toBic = toBic,
        sideId = entity.sideId,
        swmlVersion = swmlVersion)

def backload_novate_get_trades(entity):
    """Return old, new and novation confirmation entities"""
    # Do the backload and novate. This is usually performed by
    # chat_svr_lib when the thing is submitted.
    #
    # Need to set private booking state to released otherwise
    # the backload and novate code won't be happy. Hijacking
    # the 'ES_Transient' state used by the transient entity
    # holder is pretty bad, but getting the test to work is
    # more important
    state = entity.entity.GetState()
    entity.entity.SetStateForMigration(_pyscal.ES_Unsaved)
    entity['Private Booking State'] = 'Released'
    entity.entity.SetStateForMigration(state.GetValue())

    old_trade, novation_confirmation = entity.backloadAndNovate(
                entity.sideId,
                static.traderA.user,
                static.traderA.participant.groupId,
                static.bkc.groupId,
                static.bkb.groupId)

    # Perform novation
    new_trade = fw.factories.entityFactory.CreateNovatedEntity(
                _pyscal.UserName("system"),
                static.bkc.groupId,
                novation_confirmation.entity,
                old_trade.entity,
                _pyscal.NIR_Transferor)
    new_trade = pyscal.Entity(new_trade, fw.factories)
    new_trade.entity.BumpPrivateVersionIfNeeded(None)
    return old_trade, new_trade, novation_confirmation

def process_file(options, filename):

    def doAffirmWithNoChanges(entity, swdml):
        raw_copy = entity.entity.CreateCopy(static.traderA.userName, entity.sideId)
        copy = pyscal.Entity(raw_copy, fw.factories)

        diff = entity.entity.Compare(raw_copy)
        if diff.AreAnyBilateralNonSystem(False):
            print 'error: There are ALREADY CHANGES!'
            for change in diff.Changes:
                print '%s: %s was "%s" and is now "%s" after CreateCopy entity type is %s' % (filename,
                    change.GetName(),
                    str(entity[change.GetName()]),
                    str(copy[change.GetName()]),
                    entity.compoundTypeName
                    )
                print change, change.GetName()
            raise DiffException()

        attrs_1 = cStringIO.StringIO()
        attrs_2 = cStringIO.StringIO()
        entity.dump(attrs_1)
        dealType = _pyscal.SWDT_New
        _pyscal._sw_api_AffirmDealWithChanges(static.currentUserSession, dealType,
                    swdml, "test affirm by rtapi", entity.entity)
        entity.dump(attrs_2)
        attrs_1 = attrs_1.getvalue().split("\n")
        attrs_2 = attrs_2.getvalue().split("\n")

        diff = entity.entity.Compare(raw_copy)
        if diff.AreAnyBilateralNonSystem(False):
            print 'Bilateral non-system changes detected (%s)' % source_filename

            for change in diff.Changes:
                print '%s was "%s" and is now "%s"' % (change.GetName(),
                    str(copy[change.GetName()]), str(entity[change.GetName()]))
                print change, change.GetName()

            # Perform diff
            diff_lines = [l for l in difflib.unified_diff(attrs_1, attrs_2,
                          fromfile='original entity', tofile='affirmed entity')]
            if diff_lines:
                print '''error: diffs after null affirmation
This probably means that some attributes are not being
put into the generated swml so that when the deal is
affirmed using the swdml from DealGetSWDML you end up with
a different entity'''
                print '\n'.join(diff_lines)
            else:
                if options.verbose:
                    print 'No diffs'
            raise DiffException()

    def get_attrs_list(attrs):
        # Attributes which are allowed to change in 'full roundtrip' mode.
        # eg. GUIDs like origiator, recipient etc.
        # NOTE: these are used to string match by prefix, hence type specifier added to
        # ensure good match. (Otherwise can match 'Originator's Date' etc. too!)
        ignore = ( 'Originator[TT_String]',
                   'Recipient[TT_String]',
                   'Version Originator[TT_String]',
                   'Incoming Side[TT_String]',
                   'Outgoing Side[TT_String]',
                   'Private Internal Trade ID[TT_string]' )

        return [a for a in attrs.getvalue().split('\n') if not a.lstrip().startswith(ignore)]


    if options.verbose:
        print 'Processing file "%s"' % filename

    # Accept either the swXml or the swml filename
    # 'xxx.xml.swml' file is generated from 'xxx.xml' with -u.
    if filename.endswith('.swml'):
        file_bits = filename.split('.')
        maybe_version = file_bits[-2]

        import re
        if re.match(r"\d+_\d+", maybe_version):
            options.swml_version = maybe_version
            source_filename = '.'.join(file_bits[:-2])
        else:
            source_filename = filename[:-len('.swml')]

        tradexml_filename = source_filename + '.tradexml'
        swml_filename = filename
    else:
        source_filename = filename
        if options.swml_version and options.swml_version != '9999.0':
            import re
            version = re.sub(r"\D", '_', options.swml_version)
            swml_filename = source_filename + ('.%s.swml' % version)
        else:
            swml_filename = source_filename + '.swml'

    if not os.path.exists(source_filename):
        raise Exception, 'source file "%s" does not exist' % source_filename

    # Create entity from reference swXml file and generate attribute dump
    tagName = None
    if options.tradexml_in:
        with open(tradexml_filename) as f:
            raw_entity, _ = getRawEntityFromSwXml(options, f.read(), tradexml_filename)
    else:
        with open(source_filename) as f:
            raw_entity, tagName = getRawEntityFromSwXml(options, f.read(), source_filename)
    entity = pyscal.Entity(raw_entity, fw.factories)

    if options.trade_date:
        state = entity.entity.GetState()
        entity.entity.SetStateForMigration(_pyscal.ES_Unsaved)
        entity['Trade Date'] = options.trade_date
        entity['Start Date'] = options.trade_date
        entity.entity.SetStateForMigration(state.GetValue())

    # For backload and novate trades the new trade is more interesting
    # than the hybrid trade 'vehicle' that's produced by the swdml
    if options.backloadnovate:
        old_trade, new_trade, novation_confirmation = backload_novate_get_trades(entity)
        entity = new_trade

    # Create output stream for dumping
    if options.dump_attributes or options.dump_swml or \
       options.dump_swdml or options.print_selection_description or options.dump_sdr:
        if options.output:
            ostream = open(options.output, 'w')
        else:
            ostream = sys.stdout

    # Print selection description
    if options.print_selection_description:
        ostream.write(entity.selectionDescription)

    # Create entity_dump
    if options.dump_attributes:
        if options.output_default:
            ostream.close()
            ostream = open(source_filename + '.entity_dump', 'w')
            if options.verbose:
                print 'Writing attributes dump to "%s.entity_dump"' % source_filename

        ostream.write('<-- entity attribute dump -->\n')
        ostream.write('<-- File generated by %s from %s -->\n' % (sys.argv[0], source_filename))
        ostream.write('<-- source: %s -->\n' % source_filename)
        entity.dump(ostream)

    if tagName is None:
        with open(source_filename) as f:
            parsed, tagName = getRootTagName(f.read())

    entity.applicationId = 12345

    # Only validate when generating. When checking, skip validation as we
    # compare the generated file to the checked in version which was validated
    # when it was generated.
    pyscal.setCfg('SWML/validate/SWML={}'.format(['y','n'][options.check]))
    if tagName == 'swbml':
        chat = entity.getChat()
    else:
        if options.backloadnovate:
            chat = novation_confirmation.getNovationChat()
        else:
            chat = entity.getChat()
        if options.dump_sdr | options.update_sdr:
            sdr = GenerateSDR(entity, options.swml_version, chat, options.action_sdr)

    swml = entity.generateSWMLWithChat(chat, swmlVersion=options.swml_version)

    if options.check:
        diff_lines = xmlFileDiff(swml, swml_filename)
        if diff_lines:
            print 'error: diffs encountered processing "%s"' % swml_filename
            print '\n'.join(diff_lines)
            raise DiffException()
        else:
            if options.verbose:
                print 'No diffs'

    if options.update_swml or options.update_sdr:

        filename = swml_filename
        if options.update_sdr:
            filename = '%s.%s.sdr' % (filename[:-5], options.action_sdr)
        # Always update files with expected content, regardless
        # what the existing content is or whether the file exists
        with open(filename, 'w') as f:
            f.write(swml)

    # Create swml dump
    if options.dump_swml or options.dump_sdr:
        if options.output_default:
            ostream.close()
            ostream = open(swml_filename, 'w')
            if options.verbose:
                print 'Writing swml dump to "%s"' % swml_filename
        ostream.write(swml)

    if source_filename.find("swbml.xml") != -1:
        # The rest of this is not yet implemented for swbml
        return entity

    if options.check or options.dump_swdml or options.full_roundtrip or options.check_affirm:
        swml = entity.generateSWMLWithChat(chat, swmlVersion=options.swml_version)
        swdml = _pyscal._sw_api_GetSWDMLfromSWML(swml, static.currentUserSession)

    # Create swdml dump
    if options.dump_swdml:
        ostream.write(swdml)
        ostream.close()

    if source_filename.find("%ssf_swdml%s" % (2*(os.path.sep,))) != -1:
        # Affirming for short form swdml doesn't work
        return entity

    # Perform a 'null' affirmation and check that the entity
    # is unchanged
    if options.check:
        if not options.backloadnovate:
            # Check non-backload and novate trades
            # This is the simple case of calling AffirmDealWithChanges with
            # the generated SWDML
            doAffirmWithNoChanges(entity, swdml)
        else:
            # Now you actually affirm the novation confirmation using
            # the swdml for the new trade!
            doAffirmWithNoChanges(novation_confirmation, swdml)

    # Full roundtrip involves creating an entity from the SWDML that
    # was generated from the first entity
    if options.full_roundtrip:
        raw_entity_2, _ = getRawEntityFromSwXml(options, swdml, 'generated swxml')
        entity_2 = pyscal.Entity(raw_entity_2, fw.factories)
        attrs_1 = cStringIO.StringIO()
        attrs_2 = cStringIO.StringIO()
        entity.dump(attrs_1)
        entity_2.dump(attrs_2)
        entity_2.purge()

        # Perform diff (ignoring some internal attributes
        # which can vary between distinct trades)
        diff_lines = [l for l in difflib.unified_diff(
                                    get_attrs_list(attrs_1),
                                    get_attrs_list(attrs_2),
                                    fromfile='original entity',
                                    tofile='roundtripped entity')
                     ]
        if diff_lines:
            print 'error: diffs after entity roundtrip'
            print '\n'.join(diff_lines)
            raise DiffException()
        else:
            if options.verbose:
                print 'No diffs'

    return entity



################## Setup ##################
srcroot = os.getenv('SW_UNIT_TEST_SRCROOT')

# Initialise config
pyscal.setCfg('SWML/validate/SWML=y')
pyscal.setCfg('SWML/validate/SWDML=y')
pyscal.setCfg('Server/EnqueueReports=n')

#
partyA, partyB, partyC, partyC2 = static.traderA, static.traderB, static.traderC, static.traderC2
mkMock = lambda who: MockSession(who.participant.shortName, who.defaultLE.bic, who.name)
senderSession, receiverSession, partyCSession, partyC2Session = [mkMock(who) for who in partyA, partyB, partyC, partyC2]

# Unfortunately there's an arbitrary mapping between the
# <masterConfirmationType> string and docs type/docs sub type which is coded
# in the extract stylesheets and needs to be hard-coded again here
# (and believe it or not there are strings that map 200X to 200Y)
docsTypesDict = {
        'ISDA2007EquityFinanceSwapEuropean': ('European Master', '2007 ISDA'),
        'ISDA2009EquitySwapAmericas': ('Americas Master', '2009 ISDA'),
        'EquitySwapEuropePrivate': ('European Master', 'Private'),
        'EquitySwapAEJPrivate': ('AEJ Master', 'Private'),
        'ISDA2005EquityAsiaExcludingJapanInterdealer': ('AEJ Master', '2006 ISDA'),
        'EquitySwapAmericasPrivate': ('Americas Master', 'Private'),
        'EquityOptionAmericasPrivate': ('Americas Master', 'Private'),
        'ISDA2009EquityAmericas': ('Americas Master', '2009 ISDA'),
        'ISDA2009EquityAmericas+ISDA2009IndexShareOptionAmericas': ('Americas Master', '2009 ISDA'),
        'ISDA2008EquityAmericas': ('Americas Master', '2008 ISDA'),
        'ISDA2004EquityAmericasInterdealer': ('Americas Master', '2004 Interdealer'),
        'ISDA2008EquityAsiaExcludingJapan': ('AEJ Master', '2008 ISDA'),
        'ISDA2008EquityFinanceSwapAsiaExcludingJapan': ('AEJ', '2008 ISDA'),
        'ISDA2008EquityJapanese': ('Japanese Master', '2008 ISDA'),
        'ISDA2005EquityJapaneseInterdealer': ('Japanese Master', '2005 ISDA'),
        'EquityOptionEuropePrivate': ('European Master', 'Private'),
        'EquitySwapGlobalPrivate': ('Global Master', 'Private'),
        'EquitySwapPanAsiaPrivate': ('PanAsia Master', 'Private'),
        'ISDA2007EquityEuropean': ('European Master', '2007 ISDA'),
        'ISDA2007EquityEuropean+ISDA2009EquityEuropeanIS': ('European Master', '2007 ISDA'),
        'EmergingEquitySwapIndustry': ('Emerging Master', 'Industry'),
        'ISDA2009EquityEuropeanInterdealer': ('European Master', '2009 ISDA'),
        'ISDA2009EquityEuropeanInterdealer+ISDA2009IndexSwapEuropeanInterdealer': ('European Master', '2009 ISDA'),
        'ISDA2009EquityEuropeanInterdealer+ISDA2009EquityEuropeanInterdealerAnnexSS': ('European Master', '2009 ISDA'),
        'ISDA2009EquityEuropeanInterdealer+ISDA2010FairValueShareSwapEuropeanInterdealer': ('European Master', '2009 ISDA (FVSS)'),
        'ISDA2010EquityEMEAInterdealer': ('EMEA Master', '2010 ISDA'),
        'ISDA2010EquityEMEAInterdealer+ISDA2010IndexShareOptionEMEAInterdealer': ('EMEA Master', '2010 ISDA'),
        '2006DividendSwapEuropeanInterdealer': ('European Master', '2006 Interdealer'),
        'ISDA2008DividendSwapJapan': ('Japanese Master', '2008 ISDA'),
        'DividendSwapAmericasPrivate': ('Americas Master', 'Private'),
        'ISDA2009EquitySwapPanAsia': ('PanAsia Master', '2009 ISDA'),
        'ISDA2007DispersionVarianceSwapEuropean': ('European Master', '2007 ISDA'),
        'ISDA2003CreditNorthAmerican': ('North American Corporate', ''),
        'ISDA2003CreditSingapore': ('Singapore Corporate', ''),
        '2005VarianceSwapEuropeanInterdealer': ('European Master', '2005 Interdealer'),
        'EquityCliquetOptionPrivate': ('Cliquet Master', 'Private'),
        'EquitySpreadOptionAmericasPrivate': ('Spread Master', 'Private'),
        'EquitySpreadOptionAmericasISDA2008': ('Spread Master', '2008 ISDA'),
        'EquitySpreadOptionAmericasISDA2009': ('Spread Master', '2009 ISDA'),
        '2004EquityEuropeanInterdealer': ('European Master', '2004 Interdealer'),
    }

# Horrible workaround
shareDetailsCopy = copy.deepcopy(pyscal.factoryplus.shareDetails)
indexDetailsCopy = copy.deepcopy(pyscal.factoryplus.indexDetails)

# Set the current user/participant
static.setCurrentUser(fw)
static.currentUserSession.SetEntityFactory(fw.factories.entityFactory)

receiverXml = GetRecipientXml('partyB', partyB.participant.shortName, [partyB.name])
partyCXml = GetRecipientXml('partyC', partyC.participant.shortName, [partyC.name])
partyDXml = GetRecipientXml('partyD', partyC2.participant.shortName, [partyC2.name])

if __name__ == "__main__":

    # Parse command line
    parser = OptionParser(description=__doc__)
    parser.add_option('-c', '--check',
        action='store_true', default=False, dest='check',
        help='Check the output of a previous invocation of %s' % sys.argv[0])
    parser.add_option('-u', '--update-swml',
        action='store_true', default=False, dest='update_swml',
        help='Update/generate an swml (dump) file')
    parser.add_option('--backloadnovate',
        action='store_true', default=False, dest='backloadnovate',
        help='Use backload and novate workflow')
    parser.add_option('--dump-attributes',
        action='store_true', default=False, dest='dump_attributes',
        help='Dump the attributes of the resulting pdf entity')
    parser.add_option('--output', dest='output',
        help='Specify a file to write output to, ' \
             'by default output is written to stdout. ' \
             'Written files can be pass back with the --check option')
    parser.add_option('--output-default',
        action='store_true', default=False, dest='output_default',
        help='Write output to default filename')
    parser.add_option('--original-source', dest='original_source',
        help='For use with check mode, specify the original swdml/swbml ' \
             'source file, by default this is derived from the swml filename')
    parser.add_option('--dump-swml',
        action='store_true', default=False, dest='dump_swml',
        help='Spit out swml')
    parser.add_option('--dump-sdr',
        action='store_true', default=False, dest='dump_sdr',
        help='Experimental feature. Use on its own. Spit out swml in an sdr wrapper (for the rates trade repository)')
    parser.add_option('--update-sdr',
        action='store_true', default=False, dest='update_sdr',
        help='Experimental feature. Update swml wrapped in an <sdr> element (for the rates trade repository)')
    parser.add_option('--action-sdr',
        default='snapshot', dest='action_sdr',
        help='Action to be applied when creating sdr swml. One of snapshot, termination or exit (default: %default)')
    parser.add_option('--dump-swdml',
        action='store_true', default=False, dest='dump_swdml',
        help='Spit out swdml (calls SW_GetSWDMLfromSWML)')
    parser.add_option('--check-affirm',
        action='store_true', default=False, dest='check_affirm',
        help='Check null affirmation')
    parser.add_option('--full-roundtrip',
        action='store_true', default=False, dest='full_roundtrip',
        help='Perform a full roundtrip test')
    parser.add_option('--print-selection-description',
        action='store_true', default=False, dest='print_selection_description',
        help='Print the selection description for the entity')
    parser.add_option('--set-mcastring', dest='mcastring',
        help='Specify a value for the MCA string, ' \
             'e.g. 2005-01-01;2005 ISDA;2001-01-01;2004 Interdealer')
    parser.add_option('--set-today', dest='today',
        help='Specify a value for today\'s date, format = YYYY-MM-DD')
    parser.add_option('--set-trade-date', dest='trade_date',
        help='Specify a value for trade\'s date, format = YYYY-MM-DD')
    parser.add_option('--swml-version', dest='swml_version', default='9999.0',
        help='Request a specific SWML version. ' \
             'By Default the recommended SWML version is requested')
    parser.add_option('--tradexml-in', dest='tradexml_in',
            action='store_true', default=False,
            help='Source file contains trade xml')
    parser.add_option('-v', '--verbose',
        action='store_true', dest='verbose', default=False,
        help='Verbose mode')
    parser.add_option('--allow-reporting-details',
                      dest='allow_reporting_details', default=False,
                      action='store_true',
                      help='Allow swTradeEventReportingDetails in the swdml/swbml (default %default)')
    parser.add_option('--fork-every', dest='fork_every',
                      help='linux only - keep forking new processes until each one is processing at most N files')
    (options, args) = parser.parse_args()

    if options.check and options.update_swml:
        parser.error('Conflicting options: check and update-swml')

    if options.update_sdr or options.dump_sdr:
        if options.update_swml or options.dump_swml:
            parser.error('dump-sdr is experimental and not to be mixed with swml generation')

        if options.swml_version != '9999.0':
            parser.error('dump-sdr determines the version of swml to output according to the type of product so do not set the version')

    if options.action_sdr not in ('snapshot', 'termination', 'exit'):
        parser.error('action-sdr value not recognised')

    # Parse today
    if options.today:
        year, month, day = [int(x) for x in options.today.split('-')]
        print 'Today\'s date has been set to: %s' % options.today
        #entity.typeFactory.SetToday(year, month, day)

    if options.verbose:
        print '_pyscal location: %s' % _pyscal.__file__
        print 'srcroot: %s' % srcroot

    if options.mcastring:
        inPlaceMcas = options.mcastring

    # Avoid creating defaults entities when using PDF contexts
    _pyscal.PDF_Context_SetDontCreateDefaults()

    with ListForker(args, options.fork_every) as forker:
        if options.verbose:
            print 'processing {} files'.format(len(forker.jobs))

        tests = 0
        passed = 0
        for file_ in forker.jobs:
            tests = tests + 1
            try:
                if options.today:
                    fw.factories.typeFactory.SetToday(year, month, day)
                entity = process_file(copy.deepcopy(options), file_)
                passed = passed + 1
                entity.purge()
            except KeyboardInterrupt as e:
                # Specifically allow ctrl-c
                raise
            except DiffException as e:
                print 'error: diffs processing file %s' % file_
            except Exception as e:
                print '%s:0: error: %s' % (file_, str(e))
                traceback.print_exc()

        if options.verbose:
            print 'Ran %i tests, %i passed' % (tests, passed)

    success = tests == (passed) and not forker.child_process_failed
    exit_fn = os._exit if forker.am_child else sys.exit
    exit_fn(0 if success else 1)
