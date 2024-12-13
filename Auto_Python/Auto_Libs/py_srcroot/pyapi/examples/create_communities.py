#!/usr/bin/env python

from collections import defaultdict
from functools import wraps
import argparse
import datetime
import imp
import importlib
import inspect
import logging
import os
import pprint
import pyapi
import sys
from pyapi.util import PyAPITestCase

log = logging.getLogger()
handler_info = logging.StreamHandler(sys.stdout)
handler_info.setLevel(logging.INFO)
log.addHandler(handler_info)
log.setLevel(logging.DEBUG)


from db_ops import (AddGroupGroupSubscriberProduct, ActivateParticipant, CreateSimpleCommunity,
    CreateSubscriber, CreateLE, GrantPermissions, SetUserAttribute, SetParticipantAttribute,
    GrantPermissionsLists, GrantPLEToUser, Grant2WayInteropPerm, Grant2WayLEPermissions,
    AddProductClearingHouse, AddCHMembership, change_db, SetMasterConfirmationDate, GrantBooks,
    GrantBrokerCode, GrantBrokerToUser, GrantTSToPart, GrantTSToUser, DeleteCommunity, GetUserAttribute, GrantResToPart, MakeUserAI, AddCHProductSupport,
    RevokeLEFromUser, RevokeIGFromUser, SetLEAttribute, SetLECountry, SetLELEReportAgree,
    SetLEReportingClassification, SetLERepRegimePrefs, SetLERepETPrefs, SetLERepProductGroupPrefs, SetLERepTypePrefs,
    SetUserDescription, UnsubscribeIGFromUser, UserExists, DeleteCommunity, RevokePermissionsLists,
    CreateUser, SetLEIdentifier)
import db_ops


MCAs = """CDS Index,CDX EM,,,02/12/2008,,,,
CDS Index,CDX EM DIV,,,03/08/2009,,,,
CDS Index,CDX NA,,,02/01/2009,,,,
CDS Index,iTraxx AEJ,,,02/01/2009,,,,
CDS Index,iTraxx Australia,,,01/09/2008,,,,
CDS Index,iTraxx Europe,,,02/10/2006,,,,
CDS Index,iTraxx Japan,,,06/08/2007,,,,
CDS Index,Master Agreement,,,01/01/2001,,,,
CDS Master,2003 Asia-Pacific,,,09/04/2009,,,,
CDS Master,2003 European-North American,,,03/01/2005,,,,
CDS Master,2004 Sovereign,,,05/12/2005,,,,
CDS Matrix,Master Agreement,,,01/01/2007,,,,
Equity Dispersion Variance Swap,European Master.2007 ISDA,,,01/05/2012,,,,
Equity Index Dividend Swap,Americas Master.Private,,,01/01/2011,,,,
Equity Index Dividend Swap,European Master.2006 Interdealer,,,07/01/2008,,,,
Equity Index Dividend Swap,Japanese Master.2008 ISDA,,,03/12/2007,,,,
Equity Index Option,AEJ Master.2006 ISDA,,,15/07/2008,,,,
Equity Index Option,AEJ Master.2008 ISDA,Market Type,Open,15/07/2008,,,,
Equity Index Option,AEJ Master.2008 ISDA,Market Type,Closed,01/04/2011,,,,
Equity Index Option,Americas Master.2004 Interdealer,,,15/07/2008,,,,
Equity Index Option,Americas Master.2008 ISDA,,,15/07/2008,,,,
Equity Index Option,Americas Master.2009 ISDA,,,18/02/2013,,,,
Equity Index Option,Cliquet Master.Private,,,01/01/2012,,,,
Equity Index Option,EMEA Master.2010 ISDA,,,01/01/2011,,,,
Equity Index Option,EMEA Master.Private,,,01/01/2011,,,,
Equity Index Option,European Master.2004 Interdealer,,,07/10/2008,,,,
Equity Index Option,European Master.2007 ISDA,,,15/07/2008,,,,
Equity Index Option,Japanese Master.2005 ISDA,,,15/07/2008,,,,
Equity Index Option,Japanese Master.2008 ISDA,,,15/07/2008,,,,
Equity Index Option,Spread Master.2008 ISDA,,,01/01/2012,,,,
Equity Index Option,Spread Master.2009 ISDA,,,01/01/2012,,,,
Equity Index Option,Spread Master.Private,,,01/01/2012,,,,
Equity Index Swap,AEJ Master.2005 ISDA,,,01/01/2005,,,,
Equity Index Swap,AEJ Master.Private,,,01/01/2009,,,,
Equity Index Swap,Americas Master.2004 Interdealer,,,01/01/2004,,,,
Equity Index Swap,Americas Master.2009 ISDA,,,01/01/2009,,,,
Equity Index Swap,Americas Master.Private,Annex,Annex 3,01/01/2009,,,,
Equity Index Swap,Americas Master.Private,Annex,Annex 2,01/01/2009,,,,
Equity Index Swap,Americas Master.Private,Annex,Annex 1,01/01/2009,,,,
Equity Index Swap,Emerging Master.Industry,,,02/04/2013,,,,
Equity Index Swap,European Master.2007 ISDA,,,01/07/2010,,,,
Equity Index Swap,European Master.2009 ISDA,,,03/07/2012,,,,
Equity Index Swap,European Master.Private,Annex,Annex 1,01/01/2011,,,,
Equity Index Swap,Global Master.Private,,,02/07/2012,,,,
Equity Index Swap,PanAsia Master.2009 ISDA,,,01/01/2011,,,,
Equity Index Swap,PanAsia Master.Private,,,25/06/2013,,,,
Equity Index Variance Swap,AEJ Master.2007 ISDA,,,06/10/2008,,,,
Equity Index Variance Swap,Americas Master.2004 Interdealer,,,15/07/2008,,,,
Equity Index Variance Swap,Americas Master.2007 ISDA,,,06/10/2008,,,,
Equity Index Variance Swap,European Master.2005 Interdealer,,,08/12/2008,,,,
Equity Index Variance Swap,European Master.2007 ISDA,,,03/11/2008,,,,
Equity Index Variance Swap,Japanese Master.2006 ISDA,,,03/11/2008,,,,
Equity Share Dividend Swap,Americas Master.Private,,,01/01/2011,,,,
Equity Share Dividend Swap,European Master.2006 Interdealer,,,05/06/2008,,,,
Equity Share Option,AEJ Master.2006 ISDA,,,03/11/2008,,,,
Equity Share Option,AEJ Master.2008 ISDA,Market Type,Closed,01/04/2011,,,,
Equity Share Option,AEJ Master.2008 ISDA,Market Type,Open,15/07/2008,,,,
Equity Share Option,Americas Master.2004 Interdealer,,,15/07/2008,,,,
Equity Share Option,Americas Master.2008 ISDA,,,01/01/2008,,,,
Equity Share Option,Americas Master.2009 ISDA,,,01/01/2009,,,,
Equity Share Option,EMEA Master.2010 ISDA,,,01/01/2011,,,,
Equity Share Option,EMEA Master.Private,,,01/01/2011,,,,
Equity Share Option,European Master.2004 Interdealer,,,01/01/2001,,,,
Equity Share Option,European Master.2007 ISDA,,,07/07/2008,,,,
Equity Share Option,Japanese Master.2005 ISDA,,,06/10/2008,,,,
Equity Share Option,Japanese Master.2008 ISDA,,,15/07/2008,,,,
Equity Share Swap,AEJ Master.2005 ISDA,,,01/01/2005,,,,
Equity Share Swap,AEJ Master.2008 ISDA,,,01/01/2009,,,,
Equity Share Swap,AEJ Master.Private,,,01/01/2009,,,,
Equity Share Swap,Americas Master.2004 Interdealer,,,01/01/2004,,,,
Equity Share Swap,Americas Master.2009 ISDA,,,01/01/2009,,,,
Equity Share Swap,Americas Master.Private,Annex,Annex 2,01/01/2009,,,,
Equity Share Swap,Americas Master.Private,Annex,Annex 3,01/01/2009,,,,
Equity Share Swap,Americas Master.Private,Annex,Annex 1,01/01/2009,,,,
Equity Share Swap,European Master.2007 ISDA,,,01/01/2007,,,,
Equity Share Swap,European Master.2009 ISDA,,,01/11/2009,,,,
Equity Share Swap,European Master.2009 ISDA (FVSS),,,01/01/2011,,,,
Equity Share Swap,European Master.Private,Annex,Annex 3,01/01/2009,,,,
Equity Share Swap,European Master.Private,Annex,Annex 2,01/01/2009,,,,
Equity Share Swap,European Master.Private,Annex,Annex 1,01/01/2009,,,,
Equity Share Swap,Global Master.Private,,,03/07/2012,,,,
Equity Share Swap,PanAsia Master.2009 ISDA,,,01/01/2009,,,,
Equity Share Variance Swap,AEJ Master.2007 ISDA,,,06/10/2008,,,,
Equity Share Variance Swap,Americas Master.2004 Interdealer,,,14/07/2008,,,,
Equity Share Variance Swap,Americas Master.2007 ISDA,,,06/10/2008,,,,
Equity Share Variance Swap,European Master.2005 Interdealer,,,06/10/2008,,,,
Equity Share Variance Swap,European Master.2007 ISDA,,,06/10/2008,,,,
Equity Share Variance Swap,Japanese Master.2006 ISDA,,,06/10/2008,,,,"""

