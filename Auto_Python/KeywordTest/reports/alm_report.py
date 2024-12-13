from core.oracle import OracleConnection
from core.logs import Logger, logged
from core import utils
from datetime import datetime


class ALMReport(OracleConnection):
    @logged()
    def __init__(self):
        super(ALMReport, self).__init__('QC_MW', 'markitwire_read', 'testteam')

        self.log = Logger().get_logger()

        self.status_names = {'Passed': 'PASSED',
                             'Failed': 'FAILED',
                             'No Run': 'NO_RUN',
                             'Blocked': 'BLOCKED',
                             'Descoped': 'DESCOPED',
                             'N/A': 'N_A',
                             'Not Completed': 'NOT_COMPLETED',
                             'Queued': 'QUEUED'}

    @logged()
    def get_execution_start_date(self, **kwargs):
        """ Get the start date of the execution cycle specified by where. """

        where = "and ".join(["{k} = '{v}'".format(k=k, v=kwargs[k]) for k in kwargs])

        sql = """select MIN(TC_EXEC_DATE)
                 from V_ALL_CYCLE_TEST_DETAILS
                 where {where}
                 and CFOLDER_L3 not like '%00. Smoke%'""".format(where=where)

        start_date = self.get_single_value_from_db(sql)

        return datetime.strptime(str(start_date), '%Y-%m-%d %H:%M:%S').strftime('%Y-%m-%d')

    @logged()
    def get_execution_end_date(self, **kwargs):
        """ Get the start date of the execution cycle specified by where. """

        where = "and ".join(["{k} = '{v}'".format(k=k, v=kwargs[k]) for k in kwargs])

        sql = """select MAX(TC_EXEC_DATE)
                 from V_ALL_CYCLE_TEST_DETAILS
                 where {where}
                 and CFOLDER_L3 not like '%00. Smoke%'""".format(where=where)

        end_date = self.get_single_value_from_db(sql)

        return datetime.strptime(str(end_date), '%Y-%m-%d %H:%M:%S').strftime('%Y-%m-%d')

    @logged()
    def get_latest_cycle_folder(self, cfolder_l1):
        """ Gets the most recent cycle execution folder for the specified release and rig.

            e.g.
            ~~Release 12.0 Rig 4~~06. QTP Cycle 3.
        """
        latest_date = self.get_execution_end_date(cfolder_l1=cfolder_l1)

        latest_date = datetime.strptime(str(latest_date), '%Y-%m-%d').strftime("%d-%b-%y")

        # Fetch the latest latest cycle using latest execution date
        sql = """select MAX(CFOLDER_L2)
                 from V_ALL_CYCLE_TEST_DETAILS
                 where TC_EXEC_DATE >= '{latest_date}'
                 and CFOLDER_L1 = '{cfolder_l1}'
                 and CFOLDER_L3 not like '%00. Smoke%'""".format(latest_date=latest_date, cfolder_l1=cfolder_l1)

        return self.get_single_value_from_db(sql)

    @logged()
    def get_distinct_test_status(self, **kwargs):
        where = "and ".join(["{k} = '{v}'".format(k=k, v=kwargs[k]) for k in kwargs])

        sql = """select distinct TC_STATUS, DECODE(TC_STATUS, 'Passed', 1,
                                             'Failed', 2,
                                             'No Run', 3,
                                             'Blocked', 4,
                                             'Descoped', 5,
                                             'N/A', 6,
                                             'Not Completed', 7,
                                             'Queued', 8
                                             ) as STATUS_ORDER
                                       from V_ALL_CYCLE_TEST_DETAILS
                                       where {where}
                                       and CFOLDER_L3 not like '%00. Smoke%'
                                       order by STATUS_ORDER""".format(where=where)
        self.log.info(sql)

        result = self.execute_query(sql)

        return [x['TC_STATUS'] for x in result]

    @logged()
    def get_execution_summary(self, select, report, total):
        """ This builds a table of results for the specified release and rig. """

        select_dictionary = utils.name_value_pair_to_dictionary(select, ';', '=')

        statuses = self.get_distinct_test_status(**select_dictionary)

        sums = ['sum(decode(TC_STATUS,\'{k}\',COUNTOF,0)) as {a}'.format(k=k, a=self.status_names[k]) for k in statuses]

        sums = ',\n'.join(sums)

        where_status = ',\n'.join("'{k}'".format(k=k) for k in statuses)

        where = "and ".join(["{k} = '{v}'".format(k=k, v=select_dictionary[k]) for k in select_dictionary])

        if total == 'True':
            select = """case grouping({report}) when 1 then 'Total'
                        else {report} end as FOLDER""".format(report=report)

            group_by = """group by rollup({report})
                          order by {report}""".format(report=report)
        else:
            select = """{report} as FOLDER""".format(report=report)

            group_by = """group by {report}
                          order by {report}""".format(report=report)

        sql = """select {select},
                        sum(COUNTOF) as TOTAL,
                        {sums}
                 from
                 (
                     select {report}, TC_STATUS,
                     nvl(count(*), 0) COUNTOF
                     from V_ALL_CYCLE_TEST_DETAILS
                     where 1=1
                     and TC_STATUS in ({where_status})
                     and {where}
                     and CFOLDER_L3 not like '%00. Smoke%'
                     group by {report}, TC_STATUS)
                 {group_by}""".format(select=select,
                                      report=report,
                                      sums=sums,
                                      where_status=where_status,
                                      where=where,
                                      group_by=group_by)
        self.log.info(sql)

        result = self.execute_query(sql)

        if total == 'True':
            headers = 'Folder\t{s}\tTotal'.format(s='\t'.join(statuses))

            rows = [headers]

            for i in range(0, len(result)):
                row = '{fl}\t{fd}\t{t}'.format(fl=result[i]['FOLDER'].replace('~~', '\\'),
                                               fd='\t'.join([str(result[i][self.status_names[k]]) for k in statuses]),
                                               t=result[i]['TOTAL'])
                rows.append(row)
        else:
            headers = 'Folder\t{s}'.format(s='\t'.join(statuses))

            rows = [headers]

            for i in range(0, len(result)):
                row = '{fl}\t{fd}'.format(fl=result[i]['FOLDER'].replace('~~', '\\'),
                                          fd='\t'.join([str(result[i][self.status_names[k]]) for k in statuses]))
                rows.append(row)

        output = '\n'.join(rows)

        filename = utils.get_temp_file()

        with open(filename, 'wt') as f:
            f.write(output)

        return filename

    @logged()
    def get_execution_summary_for_one_folder(self, folder, value):
        """ This builds a table of results for the specified release and rig. """

        select_dictionary = {folder: value}

        statuses = self.get_distinct_test_status(**select_dictionary)

        sums = ['sum(decode(TC_STATUS,\'{k}\',COUNTOF,0)) as {a}'.format(k=k, a=self.status_names[k]) for k in statuses]

        sums = ',\n'.join(sums)

        where_status = ',\n'.join("'{k}'".format(k=k) for k in statuses)

        sql = """select {sums}
                 from
                 (
                     select TC_STATUS,
                     nvl(count(*), 0) COUNTOF
                     from V_ALL_CYCLE_TEST_DETAILS
                     where 1=1
                     and TC_STATUS in ({where_status})
                     and {folder}='{value}'
                     and CFOLDER_L3 not like '%00. Smoke%'
                     group by {folder}, TC_STATUS)

                 """.format(folder=folder,
                            value=value,
                            sums=sums,
                            where_status=where_status)
        self.log.info(sql)

        result = self.execute_query(sql)

        rows = ['\t'.join(statuses)]

        for i in range(0, len(result)):
            rows.append('\t'.join([str(result[i][self.status_names[k]]) for k in statuses]))

        output = '\n'.join(rows)

        filename = utils.get_temp_file()

        with open(filename, 'wt') as f:
            f.write(output)

        return filename

    @logged()
    def get_migration_summary_for_one_folder(self, folder, value):
        """ This builds a table of results for the specified release and rig. """

        sql = """select 'Migrated' as Migrated, 'Passed' as STATUS, nvl(count(*), 0) COUNTOF
                 from V_ALL_CYCLE_TEST_DETAILS
                 where 1=1
                 and TC_STATUS = 'Passed'
                 and {folder} = '{value}'
                 and CFOLDER_L3 not like '%00. Smoke%'
                 and nvl(TC_USER_24, 'N') = 'Y'
                 union all
                 select 'Migrated' as Migrated, 'Failed' as STATUS, nvl(count(*), 0) COUNTOF
                 from V_ALL_CYCLE_TEST_DETAILS
                 where 1=1
                 and TC_STATUS = 'Failed'
                 and {folder} = '{value}'
                 and CFOLDER_L3 not like '%00. Smoke%'
                 and nvl(TC_USER_24, 'N') = 'Y'
                 union all
                 select 'Not Migrated' as Migrated, 'Passed' as STATUS, nvl(count(*), 0) COUNTOF
                 from V_ALL_CYCLE_TEST_DETAILS
                 where 1=1
                 and TC_STATUS = 'Passed'
                 and {folder} = '{value}'
                 and CFOLDER_L3 not like '%00. Smoke%'
                 and nvl(TC_USER_24, 'N') = 'N'
                 union all
                 select 'Not Migrated' as Migrated, 'Failed' as STATUS, nvl(count(*), 0) COUNTOF
                 from V_ALL_CYCLE_TEST_DETAILS
                 where 1=1
                 and TC_STATUS = 'Failed'
                 and {folder} = '{value}'
                 and CFOLDER_L3 not like '%00. Smoke%'
                 and nvl(TC_USER_24, 'N') = 'N'
                 """.format(folder=folder,
                            value=value)
        self.log.info(sql)

        result = self.execute_query(sql)

        return {'Migrated': {'Passed': result[0]['COUNTOF'],
                             'Failed': result[1]['COUNTOF']},
                'Not Migrated': {'Passed': result[2]['COUNTOF'],
                                 'Failed': result[3]['COUNTOF']}}

    @logged()
    def get_mwdev_incidents_for_release(self, cfolder_l2):
        """ Build a table of each test failure due to an MWDEV in the folder cfolder_l2. """

        sql = """select TESTNOTE,
                        listagg(CLIENT, ',') within group (order by CLIENT) as CLIENTS,
                        sum(COUNTOF) as COUNTOF
                 from
                 (   select TC_USER_09 as TESTNOTE,
                            replace(regexp_replace(RCYC_NAME, '[0-9\.]+ Rig [0-9]+ - ', ''), ' Client', '') as CLIENT,
                            count(*) AS COUNTOF
                     from V_ALL_CYCLE_TEST_DETAILS
                     where TC_STATUS = 'Failed'
                     --and regexp_like(TC_USER_09, '^MWDEV-[0-9]+$')
                     and CFOLDER_L2 = '{cfolder_l2}'
                     and CFOLDER_L3 not like '%00. Smoke%'
                     and TC_USER_09 is not null
                     group by TC_USER_09,
                              replace(regexp_replace(RCYC_NAME, '[0-9\.]+ Rig [0-9]+ - ', ''), ' Client', '')
                     order by 1, 2)
                 group by TESTNOTE
                 order by COUNTOF desc""".format(cfolder_l2=cfolder_l2)

        self.log.info(sql)

        return self.execute_query(sql)

    @logged()
    def get_distinct_cycles(self, cfolder_l1):
        sql = """select distinct CFOLDER_L2
                 from V_ALL_CYCLE_TEST_DETAILS
                 where 1=1
                 and CFOLDER_L1 = '{cfolder_l1}'
                 and CFOLDER_L3 not like '%00. Smoke%'
                 order by 1""".format(cfolder_l1=cfolder_l1)

        rows = self.execute_query(sql)

        return [r['CFOLDER_L2'] for r in rows]

    @logged()
    def get_failures_missing_test_notes(self, release, rig):
        folder = '~~Release {release} Rig {rig}'.format(release=release, rig=rig)

        sql = """select CFOLDER_L2 as Folder,
                            nvl(TC_USER_07, 'Not Specified') as Area,
                            count(*) AS COUNTOF
                 from   V_ALL_CYCLE_TEST_DETAILS
                 where  TC_STATUS = 'Failed'
                 and    CFOLDER_L1 = '{folder}'
                 and    CFOLDER_L3 not like '%00. Smoke%'
                 and    TC_USER_09 is null
                 group by CFOLDER_L2, nvl(TC_USER_07, 'Not Specified')
                 order by CFOLDER_L2 asc, countof desc""".format(folder=folder)

        self.log.info(sql)

        result = self.execute_query(sql)

        rows = ['Folder\tArea\tCount']

        for i in range(0, len(result)):
            rows.append('{f}\t{a}\t{c}'.format(f=result[i]['FOLDER'], a=result[i]['AREA'], c=result[i]['COUNTOF']))

        output = '\n'.join(rows)

        filename = utils.get_temp_file()

        with open(filename, 'wt') as f:
            f.write(output)

        return filename

    @logged()
    def _get_failure_reasons(self, folder, value):
        """ Get failure reasons for the specified folder. """

        sql = """select  s.st_step_name as type,
        translate(dbms_lob.substr(s.st_description, 200, 1), chr(10)||chr(11)||chr(13), ' ') failure_reason,
                         count(*) as COUNTOF
                 from    v_mwanlys_tip_plan_statuses v, step s
                 where   {folder} = '{value}'
                 and     testcycle_status = 'Failed'
                 and     s.st_status = 'Failed'
                 and     v.run_id = s.st_run_id
                 and     s.st_step_name not in ('Traceback', 'Keyword Debug log')
                 group by s.st_step_name, translate(dbms_lob.substr(s.st_description, 200, 1), chr(10)||chr(11)||chr(13), ' ')
                 order by 3 desc""".format(folder=folder, value=value)

        self.log.info(sql)

        result = self.execute_query(sql)

        rows = ['Type\tFailure Reason\tCount']

        for i in range(0, len(result)):
            rows.append('{t}\t{f}\t{c}'.format(t=result[i]['TYPE'],
                                               f=result[i]['FAILURE_REASON'],
                                               c=result[i]['COUNTOF']))

        output = '\n'.join(rows)

        filename = utils.get_temp_file()

        with open(filename, 'wt') as f:
            f.write(output)

        return filename
