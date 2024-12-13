import time
from core.logs import logged
from core.oracle import OracleConnection
from core import utils
import csv


class MWDatabaseConnection(OracleConnection):
    @logged()
    def __init__(self, database, parameters, username='mwtest_ro', password='mwtest_ro'):
        super(MWDatabaseConnection, self).__init__(database, username, password)
        self.parameters = parameters
        filename = utils.path_join(self.parameters.get_parameter('BasePath'),
                                   'SupportFiles',
                                   'HandleMSOMessages',
                                   'MSO_WarningCodes.csv')
        with open(filename) as f:
            self.expected_mso_warnings = [x for x in csv.DictReader(f, delimiter=',')]

    @logged()
    def get_remove_le_country(self, lebics):
        """ Remove permissions using RemoveLECountry. """

        sql = """select 'RemoveLECountry,' || g.bic || ',' ||c.code as permission
                 from swref_owner.group_countries gc,
                      swref_owner.countries c,
                      swref_owner.groups g
                 where gc.cou_id =c.id
                 and gc.gro_id=g.id
                 and g.bic in ({lebics})
                 order by 1""".format(lebics=self._quote_comma_list(lebics))

        self.log.info(sql)

        result = self.execute_query(sql)

        return [x['PERMISSION'] for x in result]

    @logged()
    def get_remove_report_et_preference(self, lebics):
        """ Remove permissions using RemoveReportETPreference. """

        sql = """select 'RemoveReportETPreference,' || gro.bic || ',' || pg.name || ',' || ret.name as permission
                 from gro_rgr_entity_type_prefs gretp,
                      groups gro,
                      product_groups pg,
                      rgr_entity_types ret
                 where gro.id=gretp.gro_id
                 and pg.id=gretp.pg_id
                 and ret.id=gretp.ree_id
                 and gro.bic  in ({lebics})
                 order by 1""".format(lebics=self._quote_comma_list(lebics))

        self.log.info(sql)

        result = self.execute_query(sql)

        return [x['PERMISSION'] for x in result]

    @logged()
    def get_remove_report_type_preference(self, lebics):
        """ Remove permissions using RemoveReportTypePreference. """

        sql = """select 'RemoveReportTypePreference,'  || gro.bic ||',' || reg.name || ',' ||
                         pg.name || ',' || ret.name ||',' || a.template_type || ',' || a.trade_type as permission
                from gro_reporting_agreements a,
                     groups gro,
                     product_groups pg,
                     report_types ret,
                     regulatory_regimes reg,
                report_agreement_types rt
                where a.gro_id=gro.id
                and pg.id=a.pg_id
                and a.rpt_id=ret.id
                and a.rgr_id=reg.id
                and rt.id=a.rtt_id and
                gro.bic in ({lebics})
                order by 1""".format(lebics=self._quote_comma_list(lebics))

        self.log.info(sql)

        result = self.execute_query(sql)

        return [x['PERMISSION'] for x in result]

    @logged()
    def get_remove_le_le_report_agree(self, lebics):
        """ Remove permissions using RemoveLELEReportAgree. """

        sql = """select 'RemoveLELEReportAgree,' || le_a.bic || ',' || le_b.bic || ',' || rr.name || ',' ||
                         pg.name as permission
                 from swref_owner.gro_gro_report_agreements ggra,
                      swref_owner.groups le_a,
                      swref_owner.groups le_b,
                      swref_owner.product_groups pg,
                      swref_owner.regulatory_regimes rr
                 where ggra.gro_a_id = le_a.id
                 and ggra.gro_b_id = le_b.id
                 and ggra.pg_id = pg.id
                 and rr.id=ggra.rgr_id
                 and le_a.bic in ({lebics})
                 order by 1""".format(lebics=self._quote_comma_list(lebics))

        self.log.info(sql)

        result = self.execute_query(sql)

        return [x['PERMISSION'] for x in result]

    @logged()
    def get_remove_le_le_report_master_agree(self, lebics):
        """ Remove permissions using RemoveLELECollateral. """

        sql = """select 'RemoveLELECollateral,' || le_a.bic || ',' || le_b.bic || ',' || pg.name || ',' as permission
                 from swref_owner.gro_gro_pg_preferences ggra,
                      swref_owner.groups le_a,
                      swref_owner.groups le_b,
                      swref_owner.product_groups pg,
                      master_agreement_types mast
                 where ggra.mgt_type_id = mast.id
                 and mast.name in ('ISDA')
                 and ggra.gro_a_id = le_a.id
                 and ggra.gro_b_id = le_b.id
                 and ggra.pg_id = pg.id
                 and le_a.bic in ({lebics})
                 order by 1""".format(lebics=self._quote_comma_list(lebics))

        self.log.info(sql)

        result = self.execute_query(sql)

        return [x['PERMISSION'] for x in result]

    @logged()
    def get_remove_le_le_collateral(self, lebics):
        """ Remove permissions using RemoveLELECollateral. """

        sql = """select 'RemoveLELECollateral,' || le_a.bic || ',' || le_b.bic || ',' ||
                         pg.name || ',' || ct.description as permission
                 from swref_owner.gro_gro_pg_preferences ggra,
                      swref_owner.groups le_a,
                      swref_owner.groups le_b,
                      swref_owner.product_groups pg,
                      swref_owner.regulatory_regimes rr,
                      swref_owner.collateralisation_types ct
                 where ggra.gro_a_id = le_a.id
                 and ggra.gro_b_id = le_b.id
                 and ggra.pg_id = pg.id
                 and ggra.cty_id = ct.id
                 and le_a.bic in ({lebics})
                 order by 1""".format(lebics=self._quote_comma_list(lebics))

        self.log.info(sql)

        result = self.execute_query(sql)

        return [x['PERMISSION'] for x in result]

    @logged()
    def get_remove_report_product_preference(self, lebics):
        """ Remove permissions with RemoveReportProductPreference. """

        sql = """select 'RemoveReportProductPreference,'||gro.bic||','||reg.name||','||pg.name as permission
                 from gro_rgr_pg_preferences gretp,
                      groups gro,product_groups pg,
                      regulatory_regimes reg
                 where gro.id=gretp.gro_id
                 and pg.id=gretp.pg_id
                 and gretp.rgr_id=reg.id
                 and gro.bic in ({lebics})
                 order by 1""".format(lebics=self._quote_comma_list(lebics))

        self.log.info(sql)

        result = self.execute_query(sql)

        return [x['PERMISSION'] for x in result]

    @logged()
    def get_user_trade_sources(self, user_name):
        """ Get list of trade sources assigned to a given user """

        sql = """Select ts.name
                from
                SWREF_OWNER.trade_sources ts,
                SWREF_OWNER.su_ts_gro_permissions sutsgro,
                SWREF_OWNER.ts_gro_permissions tsgro,
                SWREF_OWNER.system_users su
                where 1=1
                And ts.id=tsgro.ts_id
                And sutsgro.tsgp_id=tsgro.id
                And sutsgro.su_id=su.id
                And su.username='{user}'""".format(user=user_name)

        self.log.info(sql)
        results = self.execute_query(sql)
        return ";".join([x['NAME'] for x in results])

    @logged()
    def get_participant_books(self, participant):

        sql = """SELECT gb.book_id
                from
                SWREF_OWNER.GROUPS gro,
                SWREF_OWNER.GROUP_BOOKS gb
                WHERE
                gro.id = gb.gro_id
                And gro.name='{participant}'""".format(participant=participant)

        self.log.info(sql)
        results = self.execute_query(sql)
        return ";".join([x['BOOK_ID'] for x in results])

    @logged()
    def get_participant_products(self, participant):

        sql = """SELECT net.name
                from
                SWREF_OWNER.net_gro_permissions ngp,
                SWREF_OWNER.named_entity_types net,
                SWREF_OWNER.groups gro
                WHERE
                net.id = ngp.net_id
                And gro.id = ngp.gro_id
                And gro.name='{participant}'""".format(participant=participant)

        self.log.info(sql)
        results = self.execute_query(sql)
        return ";".join([x['NAME'] for x in results])

    @logged()
    def get_participant_booklist(self, participant):

        sql = """SELECT os.name
                from
                SWREF_OWNER.OBJECT_SETS os,
                SWREF_OWNER.object_types ot,
                SWREF_OWNER.groups gro
                WHERE
                gro.id = os.gro_id
                And os.ot_id = ot.id
                And ot.name = 'Book'
                And gro.name='{participant}'""".format(participant=participant)

        self.log.info(sql)
        results = self.execute_query(sql)
        return ";".join([x['NAME'] for x in results])

    @logged()
    def get_participant_productlist(self, participant):

        sql = """SELECT os.name
                from
                SWREF_OWNER.OBJECT_SETS os,
                SWREF_OWNER.object_types ot,
                SWREF_OWNER.groups gro
                WHERE
                gro.id = os.gro_id
                And os.ot_id = ot.id
                And ot.name = 'Product'
                And gro.name='{participant}'""".format(participant=participant)

        self.log.info(sql)
        results = self.execute_query(sql)
        return ";".join([x['NAME'] for x in results])

    @logged()
    def get_participant_LegalEntities(self, participant):

        sql = """SELECT gro.name
                from
                SWREF_OWNER.groups     gro,
                SWREF_OWNER.group_types gt,
                SWREF_OWNER.group_type_groups gtg
                WHERE
                gro.id = gtg.gro_id
                And gt.short_name = 'LE'
                And gtg.gt_id = gt.id
                And gro.gro_id =
                (select id from SWREF_OWNER.groups where name ='{participant}')""".format(participant=participant)

        self.log.info(sql)
        results = self.execute_query(sql)
        return ";".join([x['NAME'] for x in results])

    @logged()
    def get_user_attribute_value(self, user, attribute):
        """Get user Attribute value for the given attribute type"""

        sql = """SELECT sgat.name,
                sgav.data_value
                FROM
                SWREF_OWNER.system_users su,
                SWREF_OWNER.su_gro_attribute_values sgav,
                SWREF_OWNER.su_gro_attribute_types sgat
                WHERE 1=1
                AND sgav.su_gro_id=su.id
                AND sgat.id=sgav.sgat_id
                AND su.username = '{user}'
                AND sgat.name='{attribute}'""".format(user=user, attribute=attribute)

        self.log.info(sql)
        results = self.execute_query(sql)
        return ";".join([x['DATA_VALUE'] for x in results])

    @staticmethod
    def _quote_comma_list(list_):
        return ','.join(["'{}'".format(x) for x in list_])

    @logged()
    def get_gateway_status(self):
        """ Return the gateway statuses. """

        sql = """select decode(source,'GTR_LINK_OWNER.GTR_LINK_QUEUE_OUT','ODRF_RATES',
                                      'GTR_LINK_OWNER.GTR_EQ_LINK_QUEUE_OUT','ODRF_DF_EQ_HI',
                                      'GTR_LINK_OWNER.GTR_RT_DF_HI_QUEUE_OUT','DF_RATES_HI',
                                      'GTR_LINK_OWNER.GTR_RT_DF_STD_QUEUE_OUT','DF_RATES_STD',
                                      'GTR_LINK_OWNER.GTR_EQ_DF_STD_QUEUE_OUT','DF_EQ_STD',
                                      'GTR_LINK_OWNER.GTR_CR_HI_QUEUE_OUT','ODRF_DF_CR_HI',
                                      'GTR_LINK_OWNER.GTR_CR_DF_STD_QUEUE_OUT','DF_CR_STD', source) source,
                        decode(SCHEDULE_DISABLED,'Y','False','True') DTCC_ENABLED
                 from mgw_schedules
                 where 1=1
                 and source in ('GTR_LINK_OWNER.GTR_LINK_QUEUE_OUT',
                                'GTR_LINK_OWNER.GTR_EQ_LINK_QUEUE_OUT',
                                'GTR_LINK_OWNER.GTR_RT_DF_HI_QUEUE_OUT',
                                'GTR_LINK_OWNER.GTR_RT_DF_STD_QUEUE_OUT',
                                'GTR_LINK_OWNER.GTR_EQ_DF_STD_QUEUE_OUT',
                                'GTR_LINK_OWNER.GTR_CR_HI_QUEUE_OUT',
                                'GTR_LINK_OWNER.GTR_CR_DF_STD_QUEUE_OUT')"""
        self.log.info(sql)

        # DTCC_ENABLED is converted to boolean
        return {s['SOURCE']: s['DTCC_ENABLED'] == 'True' for s in self.execute_query(sql)}

    @logged()
    def get_mso_xml(self,
                    deal_id,
                    version,
                    report_type,
                    regime, status,
                    add_query_string=None,
                    report_party=None,
                    transaction_mode=None):

        transaction_mode = self._get_transaction_mode_query_clause(transaction_mode)

        report_party = self.get_report_party_query_clause(report_party)

        add_query_string = self._get_add_query_string_clause(add_query_string)

        sql_from = """FROM swapp_owner.report_requests rr,
                           swapp_owner.report_request_log rrl,
                           swapp_owner.report_request_log_details rrld,
                           swref_owner.workflow_statuses ws,
                           swref_owner.workflow_statuses rrl_ws,
                           SWAPP_OWNER.message_entity_versions msgentv
                      WHERE rrl.rr_id = rr.id
                      AND rr.current_ws_id = ws.id
                      AND rrl.ws_id = rrl_ws.id
                      AND rrl.id = rrld.rrl_id
                      AND application_id IN ('{deal_id}')
                      AND msgentv.id=rr.mev_id
                      AND msgentv.major_version_number='{version}'
                      AND report_type='{report_type}'
                      AND report_regime='{regime}'
                      {transaction_mode}
                      {report_party}
                      {add_query_string}
                      AND rrl.ws_id IN (SELECT id
                                        FROM swref_owner.workflow_statuses
                                        WHERE rrl_ws.name IN ('{status}'))
                      AND rownum = 1
                      ORDER BY minor_version_number desc""".format(deal_id=deal_id,
                                                                   version=version,
                                                                   report_type=report_type,
                                                                   regime=regime,
                                                                   transaction_mode=transaction_mode,
                                                                   report_party=report_party,
                                                                   add_query_string=add_query_string,
                                                                   status=status)
        result = ''

        sql = """SELECT /*+ index(rrld RRLD_UK1) */ LENGTH(rrld.detail_data.getclobval())
                 {sql_from}
              """.format(sql_from=sql_from)

        self.log.info(sql)

        start = time.time()

        while True and time.time() - start < 300:
            result_length = self.get_single_value_from_db(sql)
            if result_length is not None:
                break
            self.log.info('Waiting for MSO XML...')
            time.sleep(5)

        start = 1
        while len(result) < result_length:
            if result_length - start < 2000:
                length = result_length
            else:
                length = 2000

            sql = """SELECT /*+ index(rrld RRLD_UK1) */ To_Char(SUBSTR(rrld.detail_data.getclobval(),
                                                                      {start},
                                                                      {length}))
                    {sql_from}""".format(start=start, length=length, sql_from=sql_from)

            self.log.info(sql)

            result += self.get_single_value_from_db(sql)

            start += 2000

        return result

    @logged()
    def get_mso_xml_value(self, deal_id, version, report_type, regime, status, xpath,
                          report_party=None, add_query_string=None):
        """ Get a value from the MSO XML using the xpath. """

        if "'" in xpath:
            raise Exception('Please use double quote instead of single quote in xpath: {x}'.format(x=xpath))

        report_party = self.get_report_party_query_clause(report_party)

        add_query_string = self._get_add_query_string_clause(add_query_string)

        sql = """select ''||rrld.detail_data.extract('{xpath}')||''
                 from swapp_owner.report_requests rr,
                      swapp_owner.report_request_log rrl,
                      swapp_owner.report_request_log_details rrld,
                      swref_owner.workflow_statuses ws,
                      swref_owner.workflow_statuses rrl_ws,
                      swapp_owner.message_entity_versions msgentv
                 WHERE rrl.rr_id = rr.id
                 and rr.current_ws_id = ws.id
                 and rrl.ws_id = rrl_ws.id
                 and rrl.id = rrld.rrl_id
                 and application_id IN ('{deal_id}')
                 and msgentv.id=rr.mev_id
                 and msgentv.major_version_number='{version}'
                 and report_type='{report_type}'
                 and report_regime='{regime}'
                 {report_party}
                 {add_query_string}
                 and rrl.ws_id IN (SELECT id FROM swref_owner.workflow_statuses WHERE rrl_ws.name IN ('{status}'))
                 and rownum = 1
                 order by minor_version_number desc""".format(xpath=xpath,
                                                              deal_id=deal_id,
                                                              version=version,
                                                              report_type=report_type,
                                                              regime=regime,
                                                              report_party=report_party,
                                                              add_query_string=add_query_string,
                                                              status=status)
        self.log.info(sql)

        return self.get_single_value_from_db(sql)

    @logged()
    def _get_transaction_mode_query_clause(self, transaction_mode=None):
        if transaction_mode:
            return " and rr.transaction_mode='{transaction_mode}'".format(transaction_mode=transaction_mode)
        else:
            return ""

    @logged()
    def get_report_party_query_clause(self, report_party):
        if report_party:
            return (" and  rrld.detail_data.extract('//*:onBehalfOf/*:partyReference/@href')"
                    " like '{rp}'".format(rp=report_party))
        else:
            return ""

    @logged()
    def _get_add_query_string_clause(self, add_query_string=None):
        if add_query_string:
            return " {a}".format(a=add_query_string)
        else:
            return ""

    @logged()
    def query_latest_mso_status(self, deal_id, status, version=None):
        if version:
            sql = """SELECT /*+ index(rrld RRLD_UK1) */ rownum,
                            rr.report_type,
                            ws.name,
                            rr.report_regime,
                            rr.transaction_mode,
                            rr.transaction_type,
                            msgentv.major_version_number,
                            msgentv.minor_version_number
                     FROM swapp_owner.report_requests rr,
                          swapp_owner.report_request_log rrl,
                          swapp_owner.report_request_log_details rrld,
                          swref_owner.workflow_statuses ws,
                          swref_owner.workflow_statuses rrl_ws,
                          SWAPP_OWNER.message_entity_versions msgentv
                     WHERE rrl.rr_id = rr.id AND rr.current_ws_id = ws.id
                     AND rrl.ws_id = rrl_ws.id AND rrl.id = rrld.rrl_id (+)
                     AND application_id in ({deal_id})
                     AND rrl_ws.id=rr.current_ws_id AND msgentv.parent_mev_id=rr.mev_id
                     AND msgentv.major_version_number={version}""".format(deal_id=deal_id, version=version)
        else:
            if status != 'Caution':
                xml = """To_Char(SUBSTR(xmltype.getClobVal(rrld.detail_data),
                                        instr(xmltype.getClobVal(rrld.detail_data),
                                        '{status}'),
                                        3500)) XML""".format(status=status)
            else:
                xml = 'To_Char(SUBSTR(xmltype.getClobVal(rrld.detail_data),1,4000)) XML'

            sql = """SELECT /*+ index(rrld RRLD_UK1) */rownum,
                            rr.application_id,
                            rrl_ws.name,
                            rr.report_type,
                            {xml},
                            rr.report_to,
                            rr.asset_class,
                            rr.transaction_type,
                            to_char(rrl.created_date_time)
                     FROM swapp_owner.report_requests rr,
                          swapp_owner.report_request_log rrl,
                          swapp_owner.report_request_log_details rrld,
                          swref_owner.workflow_statuses ws,
                          swref_owner.workflow_statuses rrl_ws
                     WHERE rrl.rr_id = rr.id
                     AND rr.current_ws_id = ws.id
                     AND rrl.ws_id = rrl_ws.id
                     AND rrl.id = rrld.rrl_id
                     AND application_id IN ('{deal_id}')
                     AND rrl.ws_id IN (SELECT id FROM swref_owner.workflow_statuses WHERE rrl_ws.name IN ('{status}'))
                     ORDER BY rrl.created_date_time""".format(xml=xml, deal_id=deal_id, status=status)
        self.log.info(sql)

        return self.execute_query(sql)

    @logged()
    def query_mso_report_error(self, deal_id, status):
        """ Query the MSO report error for deal id with status"""
        data = 'Error'
        if status == 'Warning':
            data = 'Warning'

        sql = """select rownum,
                        rr.application_id,
                        rr.report_type,
                        extractvalue(rrld.detail_data,'//{data}') XML,
                        rr.asset_class,
                        rrl_ws.name,
                        rr.report_regime
                 from swapp_owner.report_requests rr,
                      swapp_owner.report_request_log rrl,
                      swapp_owner.report_request_log_details rrld,
                      swref_owner.workflow_statuses ws,
                      swref_owner.workflow_statuses rrl_ws
                 where rrl.rr_id = rr.id
                 and rr.current_ws_id = ws.id
                 and rrl.ws_id = rrl_ws.id
                 and rrl.id = rrld.rrl_id
                 and rrld.detail_type = '{data}'
                 and application_id = {deal_id}
                 and rrl_ws.name = '{status}'
                 order by rrl.created_date_time""".format(status=status, deal_id=deal_id, data=data)

        self.log.info(sql)
        results = self.execute_query(sql)
        return results

    @logged()
    def check_for_mso_errors(self, results, expected_result):
        """ Check MSO XML for errors. """

        for result in results:
            mso_errors = self.convert_mso_error_text_to_list(result['XML'])

            if expected_result == 'False':
                utils.assertEqual(len(mso_errors), 0, 'MSO errors were not expected but were returned')
            else:
                utils.assertNotEqual(len(mso_errors), 0, 'MSO errors were expected but not returned')

    @staticmethod
    @logged()
    def convert_mso_error_text_to_list(value):
        """ Converts mso error text to a list of dictionaries. """

        if 'Location' not in value:
            return [{'Code': value.split('\n')}]
        else:
            items = value.split('\n')
            result = []
            for item in items:
                code, location, description = item.split(' : ')
                result.append({'Code': code.replace('Code - ', ''),
                               'Location': location.replace('Location - ', ''),
                               'Description': description.replace('Description - ', '')})
            return result

    @logged()
    def log_mso_warning(self, results, deal_id):
        """ Compare MSO warnings against list of expected warnings. """
            
        for result in results:
            self.log.info(result)

            mso_warnings = self.convert_mso_error_text_to_list(result['XML'])

            for mso_warning in mso_warnings:
                actual_warning = {'Code': mso_warning['Code'],
                                  'Description': mso_warning['Description'],
                                  'Regime': result['REPORT_REGIME']}

                expected_warning = utils.find_in_list_of_dictionaries(self.expected_mso_warnings, **actual_warning)

                if expected_warning:
                    if expected_warning['LogCode'] != 'Info':
                        raise utils.AutoAssertionError(expected_warning, actual_warning, 'Found an MSO warning which '
                                                                                         'is to be handled as an error')
                    else:
                        self.log.info('Found an expected MSO warning expected: '
                                      '{expected} actual: {actual}'.format(expected=expected_warning,
                                                                           actual=actual_warning))
                else:
                    raise utils.AutoAssertionError(None, actual_warning, 'Found an MSO warning which was not expected')
    
    @logged()
    def log_mso_caution(self, results, deal_id):
        """ Log MSO Cautions.  They do not cause an error and are just for information. """
        
        for result in results:
            self.log.info(result)

    def le_exists(self, bic):
        sql = "select * from swref_owner.groups where bic = '{bic}'".format(bic=bic)
        return len(self.execute_query(sql)) > 0

    @logged()
    def get_party_name_withheld(self, party, deal_id, report_type):
        """ Get the masked party for deal_id and report_type. """

        sql = """SELECT ''||rrld.detail_data.extract('//*:party[@id="{party}"]/*:partyId[text()="Name Withheld"]//text()')||'' withheld
                 FROM swapp_owner.report_requests rr,
                      swapp_owner.report_request_log rrl,
                      swapp_owner.report_request_log_details rrld,
                      swref_owner.workflow_statuses ws,
                      swref_owner.workflow_statuses rrl_ws
                 WHERE rrl.rr_id = rr.id
                 AND rr.current_ws_id = ws.id
                 AND rrl.ws_id = rrl_ws.id
                 AND rrl.id = rrld.rrl_id (+)
                 AND application_id IN ('{deal_id}')
                 AND rrl.ws_id in (SELECT id FROM swref_owner.workflow_statuses WHERE name in ('Completed'))
                 AND rr.report_type ='{report_type}'
                 ORDER BY rr.id, rrl.created_date_time""".format(party=party,
                                                                 deal_id=deal_id,
                                                                 report_type=report_type)

        self.log.info(sql)

        return self.get_single_value_from_db(sql)