CORP_ACTIONS = [
'Equity Index Option,AEJ Master.2006 ISDA,,,15/07/2008,,,,',
'Equity Index Option,AEJ Master.2008 ISDA,Market Type,Open,15/07/2008,,,,',
'Equity Index Option,AEJ Master.2008 ISDA,Market Type,Closed,01/04/2011,,,,',
'Equity Index Option,Americas Master.2004 Interdealer,,,15/07/2008,,,,',
'Equity Index Option,Americas Master.2008 ISDA,,,15/07/2008,,,,',
'Equity Index Option,Americas Master.2009 ISDA,,,18/02/2013,,,,',
'Equity Index Option,Cliquet Master.Private,,,01/01/2012,,,,',
'Equity Index Option,EMEA Master.2010 ISDA,,,01/01/2011,,,,',
'Equity Index Option,EMEA Master.Private,,,01/01/2011,,,,',
'Equity Index Option,European Master.2004 Interdealer,,,07/10/2008,,,,',
'Equity Index Option,European Master.2007 ISDA,,,15/07/2008,,,,',
'Equity Index Option,Japanese Master.2005 ISDA,,,15/07/2008,,,,',
'Equity Index Option,Japanese Master.2008 ISDA,,,15/07/2008,,,,',
'Equity Index Variance Swap,AEJ Master.2007 ISDA,,,06/10/2008,,,,',
'Equity Index Variance Swap,Americas Master.2004 Interdealer,,,15/07/2008,,,,',
'Equity Index Variance Swap,Americas Master.2007 ISDA,,,06/10/2008,,,,',
'Equity Index Variance Swap,European Master.2005 Interdealer,,,08/12/2008,,,,',
'Equity Index Variance Swap,European Master.2007 ISDA,,,03/11/2008,,,,',
'Equity Index Variance Swap,Japanese Master.2006 ISDA,,,03/11/2008,,,,',
'Equity Share Option,AEJ Master.2006 ISDA,,,03/11/2008,,,,',
'Equity Share Option,AEJ Master.2008 ISDA,Market Type,Closed,01/04/2011,,,,',
'Equity Share Option,AEJ Master.2008 ISDA,Market Type,Open,15/07/2008,,,,',
'Equity Share Option,Americas Master.2004 Interdealer,,,15/07/2008,,,,',
'Equity Share Option,Americas Master.2008 ISDA,,,01/01/2008,,,,',
'Equity Share Option,Americas Master.2009 ISDA,,,01/01/2009,,,,',
'Equity Share Option,EMEA Master.2010 ISDA,,,01/01/2011,,,,',
'Equity Share Option,EMEA Master.Private,,,01/01/2011,,,,',
'Equity Share Option,European Master.2004 Interdealer,,,01/01/2001,,,,',
'Equity Share Option,European Master.2007 ISDA,,,07/07/2008,,,,',
'Equity Share Option,Japanese Master.2005 ISDA,,,06/10/2008,,,,',
'Equity Share Option,Japanese Master.2008 ISDA,,,15/07/2008,,,,',
'Equity Share Variance Swap,AEJ Master.2007 ISDA,,,06/10/2008,,,,',
'Equity Share Variance Swap,Americas Master.2004 Interdealer,,,14/07/2008,,,,',
'Equity Share Variance Swap,Americas Master.2007 ISDA,,,06/10/2008,,,,',
'Equity Share Variance Swap,European Master.2005 Interdealer,,,06/10/2008,,,,',
'Equity Share Variance Swap,European Master.2007 ISDA,,,06/10/2008,,,,',
'Equity Share Variance Swap,Japanese Master.2006 ISDA,,,06/10/2008,,,,']


def CreateAllMCAs(bics, products_filter=None, skip_mca_docs=[]):
    if products_filter is not None and not products_filter: return
    for MCA in MCAs.split('\n'):
        product, docs, detail_t, detail_n, conf_date = MCA.split(',')[:5]
        if products_filter and product not in products_filter and 'All' not in products_filter: continue
        if docs in skip_mca_docs: continue
        corp_action = 'T' if MCA in CORP_ACTIONS else 'F'
        SetMasterConfirmationDate(bics, bics, docs, product, conf_date, detail_t, detail_n, corp_action)


class ParticipantConfiguration(object):
    def __init__(self, name):
        self.name = name
        self.add_trade_sources = []
        self.data_sources = ['RED', 'RED Index', 'DataScope']
        self.broker_codes = []


class ClearingHouseConfiguration(object):
    def __init__(self, participant_name, bic):
        self.participant_name = participant_name
        self.bic = bic
        self.members = []
        self.products = []
        self.product_les = []


class LegalEntityConfiguration(object):
    def __init__(self, participant, name, created=True):
        self.participant = participant
        self.name = name
        self.is_singlesided = False
        self.is_clearinghouse = False
        self.is_subscriber = False
        self.is_broker = False
        self.country = None
        self.created = created  # most LEs are created automatically by swcomunity
        self.attributes = {}

        # reporting settings:
        self.reporting_classifications = []
        self.rep_product_group_prefs = []
        self.rep_type_prefs = []
        self.rep_et_prefs = []
        self.lele_report_agreements = []
        self.identifiers = []
        self.regime_config = []

    def __str__(self):
        return '%s/%s' % (self.participant, self.name)

    def add_rep_classification(self, *args):
        classification = LEReportingClassification(*args)
        self.reporting_classifications.append(classification)
        return classification

    def add_rep_product_group_prefs(self, *args):
        rep_product_group_prefs = LERepProductGroupPrefs(*args)
        self.rep_product_group_prefs.append(rep_product_group_prefs)
        return rep_product_group_prefs

    def add_rep_type_prefs(self, *args):
        rep_type_prefs = LERepTypePrefs(*args)
        self.rep_type_prefs.append(rep_type_prefs)
        return rep_type_prefs

    def add_rep_et_prefs(self, product_group, entity_type, p43, p45):
        self.rep_et_prefs.append({'product_group': product_group,
                                  'entity_type': entity_type,
                                  'p43': p43, 'p45': p45})

    def add_lele_report_agree(self, le2, regime, product_group, ssp_rcp):
        self.lele_report_agreements.append((le2, regime, product_group, ssp_rcp))

    def add_identifier(self, issuer, identifier, issuer_type):
        self.identifiers.append((issuer, identifier, issuer_type))

    def add_regime_config(self, *args):
        regime_config = LERegimeConfig(*args)
        self.regime_config.append(regime_config)
        return regime_config

class LEReportingClassification(object):
    def __init__(self, regime, product_group, code, clearing_category,
                 affiliate='F', guaranteed='F', clearing_exempt='F',
                 foreign_branch='F', subst_compliance='F'):
        self.regime = regime
        self.product_group = product_group
        self.code = code
        self.clearing_category = clearing_category
        self.affiliate = affiliate
        self.guaranteed = guaranteed
        self.clearing_exempt = clearing_exempt
        self.foreign_branch = foreign_branch
        self.subst_compliance = subst_compliance

        self.effective_date = None

    def clear_additional_flags(self):
        self.clearing_exempt = ''
        self.affiliate = ''
        self.foreign_branch = ''
        self.guaranteed = ''
        self.subst_compliance = ''


class LERepProductGroupPrefs(object):
    def __init__(self, regime, description, product_group,
                 required_to_report, exclude_from_reporting,
                 destination,generate_usi='F',mandatory_clearing='F'):
        self.regime = regime
        self.description = description
        self.product_group = product_group
        self.required_to_report = required_to_report
        self.exclude_from_reporting = exclude_from_reporting
        self.destination = destination

        self.generate_usi = generate_usi
        self.mandatory_clearing = mandatory_clearing
        self.determine_jurisdiction = ''
        self.omit_cpty_usfin_ind = 'F'


class LERegimeConfig(object):
    def __init__(self, regime, corp_sector, eea_member=None, address=None):
        if address is None: address = 6*[None]
        self.regime = regime
        self.corp_sector = corp_sector
        self.eea_member = eea_member
        self.address = address


class LERepTypePrefs(object):
    def __init__(self, regime, product_group, report, trade, template, agreement):
        self.regime = regime
        self.product_group = product_group
        self.report_type = report
        self.trade_type = trade
        self.template_type = template
        self.agreement_type = agreement

        self.broker = ''
        self.cpty = ''
        self.unverified = ''


class UserConfiguration(object):
    def __init__(self, participant, name, created=True):
        self.participant = participant
        self.name = name
        self.is_ai = False
        self.add_books = []
        self.add_permitted_les = []
        self.add_trade_sources = []
        self.attributes = {}
        self.participant_attributes = {}  # TODO: move to participants
        self.revoke_igs = []
        self.revoke_les = []
        self.unsubscribe_igs = []
        self.permissions = []
        self.permissions_roles = ['AllNovationsSubRole', 'AllocateSubRole', 'PrimeBrokerSubRole']
        self.revoke_permissions_roles = []
        self.description = None
        self.created = created

    def __str__(self):
        return '%s/%s' % (self.participant, self.name)


class ReportingLEsCreator(object):

    def __init__(self, community_config):
        self.community_config = community_config

    def prepare_BKs(self, le):
        config = self.community_config
        bank = le.replace('BKLE', 'bank')[:-1]
        le_prefix = le[:-1].replace('BKLE', 'BK')
        letter = le[-2]

        le_1 = config.add_custom_le(bank, le_prefix + '1')  # required for consistency with names below
        le_1.attributes['GTRExcluded'] = 'T'
        le_1.add_rep_classification('HKMA', 'Interest Rate Products', 'LB', '', '', '', '', '', '')
        #le_1.add_regime_config('HKMA', 'Individual')

        for suffix in ['_REP', '_UREP']:
            le_rep = config.add_custom_le(bank, le_prefix + suffix)
            le_rep.attributes['GTRExcluded'] = 'F'
            le_rep.attributes['GTRMasked'] = 'F'
            le_rep.add_rep_classification('HKMA', 'Interest Rate Products', 'LB', '', '', '', '', '', '')
            next_letter = chr(ord(letter)+1)
            namespace = '102' + next_letter * 7 if suffix == '_REP' else '102ZZZAAAA'
            le_rep.attributes['USINamespace'] = namespace
            if suffix == '_UREP':
                rtp = le_rep.add_rep_type_prefs('DF', 'Interest Rate Products', 'PET', 'DSD',
                                                'Full', 'Do Not Report')
                rtp.broker, rtp.cpty, rtp.unverified = 'F', 'F', 'T'

        le_zrep = config.add_custom_le(bank, le_prefix + 'Z_REP')
        le_zrep.attributes['GTRExcluded'] = 'F'
        le_zrep.attributes['GTRMasked'] = 'F'
        le_zrep.add_rep_classification('DF', 'Interest Rate Products', 'SD', '1')

        le_mask = config.add_custom_le(bank, le_prefix + '_MASK')
        le_mask.attributes['GTRExcluded'] = 'F'
        le_mask.attributes['GTRMasked'] = 'T'
        le_mask.add_rep_classification('HKMA', 'Interest Rate Products', 'LB', '', '', '', '', '', '')

        le_esrs = config.add_custom_le(bank, le_prefix + '_ESRS')
        cls_esrs = le_esrs.add_rep_classification('EMIR', 'Interest Rate Products', 'FIN', '')
        cls_esrs.clear_additional_flags()
        cls_esrs.clearing_exempt = 'F'
        le_esrs.add_rep_product_group_prefs('EMIR', 'EMIR', 'Interest Rate Products', 'T', 'F', 'ETR')
        le_esrs.add_rep_type_prefs('EMIR', 'Interest Rate Products', 'CONF', 'DSD', 'Full', 'Yes if ESMA')  # full template
        le_esrs.add_rep_type_prefs('EMIR', 'Interest Rate Products', 'PTC', 'DSD', 'Generic', 'Yes if ESMA')  # generic template

        le_esex = config.add_custom_le(bank, le_prefix + '_ESEX')
        le_esex.add_rep_product_group_prefs('EMIR', 'EMIR', 'Interest Rate Products', 'F', 'T', 'ETR')

        le_esuti = config.add_custom_le(bank, le_prefix + '_ESUTI')
        le_esuti.attributes['USINamespace'] = '101GDECARV'
        pgp_esuti_emir = le_esuti.add_rep_product_group_prefs('EMIR', 'EMIR', 'Interest Rate Products', 'T', 'F', 'ETR')
        pgp_esuti_emir.generate_usi = 'T'
        pgp_esuti_df = le_esuti.add_rep_product_group_prefs('DF', 'DoddFrank', 'Interest Rate Products', '', 'F', 'ETR')
        pgp_esuti_df.generate_usi, pgp_esuti_df.mandatory_clearing = 'T', ''

        le_jfrs = config.add_custom_le(bank, le_prefix + '_JFRS')
        cls_jfrs = le_jfrs.add_rep_classification('JFSA', 'Interest Rate Products', 'FIBO', '')
        cls_jfrs.clear_additional_flags()
        le_jfrs.add_rep_product_group_prefs('JFSA', 'JFSA', 'Interest Rate Products', 'T', 'F', 'JTR')
        le_jfrs.add_rep_type_prefs('JFSA', 'Interest Rate Products', 'CONF', 'DSD', 'Full',
                                   'Yes if JFSA')

        le_jfex = config.add_custom_le(bank, le_prefix + '_JFEX')
        le_jfex.add_rep_product_group_prefs('JFSA', 'JFSA', 'Interest Rate Products', 'F', 'T', 'JTR')

        le_jfuti = config.add_custom_le(bank, le_prefix + '_JFUTI')
        le_jfuti.attributes['USINamespace'] = '101GDECARV'
        pgp_jfuti_jf = le_jfuti.add_rep_product_group_prefs('JFSA', 'JFSA', 'Interest Rate Products', 'T', 'F', 'JTR')
        pgp_jfuti_jf.generate_usi = 'T'
        pgp_jfuti_df = le_jfuti.add_rep_product_group_prefs('DF', 'DoddFrank', 'Interest Rate Products', '', 'F','JTR')
        pgp_jfuti_df.generate_usi = 'T'
        pgp_jfuti_df.mandatory_clearing = ''

        le_hkrs = config.add_custom_le(bank, le_prefix + '_HKRS')
        cls_hkrs = le_hkrs.add_rep_classification('HKMA', 'Interest Rate Products', 'LB', '')
        cls_hkrs.clear_additional_flags()
        le_hkrs.add_rep_product_group_prefs('HKMA', 'HKMA', 'Interest Rate Products', 'T', 'F', 'HKTR','','')
        le_hkrs.add_rep_type_prefs('HKMA', 'Interest Rate Products', 'CONF', 'DSD', 'Full',
                                   'Yes if HKMA')
        le_hkex = config.add_custom_le(bank, le_prefix + '_HKEX')
        le_hkex.add_rep_product_group_prefs('HKMA', 'HKMA', 'Interest Rate Products', 'F', 'T', 'HKTR','','')
        cls_hkex = le_hkex.add_rep_classification('HKMA', 'Interest Rate Products', 'LB', '')
        cls_hkex.clear_additional_flags()

        le_hkdir = config.add_custom_le(bank, le_prefix + '_HKDIR')
        cls_hkdir = le_hkdir.add_rep_classification('HKMA', 'Interest Rate Products', 'LB', '')
        cls_hkdir.clear_additional_flags()
        le_hkdir.add_rep_product_group_prefs('HKMA', 'HKMA', 'Interest Rate Products', 'T', 'F', 'HKTR DIRECT','','')
        le_hkdir.add_rep_type_prefs('HKMA', 'Interest Rate Products', 'CONF', 'DSD', 'Full',
                                   'Yes if HKMA')

        le_hkuti = config.add_custom_le(bank, le_prefix + '_HKUTI')
        le_hkuti.attributes['USINamespace'] = '101GDECARV'
        cls_hkuti = le_hkuti.add_rep_classification('HKMA', 'Interest Rate Products', 'LB', '')
        cls_hkuti.clear_additional_flags()
        pgp_hkuti_hkma = le_hkuti.add_rep_product_group_prefs('HKMA', 'HKMA', 'Interest Rate Products', 'T', 'F', 'HKTR','','')
        pgp_hkuti_df = le_hkuti.add_rep_product_group_prefs('DF', 'DoddFrank', 'Interest Rate Products', '', 'F', 'HKTR')
        pgp_hkuti_df.generate_usi, pgp_hkuti_df.mandatory_clearing = 'T', ''

        if letter == 'A':
            le_rcp = config.add_custom_le(bank, le_prefix + '_RCP')
            le_rcp.attributes['USINamespace'] = '102ABCDEFG'
            le_rcp.add_rep_classification('DF', 'Interest Rate Products', 'SD', '1')
            pgp_rcp = le_rcp.add_rep_product_group_prefs('DF', 'DoddFrank', 'Interest Rate Products', '', 'F', 'DTCCSDR')
            pgp_rcp.generate_usi = 'T'
            pgp_rcp.mandatory_clearing = ''

            le_zrcp = config.add_custom_le(bank, le_prefix + 'Z_RCP')
            le_zrcp.add_rep_classification('DF', 'Interest Rate Products', 'SD', '1')

            le_block = config.add_custom_le(bank, le_prefix + 'BLOCK')
            le_block.attributes['Agent'] = 'T'

            le_lei = config.add_custom_le(bank, le_prefix + '_LEI')
            le_lei.add_identifier('Pre-LEI', '"Hello & Goodbye Pasta Face Mouth" Ltd, et al <@>', 'CICI')

        if letter == 'B':
            le_erly = config.add_custom_le(bank, le_prefix + '_ERLY')
            le_erly.attributes['USINamespace'] = '110ABCDEFG'
            le_erly.add_rep_classification('DF', 'Interest Rate Products', 'SD', '1')
            pgp_erly = le_erly.add_rep_product_group_prefs('DF', 'DoddFrank', 'Interest Rate Products', '', 'F', 'DTCCSDR')
            pgp_erly.generate_usi, pgp_erly.mandatory_clearing = 'T', ''
            le_erly.add_rep_et_prefs('Interest Rate Products', 'DF NON-US NON-SDMSP NONGUAR', 'T', 'T')
            rtp_erly_pet = le_erly.add_rep_type_prefs('DF', 'Interest Rate Products', 'PET', 'DSD',
                                                      'Full', 'Yes if RCP')
            rtp_erly_pet.broker, rtp_erly_pet.cpty, rtp_erly_pet.unverified = 'T', 'T', 'T'
            rtp_erly_rt = le_erly.add_rep_type_prefs('DF', 'Interest Rate Products', 'RT', 'DSD',
                                                     'Full', 'Yes if RCP')
            rtp_erly_rt.broker, rtp_erly_rt.cpty = 'T', 'T'

    def prepare_SSs(self, le):
        config = self.community_config
        ssp = le.replace('SSLE', 'singlesided')[:-1]
        le_prefix = le[:-1].replace('SSLE', 'SS')
        le_ssp_rep = config.add_custom_le(ssp, le_prefix + '_REP_SSP')
        le_ssp_rep6 = config.add_custom_le(ssp, le_prefix + '6_REP_SSP')
        le_ssp_rep6.attributes['USINamespace'] = '1010000236'
        le_ssp_rep6.add_rep_classification('HKMA', 'Interest Rate Products', 'LB', '', '', '', '', '', '')
        for product in ['Interest Rate Products', 'Equity Derivatives']:
            cls_ssp_rep6 = le_ssp_rep6.add_rep_classification('DF', product, 'FIN', 'No Category')
            cls_ssp_rep6.effective_date = datetime.datetime.now().strftime('%d/%m/%Y')
        for rt in ['RT', 'PET', 'CONF']:
            kwargs = {'broker': 'F', 'cpty': 'F'} if rt in ['RT', 'PET'] else {}
            if rt == 'PET': kwargs['unverified'] = 'F'
            rtp_ssp_rep6 = le_ssp_rep6.add_rep_type_prefs('DF', 'Interest Rate Products', rt,
                                                          '', '', 'Yes if RCP')
            for k, v in kwargs.iteritems():
                setattr(rtp_ssp_rep6, k, v)
        pgp_ssp_rep6 = le_ssp_rep6.add_rep_product_group_prefs('DF', 'DoddFrank','Interest Rate Products',
                                                               '', 'F', 'DTCCSDR')
        pgp_ssp_rep6.generate_usi, pgp_ssp_rep6.mandatory_clearing = 'T', ''
        le_ssp_rep6.country = 'USA'
        for le in self.community_config._LEs_except_CHs:
            le_ssp_rep6.add_lele_report_agree(le, 'DF', 'Interest Rate Products', 'T')

    def prepare_EUs(self, le):
        config = self.community_config
        eup = le.replace('EULE', 'enduser')[:-1]
        le_prefix = le[:-1].replace('EULE', 'EU')
        config.add_custom_le(eup, le_prefix + '1')
        config.add_custom_le(eup, le_prefix + '5')
        le_eu = config.add_custom_le(eup, le_prefix + '6_REP')
        le_eu.add_rep_classification('HKMA', 'Interest Rate Products', 'LB', '', '', '', '', '', '')

    def prepare_BRs(self, le):
        config = self.community_config
        if le.endswith('A1'):
            brp = le.replace('BRLE', 'broker')[:-1]
            le_prefix = le[:-1].replace('BRLE', 'BR')
            le_br = config.add_custom_le(brp, le_prefix + '_REP')
            le_br.add_rep_classification('HKMA', 'Interest Rate Products', 'LB', '', '', '', '', '', '')
            config.prepare_sef(brp, le_prefix + '_SEF')
        if le.endswith('B1'):
            brp = le.replace('BRLE', 'broker')[:-1]
            for user in config.created_users:
                if user.name == brp+'br1':
                    user.participant_attributes['AllowSettingofUSI'] = 'T'
                    break
            else:
                assert False, 'missing broker user'

    def prepare_CHs(self, le):
        config = self.community_config
        chp = le.replace('CHLE', 'clearinghouse')[:-1]
        le_prefix = le[:-1].replace('CHLE', 'CH')
        le_rep = config.add_custom_le(chp, le_prefix + '_REP', CH=True)
        le_rep.is_clearinghouse = True
        le_rep.attributes['GTRExcluded'] = 'F'
        le_rep.attributes['GTRMasked'] = 'F'
        le_rep.attributes['USINamespace'] ='109ABCDEFG'
        le_rep.add_rep_classification('DF', 'Interest Rate Products', 'DCO', 'No Category')
        pgp_rep = le_rep.add_rep_product_group_prefs('DF', 'DoddFrank', 'Interest Rate Products',
                                                     '', 'F', 'DTCCSDR')
        pgp_rep.mandatory_clearing = ''
        rtp_rep = le_rep.add_rep_type_prefs('DF', 'Interest Rate Products', 'CONF', 'DSD',
                                            'Full', 'Yes if DF')
        rtp_rep.broker, rtp_rep.cpty, rtp_rep.unverified = '', '', ''


class CommunityConfiguration(object):
    def handle_errors(function):
        @wraps(function)
        def wrapper(self, *args, **kwargs):
            try:
                function(self, *args, **kwargs)
                self.correct = True
            except Exception, e:
                log.exception('Preparing community %s failed', self.prefix)
                self.correct = False
        return wrapper

    @handle_errors
    def __init__(self, n, module_name, users_nums, users_config, users=None):
        self.n = n
        self.module_name = module_name
        self.users_nums = users_nums
        self.users_config = users_config
        self.users = users
        self.participant_types = {}
        self.participants = []
        self.LEs = []
        self.clearinghouses = []
        self.created_users = []
        self.grant_broker_codes = []
        self.ggsps = []
        self.add_user_permissions = users_config.get('permissions', [])
        self.user_permissions_roles = users_config.get('permissions_roles')

        self.prepare_banks()
        self.prepare_brokers()
        self.prepare_endusers()
        self.prepare_singlesideds()
        self.prepare_subscribers()
        self.prepare_clearinghouses()

        prepare_methods = {
            'reporting_les': self.prepare_reporting_les,
            'credit_reporting_les': self.prepare_credit_reporting_les,
            'equities_reporting_les': self.prepare_equities_reporting_les,
            'jfsa_reporting_les': self.prepare_jfsa_reporting_les,
            'mandatory_clearing_les': self.prepare_mandatory_clearing_les,
            'noch_les': self.prepare_noch_les,
            'anon_les': self.prepare_anon_les
        }
        for k in users_config:
            prepare_methods.get(k, lambda: None)()

        two_way_les = []
        for le in list(set(self.LEs) - set(self._get_LEs(['ANON']))):
            two_way_les.append(le.name)
        self.two_way_le_perms = [two_way_les]

        self.interop_perms = []
        for participant1, participant2 in self.users_config.get('interop_perms', []):
            for product in ['Single Currency Interest Rate Swap', 'Swaption']:
                self.interop_perms.append((self.prefix+participant1, self.prefix+participant2, product))

        self.mca_les = [le for le in self._LEs_except_CHs if not le.is_subscriber and not le.is_broker]
        self.mca_products = self.users_config.get('mcas', [])
        self.mca_skip_docs = users_config.get('skip_mca_docs', [])

        self.prepare_ch_product_support()
        self.prepare_participant_attributes()
        self.prepare_ig_changes()
        self.prepare_permissions_changes()

        for k, v in self.users_config.get('attributes', {}).iteritems():
            for user in self.created_users:
                user.attributes[k] = v

        for participant in self.participants:
            participant.add_trade_sources += users_config.get('additional_trade_sources', [])

        for user in self._users_except_CHs:
            user.add_trade_sources += self.users_config.get('additional_trade_sources', [])

    def __str__(self):
        parts = ['  users:\n%s' % '\n'.join('  - ' + u.__str__() for u in self.created_users),
                 '  LEs:\n%s' % '\n'.join('  - ' + le.__str__() for le in self.LEs)]
        return '\n'.join(parts)

    def _get_user(self, username):
        ret = None
        for user in self.created_users:
            if self.prefix + self.u(username) == user.name:
                assert not ret, username
                ret = user
        assert ret, username
        return ret

    def prepare_ig_changes(self):
        for username, groups in self.users_config.get('revoke_igs', {}).iteritems():
            self._get_user(username).revoke_igs = [self.prefix + g for g in groups]

        for username, groups in self.users_config.get('unsubscribe_igs', {}).iteritems():
            self._get_user(username).unsubscribe_igs = [self.prefix + g for g in groups]

    def prepare_permissions_changes(self):
        for username, permissions in self.users_config.get('users_permissions', {}).iteritems():
            self._get_user(username).permissions = permissions

        for username, roles in self.users_config.get('users_permissions_roles', {}).iteritems():
            self._get_user(username).permissions_roles = roles

        for username, roles in self.users_config.get('revoke_users_roles', {}).iteritems():
            self._get_user(username).revoke_permissions_roles = roles

        for username, lename in self.users_config.get('revoke_les', []):
            self._get_user(username).revoke_les.append(self.prefix + lename)

        for username in self.users_config.get('ai_users', []):
            user = self._get_user(username)
            user.is_ai = True
            user.permissions_roles.append('MatchingSubRole')

    def prepare_participant_attributes(self):
        for k, v in self.users_config.get('participant_attributes', {}).iteritems():
            for user in self.created_users:
                # FIXME: no need to set for all users
                user.participant_attributes[k] = v

        for username, attrs in self.users_config.get('participant_by_user_attributes', {}).iteritems():
            for k, v in attrs.iteritems():
                # FIXME: should be set by participant name, not user name
                self._get_user(username).participant_attributes[k] = v

        if not self.users_config.get('no_markitwire_platform', False):
            for user in self.created_users:
                # FIXME: no need to set for all users
                user.participant_attributes['PrimaryPlatform'] = 'MarkitWire'

        for username in self.users_config.get('interop_users', []):
            self._get_user(username).participant_attributes['PrimaryPlatform'] = 'Deriv/SERV'

        if not self.users_config.get('no_default_rero_source', False):
            for user in self.created_users:
                # FIXME: no need to set for all users
                user.participant_attributes["Source.RERO.Default"] = "RED"
                user.participant_attributes["Source.RERO.Preferred"] = "RED"

    def add_user(self, letter, gst, usertype, usernum):
        participant = '%04d%s%s' % (self.n, gst, letter)
        username = '%04d%s%s%s%d' % (self.n, gst, letter, usertype, usernum)
        user = UserConfiguration(participant, username)
        if self.user_permissions_roles is not None:
            user.permissions_roles = self.user_permissions_roles
        self.created_users.append(user)
        return user

    def add_le(self, letter, gst, gst_short, lenum):
        participant_name = '%04d%s%s' % (self.n, gst, letter)
        if gst_short == 'SC':
            le_name = '%04d%s%s%d' % (self.n, gst_short, letter, lenum)
        else:
            le_name = '%04d%sLE%s%d' % (self.n, gst_short, letter, lenum)
        le = LegalEntityConfiguration(participant_name, le_name)
        if gst_short == 'SC':
            le.is_subscriber = True
        if gst_short == 'BR':
            le.is_broker = True
        if gst_short == 'SS':
            le.is_singlesided = True
        self.LEs.append(le)
        return le

    def prepare_banks(self):
        if self.users_nums['banks']:
            self.participant_types['bank'] = {
                'usertypes': {'dealerapi': self.users_nums['dealerapis'],
                              'dealsink': self.users_nums['dealsinks'],
                              'tracker': self.users_nums['trackers']},
                'num_gsts': self.users_nums['banks'],
                'num_les': self.users_config.get('num_banks_le', 1),
                'num_books': self.users_config.get('num_books', 1),
                'num_igs': self.users_config.get('num_igs', 1)
            }
            for i in range(self.users_nums['banks']):
                letter = chr(ord('A')+i)
                self.participants.append(ParticipantConfiguration(self.prefix + 'bank%s' % letter))
                for i in xrange(self.users_config.get('num_banks_le', 1)):
                    self.add_le(letter, 'bank', 'BK', i+1)
                for i in xrange(self.users_nums['dealerapis']):
                    self.add_user(letter, 'bank', 'dapi', i+1)
                for i in xrange(self.users_nums['dealsinks']):
                    user = self.add_user(letter, 'bank', 'ds', i+1)
                    if self.user_permissions_roles is None:  # no roles override
                        user.permissions_roles.append('ROBOTDealerAPISysRole')
                for i in xrange(self.users_nums['trackers']):
                    self.add_user(letter, 'bank', 'tk', i+1)

    def prepare_brokers(self):
        if self.users_nums['brokers']:
            self.participant_types['broker'] = {
                'num_gsts': self.users_nums['brokers'],
                'usertypes': {'brokerapi': self.users_nums['brokerapis']},
                'num_les': 1, 'num_books': 1, 'num_igs': 1
            }
            for i in range(self.users_nums['brokers']):
                letter = chr(ord('A')+i)
                self.participants.append(ParticipantConfiguration(self.prefix + 'broker%s' % letter))
                self.add_le(letter, 'broker', 'BR', 1)
                for i in xrange(self.users_nums['brokerapis']):
                    user = self.add_user(letter, 'broker', 'br', i+1)
                    user.description = 'broker'

    def prepare_endusers(self):
        if self.users_nums['endusers']:
            self.participant_types['enduser'] = {
                'num_gsts': self.users_nums['endusers'],
                'usertypes': {'eu_trader': self.users_nums['eutraders']},
                'num_les': 1, 'num_books': 1, 'num_igs': 1
            }
            for i in range(self.users_nums['endusers']):
                letter = chr(ord('A')+i)
                self.participants.append(ParticipantConfiguration(self.prefix + 'enduser%s' % letter))
                self.add_le(letter, 'enduser', 'EU', 1)
                if self.users_config.get('eu_block'):
                    name = '%04dEU%sBLOCK' % (self.n, letter)
                    block = self.add_custom_le('%04denduser%s' % (self.n, letter), name, grant=False)
                    block.attributes['Agent'] = 'T'
                for i in xrange(self.users_nums['eutraders']):
                    user = self.add_user(letter, 'enduser', 'eut', i+1)
                    if self.users_config.get('eu_block'):
                        user.add_permitted_les.append(block.name)

    def prepare_singlesideds(self):
        if self.users_nums['singlesided']:
            self.participant_types['singlesided'] = {
                'num_gsts': self.users_nums['singlesided'],
                'usertypes': {'ss_user': 1},
                'num_les': 1, 'num_books': 1, 'num_igs': 1
            }
            for i in range(self.users_nums['singlesided']):
                letter = chr(ord('A')+i)
                self.participants.append(ParticipantConfiguration(self.prefix + 'singlesided%s' % letter))
                self.add_le(letter, 'singlesided', 'SS', 1)
                self.add_user(letter, 'singlesided', 'ssu', 1)

    def prepare_subscribers(self):
        LEs = [le.name for le in self.LEs]
        if self.users_nums['subscriber']:
            self.participant_types['subscriber'] = {
                'num_gsts': self.users_nums['subscriber'],
                'usertypes': {'sc_user': 1},
                'num_les': 1, 'num_books': 1, 'num_igs': 1
            }
            for i in xrange(self.users_nums['subscriber']):
                letter = chr(ord('A')+i)
                self.participants.append(ParticipantConfiguration(self.prefix + 'subscriber%s' % letter))
                self.add_le(letter, 'subscriber', 'SC', 1)
                self.add_user(letter, 'subscriber', 'sc', 1)
                for net_name in ['CDS Index', 'CDS Master', 'CDS Matrix']:
                    self.ggsps.append(('%04dSC%s1' % (self.n, letter), LEs, net_name))

    def setup_ch_products(self, ch):
        for p in ['OIS', 'FRA', 'Single Currency Interest Rate Swap', 'Single Currency Basis Swap',
                  'CDS Index', 'CDS Matrix', 'Equity Index Option']:
            if p in self.users_config.get('noclearing_products', []): continue
            ch.products.append(p)

    def prepare_clearinghouses(self):
        self.users_nums['clearinghouses'] += self.users_config.get('additional_chs', 0)
        if self.users_nums['clearinghouses']:
            for i in range(self.users_nums['clearinghouses']):
                letter = chr(ord('A')+i)
                self.participants.append(ParticipantConfiguration(self.prefix + 'clearinghouse%s' % letter))
                le = self.add_le(letter, 'clearinghouse', 'CH', 1)
                le.is_clearinghouse = True
                ch = ClearingHouseConfiguration(self.participants[-1].name, le.name)

                user = self.add_user(letter, 'clearinghouse', 'ch', 1)
                rules = self.users_config.get('ch_rules', {}).get(letter, 'NONE')
                user.participant_attributes['Clearing Rules'] = rules
                self.setup_ch_products(ch)
                for le in self._LEs_except_CHs:
                    if any(le.name.endswith(r) for r in self.users_config.get('remove_ch_membership', {}).get(ch.bic[-2:], [])):
                        continue
                    ch.members.append(le)
                self.clearinghouses.append(ch)

    def add_custom_le(self, participant, name, grant=True, CH=False):
        le = LegalEntityConfiguration(participant, name, created=False)
        le_long = le.name.replace('BKLE', 'bklegalentity')
        le.attributes['DSMatchID'] = le.name + '_DSID'
        le.is_singlesided = 'singlesided' in participant
        if grant:
            for user in self.created_users:
                if user.name.startswith(participant):
                    user.add_permitted_les.append(le_long)
        self.LEs.append(le)
        if not CH:
            if not le.name.endswith('NOCH'):
                for ch in self.clearinghouses:
                    ch.members.append(le)
        else:
            ch = ClearingHouseConfiguration(participant, le.name)
            self.setup_ch_products(ch)
            self.clearinghouses.append(ch)

        return le

    def prepare_sef(self, brp, lename):
        le = self.add_custom_le(brp, lename, grant=False)
        for pcp in self.participants:
            pcp.broker_codes.append(('BrokerCodeSEF', lename))
        for user in self.created_users:
            noch_users = [u.name for u in self.created_users if not 'clearinghouse' in u.name]
            self.grant_broker_codes.append((['BrokerCodeSEF'], noch_users))
        cls = le.add_rep_classification('DF', 'Interest Rate Products', 'SEF', 'No Category')
        cls.foreign_branch = 'T'

    def prepare_reporting_les(self):
        creator = ReportingLEsCreator(self)
        # CHLEs must be added first, so that CH membership is added for them
        # SSLE must be last to get all LE-LE reporting agreements
        LEs = [le.name for le in self.LEs]
        for le in sorted(LEs, key=lambda le: 0 if 'CHLE' in le else (2 if 'SSLE' in le else 1)):
            if not le.endswith('1'): continue
            type_ = le[len(self.prefix):].split('LE')[0]
            getattr(creator, 'prepare_%ss' % type_)(le)

    def prepare_credit_reporting_les(self):
        for le in self.LEs:
            le = le.name
            if 'BKLE' in le:
                bank = le.replace('BKLE', 'bank')[:-1]
                le_prefix = le[:-1].replace('BKLE', 'BK')
                letter = le[-2]
                number = le[-1]
                self.add_custom_le(bank, le_prefix + number)  # required for consistency with names below

                self.add_custom_le(bank, le_prefix + '_REP')
                self.add_custom_le(bank, le_prefix + '_CREP')
                self.add_custom_le(bank, le_prefix + 'CMASK')

                le_urcp = self.add_custom_le(bank, le_prefix + '_URCP')
                le_urcp.attributes['USINamespace'] = '101CREDUNV'
                rtp_urcp = le_urcp.add_rep_type_prefs('DF', 'Credit Derivatives', 'PET', 'DSD',
                                                      'Full', 'Yes if RCP')
                rtp_urcp.broker, rtp_urcp.cpty, rtp_urcp.unverified = 'F', 'F', 'T'

                le_drep = self.add_custom_le(bank, le_prefix + '_DREP')
                pgp_drep = le_drep.add_rep_product_group_prefs('DF', 'DoddFrank', 'Credit Derivatives',
                                                               '', 'F', 'DTCCSDR')
                pgp_drep.generate_usi, pgp_drep.mandatory_clearing, pgp_drep.determine_jurisdiction = 'T', '', 'F'

                le_cres = self.add_custom_le(bank, le_prefix + '_CRES')
                le_cres.add_rep_classification('EMIR', 'Credit Derivatives', 'FIN', '', '', '', 'F', '', '')
                pgp_cres = le_cres.add_rep_product_group_prefs('EMIR', 'EMIR', 'Credit Derivatives', 'T', 'F', 'DTCCETR')
                pgp_cres.generate_usi, pgp_cres.mandatory_clearing, pgp_cres.determine_jurisdiction = 'T', 'F', 'F'
                le_cres.add_rep_type_prefs('EMIR', 'Credit Derivatives', 'PTC', 'DSD', 'Full', 'Yes if ESMA')


    def prepare_equities_reporting_les(self):
        for le in self.LEs:
            le = le.name
            if 'BKLE' in le:
                bank = le.replace('BKLE', 'bank')[:-1]
                le_prefix = le[:-1].replace('BKLE', 'BK')
                letter = le[-2]
                number = le[-1]
                self.add_custom_le(bank, le_prefix + number)  # required for consistency with names below

                le_eqrp = self.add_custom_le(bank, le_prefix + '_EQRP')
                le_eqrp.attributes['ODRFEquitiesReportable'] = 'T'
                le_eqrp.attributes['ODRFEquitiesAcctID'] = le_prefix+'_DTCC'
                pgp_eqrp = le_eqrp.add_rep_product_group_prefs('DF', 'DoddFrank', 'Equity Derivatives',
                                                               '', 'F', 'DTCCSDR')
                pgp_eqrp.mandatory_clearing = ''
                le_eqrp.add_rep_classification('DF', 'Equity Derivatives', 'SD', '1')
                le_eqrp.country = 'USA'

                le_eqes = self.add_custom_le(bank, le_prefix + '_EQES')
                le_eqes.add_rep_classification('EMIR', 'Equity Derivatives', 'FIN', '', '', '', 'F', '', '')
                le_eqes.add_rep_product_group_prefs('EMIR', 'EMIR', 'Equity Derivatives', 'T', 'F', 'ETR')
                le_eqes.add_rep_type_prefs('EMIR', 'Equity Derivatives', 'CONF', 'DSD', 'Full',
                                           'Yes if ESMA')
            elif 'SSLE' in le and le.endswith('1'):
                ssp = le.replace('SSLE', 'singlesided')[:-1]
                le_prefix = le[:-1].replace('SSLE', 'SS')
                self.add_custom_le(ssp, le_prefix + '_EQRP_SSP')

    def prepare_jfsa_reporting_les(self):
        for le in self.LEs:
            le = le.name
            if 'BKLE' in le:
                bank = le.replace('BKLE', 'bank')[:-1]
                le_prefix = le[:-1].replace('BKLE', 'BK')
                letter = le[-2]
                number = le[-1]
                self.add_custom_le(bank, le_prefix + number)  # required for consistency with names below

                if number != '1': continue
                le_jrep = self.add_custom_le(bank, le_prefix + '_JREP')
                pgp_jrep = le_jrep.add_rep_product_group_prefs( 'JFSA', 'JFSA', 'Credit Derivatives', 'T', 'F', 'JTR')
                pgp_jrep.generate_usi = 'T'
                pgp_jrep.determine_jurisdiction = 'T'

    def prepare_mandatory_clearing_les(self):
        for le in self.LEs:
            le = le.name
            if 'BKLE' in le or 'EULE' in le:
                participant = le.replace('BKLE', 'bank').replace('EULE', 'enduser')[:-1]
                le_prefix = le[:-1].replace('BKLE', 'BK').replace('EULE', 'EU')
                letter = le[-2]

                mc_les = ['_MC']
                if letter == 'B':
                    # 4way novation
                    mc_les.append('_MC2')

                for suffix in mc_les:
                    le = self.add_custom_le(participant, le_prefix + suffix)
                    products = ['Credit Derivatives', 'Equity Derivatives', 'Interest Rate Products']
                    foreign_branch = 'T' if letter == 'B' else 'F'
                    for product in products:
                        cls = le.add_rep_classification('DF', product, 'SD', '1')
                        cls.foreign_branch = foreign_branch
                    le.country = 'USA'

                le_nmc = self.add_custom_le(participant, le_prefix + '_NMC')
                le_nmc.country = 'GBR'

    def prepare_noch_les(self):
        for le in self.LEs:
            le = le.name
            if 'BKLE' in le:
                bank = le.replace('BKLE', 'bank')[:-1]
                le_prefix = le[:-1]
                number = le[-1]

                if number != '1': continue
                self.add_custom_le(bank, le_prefix + 'NOCH')

    def prepare_anon_les(self):
        for le in self.LEs:
            le = le.name
            if 'BKLE' in le:
                bank = le.replace('BKLE', 'bank')[:-1]
                le_prefix = le[:-1]
                number = le[-1]

                if number != '1': continue
                sdu = le_prefix.replace('LE', '')+'_SYSTEM_DEFAULT_USER'
                user = UserConfiguration(bank, sdu, created=False)
                self.created_users.append(user)
                user.add_books.append('Book1')
                user.permissions_roles.append('DealerAPISysRole')
                self.add_custom_le(bank, le_prefix + 'ANON')
                user.add_permitted_les.append(le.replace('BKLE', 'bklegalentity'))
                user.add_permitted_les.append(le_prefix.replace('BKLE', 'bklegalentity') + 'ANON')

            if 'BRLE' in le:
                brp = le.replace('BRLE', 'broker')[:-1]
                le_prefix = le[:-1]
                prepare_sef(brp, le_prefix + '_SEF')

    def _get_LEs(self, suffixes, LEs=None):
        if LEs is None: LEs = self.LEs
        return [le for le in LEs if any(le.name.endswith(s) for s in suffixes)]

    @property
    def _LEs_except_CHs(self):
        return [le for le in self.LEs if not le.is_clearinghouse]

    @property
    def _users_except_CHs(self):
        return [user for user in self.created_users if not 'CH' in user.participant]

    def prepare_ch_product_support(self):
        disabled = set(le for le in self._get_LEs(['NOCH'], self._LEs_except_CHs))
        notdisabled = list(set(self._LEs_except_CHs) - disabled)
        for i, ch in enumerate(self.clearinghouses):
            for p in ['OIS', 'FRA', 'Single Currency Interest Rate Swap', 'Single Currency Basis Swap',
                      'CDS Index', 'CDS Matrix', 'Equity Index Option']:
                if p in self.users_config.get('noclearing_products', []): continue

                remove = self.users_config.get('remove_ch', {}).get(ch.bic[-2:], [])
                LEs_remove = self._get_LEs(remove, notdisabled)
                LEs_all = list(set(notdisabled) - set(LEs_remove))

                all_custom_default = sum(self.users_config.get('default_ch', {}).values(), [])
                LEs_custom_default = self._get_LEs(all_custom_default, LEs_all)

                # add the CH for LEs without custom default CH
                LEs = list(set(LEs_all) - set(LEs_custom_default))
                ch.product_les.append((LEs, LEs, p, i == 0))

                # add the CH for LEs with specified custom default CH
                cur = self.users_config.get('default_ch', {}).get(ch.bic[-2:], [])
                LEs_cur = self._get_LEs(cur, LEs_custom_default)
                LEs_other = list(set(LEs_custom_default) - set(LEs_cur))
                if LEs_cur:
                    ch.product_les.append((LEs_all, LEs_cur, p, True))
                if LEs_other:
                    ch.product_les.append((LEs_all, LEs_other, p, False))

    @property
    def prefix(self):
        return "%04d" % self.n

    def u(self, user_alias):
        if self.users:
            return self.users[user_alias]
        else:
            return user_alias

class Community(object):
    def __init__(self, n, module_name, users_nums, users_config, users=None):
        self.config = CommunityConfiguration(n, module_name, users_nums, users_config, users)
        self.n = n
        self.module_name = module_name

    def __repr__(self):
        return "<Community: n=%s, module=%s, config:\n%s>" % (self.config.prefix, self.module_name, self.config)

    def _CreateParticipants(self, gst, usertypes, num_gst=1, num_le=1, num_books=1, num_igs=1):
        if not num_gst: return
        log.debug('%s %s created (n=%s)', self.config.prefix, gst, num_gst)
        if gst == 'subscriber':
            for i in xrange(num_gst):
                letter = chr(ord('A')+i)
                CreateSubscriber(self.config.prefix, letter)
        else:
            CreateSimpleCommunity(self.config.prefix, gst, usertypes, num_gst=num_gst, num_le=num_le,
                                  num_books=num_books, num_igs=num_igs)
        return self.config.prefix

    def handle_create_errors(function):
        @wraps(function)
        def wrapper(self, *args, **kwargs):
            try:
                db_ops.database.cursor().callproc('PLVcmt.turn_off')
                function(self, *args, **kwargs)
                db_ops.database.cursor().execute('commit')
                return True
            except Exception, e:
                log.exception('Creating community %s failed', self.config.prefix)
                db_ops.database.cursor().execute('rollback')
                return False
        return wrapper

    def setup_user(self, user):
        if not user.created:
            CreateUser(user.participant, user.name)

        GrantBooks([user.name], user.add_books)

        for k, v in user.attributes.iteritems():
            SetUserAttribute(user.name, k, v)

        for k, v in user.participant_attributes.iteritems():
            SetParticipantAttribute(user.name, k, v)

        for le in user.add_permitted_les:
            GrantPLEToUser(user.name, le)

        for group in user.revoke_igs:
            RevokeIGFromUser(user.name, group)

        for le in user.revoke_les:
            RevokeLEFromUser(user.name, le)

        for group in user.unsubscribe_igs:
            UnsubscribeIGFromUser(user.name, group)

        GrantPermissions([user.name], user.permissions)
        GrantPermissionsLists([user.name], user.permissions_roles)
        RevokePermissionsLists([user.name], user.revoke_permissions_roles)

        if user.is_ai:
            MakeUserAI(user.name)

        for ts in user.add_trade_sources:
            GrantTSToUser([user.name], user.add_trade_sources)

        if user.description:
            SetUserDescription(user.name, user.description)

    def setup_le_reporting(self, le):
        for cls in le.reporting_classifications:
            SetLEReportingClassification(le.name, cls.regime, cls.product_group, cls.code,
                cls.clearing_category, [cls.effective_date, cls.clearing_exempt, cls.affiliate,
                                        cls.foreign_branch, cls.guaranteed, cls.subst_compliance])
        for cls in le.regime_config:
                SetLERepRegimePrefs(le.name, cls.regime, cls.corp_sector,
                                    cls.eea_member, cls.address)

        for pgp in le.rep_product_group_prefs:
            SetLERepProductGroupPrefs(le.name, pgp.regime, pgp.description, pgp.product_group,
                                      pgp.required_to_report, pgp.exclude_from_reporting,
                                      pgp.destination, generateUSI=pgp.generate_usi,
                                      mandatoryClearing=pgp.mandatory_clearing,
                                      determineJurisdiction=pgp.determine_jurisdiction,
                                      omitCptyUsfinInd=pgp.omit_cpty_usfin_ind)
        for rtp in le.rep_type_prefs:
            SetLERepTypePrefs(le.name, rtp.regime, rtp.product_group, rtp.report_type, rtp.trade_type,
                rtp.template_type, rtp.agreement_type, broker=rtp.broker, cpty=rtp.cpty,
                unverified=rtp.unverified)
        for rep in le.rep_et_prefs:
            SetLERepETPrefs(le.name, rep['product_group'], rep['entity_type'], rep['p43'], rep['p45'])
        for lele in le.lele_report_agreements:
            SetLELEReportAgree(le.name, lele[0].name, *lele[1:])
        for lei in le.identifiers:
            SetLEIdentifier(le.name, *lei)
        if le.country:
            SetLECountry(le.name, le.country)

    @handle_create_errors
    def create(self):
        for gst, config in self.config.participant_types.iteritems():
            self._CreateParticipants(gst, config['usertypes'],
                                     num_gst=config['num_gsts'],
                                     num_le=config['num_les'],
                                     num_books=config['num_books'],
                                     num_igs=config['num_igs'])

        self._CreateParticipants('clearinghouse', {'clearinghouse_users': 1},
                                 len(set(ch.participant_name for ch in self.config.clearinghouses)))

        for le in self.config.LEs:
            if not le.created:
                CreateLE(le.participant, le.name, le.is_singlesided)
            for k, v in le.attributes.iteritems():
                SetLEAttribute(le.name, k, v)
            self.setup_le_reporting(le)

        for ch in self.config.clearinghouses:
            ActivateParticipant(ch.participant_name)  # for some reason CHs require manual activation
            for product in ch.products:
                AddCHProductSupport(ch.bic, product)
            for le in ch.members:
                AddCHMembership(le.name, ch.bic)

        for pcp in self.config.participants:
            for broker_code, le in pcp.broker_codes:
                GrantBrokerCode(pcp.name.replace('broker', 'BR').replace('bank', 'BK'), broker_code, le)

            GrantTSToPart([pcp.name], pcp.add_trade_sources)
            GrantResToPart([pcp.name], pcp.data_sources)

        for user in self.config.created_users:
            self.setup_user(user)

        for codes, users in self.config.grant_broker_codes:
            GrantBrokerToUser(codes, users)

        for les in self.config.two_way_le_perms:
            Grant2WayLEPermissions(les, les)

        for ch in self.config.clearinghouses:
            for from_les, to_les, product, default in ch.product_les:
                from_bics, to_bics = [le.name for le in from_les], [le.name for le in to_les]
                AddProductClearingHouse(from_bics, to_bics, product, ch.bic, default)

        for subscriber, les, net in self.config.ggsps:
            AddGroupGroupSubscriberProduct(subscriber, les, net)

        for participant1, participant2, product in self.config.interop_perms:
            Grant2WayInteropPerm(participant1, participant2, product)

        CreateAllMCAs([le.name for le in self.config.mca_les], products_filter=self.config.mca_products,
                      skip_mca_docs=self.config.mca_skip_docs)

        all_usernames = [u.name for u in self.config.created_users]
        GrantPermissions(all_usernames, self.config.add_user_permissions)

    def remove(self, commit=True):
        if not commit:
            db_ops.database.cursor().callproc('PLVcmt.turn_off')
        for participant in self.config.participants:
            log.info('Removing %s' % participant.name)
            DeleteCommunity(participant.name)


def process_class(module_name, cls):
    """Missing features:
        1[DONE/DB]. MCAs (bug25925, bug30185, bug30276, bug30713, bug33778, bug35229, bug40516, bug40524, bug40942, bug44571, mwdev26221, mwdev31589, sampler)
        2[DONE/DB]. Interop EUs (bug27668, bug30644, bug30701, bug33857, bug35848, bug36967, bug37727, bug41580, bug43605)
        2.1[??]. GSAM EU (bug43605)
        3[DONE/Py]. Don't login automatically (bug27721, bug29322, bug34292)
        4[DONE/Py]. Clearing Houses (bug28665, bug31760, bug36969, bug42410, mwdev27777, clearing)
        5[Py/DB?]. Per-user LEs (default LEs), block LEs(?) (bug28671)
        6[DONE/Py]. Per-user permissions (bug29732, bug30255, bug30457, bug33256, bug33318, bug37913, bug38552, mwdev23116)
        7[DONE/Py]. PI/AI user types (bug33318, bug35848, bug35973, mwdev28565, mwdev28596, matching)
        8[DB]. SS LEs/users for non-SS participants (bug35942)
        9[DONE/Py]. Interest groups (bug37919, bug30255)
        10[DONE/Py]. Multiple books (bug30255, bug37940)
        11[Py??]. Deals for bug39760?
        12[Py]. Missing 2wayle permissions (bug40158)
        13[Py]. Custom attributes (bug41081 - MinTimeBetweenAuthDataChange)
        14[DONE/Py]. Multiple LEs (bug42261, mwdev26352, mwdev32854, mwdev33614)
        14.1[DONE/PY]. Revoke LE from user (mwdev33614)
        15[DB?]. Remove default book (mwdev19107)
        16[DB]. Account mappings for GetStaticData testing, VCONUser? (bug44488)
        17[DB?]. Lock user (bug29322_locked, bug34292)
        18[DB?]. User short name = long name (bug34292)
        19[DONE/Py]. IG subscription (bug37919)
    """

    n = cls.community_id
    users_config = getattr(cls, 'users_config', {})

    users_nums = defaultdict(lambda: 0)
    users = cls.users if hasattr(cls, 'users') and isinstance(cls.users, dict) else {}
    for user in users.values() + users_config.get('additional_users', []):
        if user.startswith('bank'):
            users_nums['banks'] = max(users_nums['banks'], ord(user[4]) - ord('A') + 1)
            if 'dapi' in user:
                users_nums['dealerapis'] = max(users_nums['dealerapis'], int(user[-1]))
            elif 'ds' in user:
                users_nums['dealsinks'] = max(users_nums['dealsinks'], int(user[-1]))
            elif 'tk' in user:
                users_nums['trackers'] = max(users_nums['trackers'], int(user[-1]))
        if user.startswith('broker'):
            users_nums['brokers'] = max(users_nums['brokers'], ord(user[6]) - ord('A') + 1)
            users_nums['brokerapis'] = max(users_nums['brokerapis'], int(user[-1]))
        if user.startswith('clearinghouse'):
            users_nums['clearinghouses'] = max(users_nums['clearinghouses'], ord(user[13]) - ord('A') + 1)
        if user.startswith('enduser'):
            users_nums['endusers'] = max(users_nums['endusers'], ord(user[7]) - ord('A') + 1)
            users_nums['eutraders'] = max(users_nums['eutraders'], int(user[-1]))
        if user.startswith('singlesided'):
            users_nums['singlesided'] = max(users_nums['singlesided'], ord(user[11]) - ord('A') + 1)
        if user.startswith('subscriber'):
            users_nums['subscriber'] = max(users_nums['subscriber'], ord(user[10]) - ord('A') + 1)

    return Community(n, module_name, users_nums, users_config, users)


def get_module_configs(module):
    # some classes inherit from others from the same module, and we don't want to duplicate
    # communities in this case (for example, pyapi/test/api/addressing/super_transfer_user.py)
    created = set()

    for name, test_class in inspect.getmembers(module,
            lambda item: inspect.isclass(item) and issubclass(item, PyAPITestCase) and not item is PyAPITestCase):
        if test_class.community_id:
            if test_class.community_id in created: continue
            created.add(test_class.community_id)
            yield process_class(module.__name__, test_class)

    if hasattr(module, 'communities_config'):
        for community in module.communities_config:
            users_config = community.get('users_config', {})
            users_nums_input = community['users_nums']
            users_nums = defaultdict(lambda: 0)
            users_nums.update(users_nums_input)
            yield Community(community['community_id'], module.__name__, users_nums, users_config)


def get_all_modules_communities(n):
    missing = {}
    existing = {}
    any_conflicts = False
    any_incorrect = False

    for module in get_all_modules():
        for config in get_module_configs(module):
            any_incorrect = any_incorrect or not config.config.correct
            if config.n in missing or config.n in existing:
                log.error('ERROR - %s: Community id %d already used by %s',
                          module.__name__, config.n, all_modules[config.n].module_name)
                any_conflicts = True
            if n and config.n != n: continue
            elif UserExists('%04dbankAdapi1' % config.n) or UserExists('%04dbrokerAbr1' % config.n):
                # need to check broker for bug27721.py
                existing[config.n] = config
            else:
                missing[config.n] = config

    if not any_conflicts:
        log.info('Found %d test modules', len(missing) + len(existing))
        log.info('Found %d existing communities', len(existing))

    return missing, existing, any_conflicts, any_incorrect


def get_all_modules():
    pyapi_dir = os.path.dirname(pyapi.__file__)
    for dirpath, dirnames, filenames in os.walk(pyapi_dir):
        for filename in sorted(filenames):
            if filename in ['http_session.py', 'java_session.py', 'explorer_dot.py'] \
                    or '/ex1' in dirpath or '/examples' in dirpath or '/tools' in dirpath:
                continue
            if any(l.startswith('sys.exit') for l in open(os.path.join(dirpath, filename), 'r').readlines()):
                # don't execute sampler scripts
                continue
            if filename.endswith('.py'):
                prefix = filter(None, dirpath.replace(pyapi_dir, 'pyapi').split(os.path.sep))
                if os.path.isfile(os.path.join(dirpath, '__init__.py')):
                    name = '.'.join(prefix+[filename[:-3]])
                    module = importlib.import_module(name)
                else:
                    # some modules can be imported without __init__.py, as long as they don't use
                    # relative imports
                    name = filename[:-3]
                    module = imp.load_source(name, os.path.join(dirpath, filename))
                yield module


def main():
    parser = argparse.ArgumentParser(description='Create communities for PyAPI tests.')
    parser.add_argument('database', help='Database name')
    parser.add_argument('-u', '--user', default='swref_owner', help='Database user')
    parser.add_argument('-p', '--password', default='swref_owner', help='Database password')
    parser.add_argument('-d', '--dry-run', action='store_true', help='Dry run (print config only)')
    parser.add_argument('-r', '--remove', action='store_true', help='Remove communities (needs a truncated db)')
    parser.add_argument('-c', '--replace', action='store_true', help='Replace communities (needs a truncated db)')
    parser.add_argument('-n', '--number', type=int, help='Limit actions to the given community number')
    args = parser.parse_args()

    logfilename = 'create_communities.%s.log' % datetime.datetime.now().strftime('%Y%m%d%H%M%S')
    log.addHandler(logging.FileHandler(logfilename))

    log.info('Connecting to db %s...', args.database)
    if not args.database.lower().startswith('snd'):
        if raw_input('Warning: %s is not a sandpit database. Do you want to continue? '
                     'Type "yes" (no quotes) if you do: ' % args.database).lower() != 'yes':
            return logfilename
    change_db(args.database, username=args.user, password=args.password)

    print '\n\n'  # separate import warnings from logging
    missing, existing, any_conflicts, any_incorrect = get_all_modules_communities(args.number)
    if any_conflicts:
        log.error('ERROR - Conflicts found. Terminating.')
        return logfilename

    if any_incorrect:
        log.error('ERROR - Incorrect config. See "Preparing" errors above. Terminating.')
        return logfilename

    if args.dry_run:
        pprint.pprint(missing)
        log.info('Dry run - not creating anything.')
        return logfilename

    if args.remove or args.replace:
        if args.replace:
            log.info('Replacing %d communities, creating %d new communities...', len(existing), len(missing))
            progress = {'all': len(missing) + len(existing), 'completed': [], 'failed': []}

        for community in existing.values() + missing.values():
            if args.number and community.config.n != args.number: continue
            if args.replace:
                log.info('Replacing/creating community %04d for module %s (%d/%d)', community.n, community.module_name,
                     len(progress['completed'])+1, progress['all'])
            # try removing missing as well because some communities might be only partially removed
            try:
                community.remove(commit=not args.replace)
                if args.replace:
                    if community.create():
                        progress['completed'].append(community)
                    else:
                        progress['failed'].append(community)
            except:
                from traceback import print_exc
                print_exc()
                if args.replace:
                    progress['failed'].append(community)

        if args.replace:
            log.info('Successfully replaced/created %d new communities', len(progress['completed']))
            if progress['failed']:
                log.error('Failed to replace/create communities for these modules:\n%s', '\n'.join(
                    '  %s - %s' % (failure.config.prefix, failure.module_name) for failure in progress['failed']))

        return logfilename

    log.info('Creating %d new communities...', len(missing))

    progress = {'all': len(missing), 'completed': [], 'failed': []}
    for community in missing.values():
        if args.number and community.config.n != args.number: continue
        log.info('Creating community %04d for module %s (%d/%d)', community.n, community.module_name,
                 len(progress['completed'])+1, progress['all'])
        if community.create():
            progress['completed'].append(community)
        else:
            progress['failed'].append(community)

    log.info('Successfully created %d new communities', len(progress['completed']))
    if progress['failed']:
        log.error('Failed to create communities for these modules:\n%s', '\n'.join(
            '  %s - %s' % (failure.config.prefix, failure.module_name) for failure in progress['failed']))

    return logfilename

if __name__ == '__main__':
    log.info('See %s for details.' % main())
