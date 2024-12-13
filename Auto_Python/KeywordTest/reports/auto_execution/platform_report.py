import sys
sys.path.append(r'M:\MarkitWire_QTP\Auto_Python\KeywordTest')

import argparse
import datetime
import cx_Oracle
import getpass
import os
import time
from jira.client import JIRA
from core.oracle import OracleConnection
import emailmessage

def get_impediments(file_path):
        """ This function is to read config file for list of impediments """
        with open (file_path, 'rt') as f:
                return f.read()


def get_startdate_cycle(db,reportdata):
        """ This function is to fetch start date of cycle 1 on any Release
        Start date will use in Jira query to fetch number of smoke and short notice request"""
        
        query_startdate_cycle1 = """(Select MIN(TC_EXEC_DATE) AS DATE1
                                FROM V_ALL_CYCLE_TEST_DETAILS
                                WHERE CFOLDER_L2 LIKE '%Release {release_version} Rig {rig_version}%'
                                AND CFOLDER_L3 NOT LIKE '%00. Smoke%')""".format(release_version=reportdata['release_version'], \
                                rig_version=reportdata['rig_version'])
        
        fetch_data = db.execute_query(query_startdate_cycle1)
        start_date_cycle = fetch_data[0]['DATE1']
        
        reportdata['start_date_cycle'] = datetime.datetime.strptime(str(start_date_cycle), '%Y-%m-%d %H:%M:%S').strftime('%Y-%m-%d')


def get_latest_cycle(db,reportdata):
        """This function is to fetch start & tentaitve end date date of execution of latest cycle"""
        query_latest_exedate = """(Select MAX(TC_EXEC_DATE) AS DATE1
                                FROM V_ALL_CYCLE_TEST_DETAILS
                                WHERE CFOLDER_L2 LIKE '%Release {release_version} Rig {rig_version}%'
                                AND CFOLDER_L3 NOT LIKE '%00. Smoke%')""".format(release_version=reportdata['release_version'],  \
                                rig_version=reportdata['rig_version'])

        fetch_data = db.execute_query(query_latest_exedate)
      
        latest_date = fetch_data[0]['DATE1']
        reportdata['latest_date'] = datetime.datetime.strptime(str(latest_date),'%Y-%m-%d %H:%M:%S').strftime("%d-%b-%y")


        # query to fetch the latest latest cycle using latest execution date
        query_latest_cycle = """SELECT MAX(CFOLDER_L2) AS FOLDER1
                                FROM V_ALL_CYCLE_TEST_DETAILS WHERE
                                TC_EXEC_DATE >= '{latest_date}'
                                AND CFOLDER_L2 LIKE '%Release {release_version} Rig {rig_version}%'
                                AND CFOLDER_L3 NOT LIKE '%00. Smoke%'""".format(latest_date=reportdata['latest_date'], \
                                release_version=reportdata['release_version'],rig_version=reportdata['rig_version'])

        fetch_data2 = db.execute_query(query_latest_cycle)
        reportdata['latest_cycle'] = fetch_data2[0]['FOLDER1']


        #query to fetch latest cycle start date
        query_latest_cycle_startdate =  """(Select MIN(TC_EXEC_DATE) AS DATE1
                                            FROM V_ALL_CYCLE_TEST_DETAILS
                                            WHERE CFOLDER_L2 = '{latest_cycle}'
                                            AND CFOLDER_L3 NOT LIKE '%00. Smoke%')""".format(latest_cycle=reportdata['latest_cycle'])

        fetch_data = db.execute_query(query_latest_cycle_startdate)
        
        latest_cycle_startdate = fetch_data[0]['DATE1']
        
        reportdata['latest_cycle_startdate'] = datetime.datetime.strptime(str(latest_cycle_startdate),'%Y-%m-%d %H:%M:%S').strftime("%d-%b-%y")

        # calculate tentative end date by add 8 days to execution start date of latest cycle
        latest_tentative_enddate = datetime.timedelta(days=8) + datetime.datetime.strptime(str(latest_cycle_startdate),'%Y-%m-%d %H:%M:%S')

        reportdata['latest_tentative_enddate']=datetime.datetime.strptime(str(latest_tentative_enddate), '%Y-%m-%d %H:%M:%S').strftime('%d-%b-%y')
        


def get_cycle(db,reportdata):
        """ This function to fetch distinct regression cycles """
        folder=[]
        query_cycle = """(Select distinct(CFOLDER_L2) AS FOLDER1
                FROM V_ALL_CYCLE_TEST_DETAILS
                Where CFOLDER_L2 LIKE '%Release {release_version} Rig {rig_version}%'
                AND CFOLDER_L2 NOT LIKE '%ToBeDeleted%'
                AND CFOLDER_L3 NOT LIKE '%00. Smoke%')
                ORDER BY 1""".format(release_version=reportdata['release_version'],rig_version=reportdata['rig_version'])

        fetch_data = db.execute_query(query_cycle)
       
        for i in range(len(fetch_data)):
                folder.append(fetch_data[i]['FOLDER1'])
        reportdata['report_cycle'] = folder


def get_execution_summary(db,reportdata):
        """ This function is to fetch number of tests Passed, No Run & Failed in each cycle and for tidy up execution summary """
        records=[]                     
        for i in range(len(reportdata['report_cycle'])):
                query_execution_stats = """(SELECT CFOLDER_L2 AS RELEASE_FOLDER,
                            TC_Status AS STATUS,
                            CASE WHEN COUNT(*)>=1 THEN COUNT(*) ELSE 0 END AS COUNTOF
                            FROM V_ALL_CYCLE_TEST_DETAILS
                            WHERE TC_STATUS IN ('Passed', 'Failed', 'No Run')
                            AND CFOLDER_L2 LIKE '%{cycle_version}%' 
                            AND CFOLDER_L2 NOT LIKE '%ToBeDeleted%'
                            AND CFOLDER_L3 NOT LIKE '%00. Smoke%'
                            GROUP by CFOLDER_L2,TC_STATUS) 
                            ORDER BY 1""".format(cycle_version = reportdata['report_cycle'][i])
                records.append(db.execute_query(query_execution_stats))

        cycle_summary = []
        test_total_release = 0
        for j in range(len(records)):
                test_execute = 0
                test_total = 0
                for k in range(len(records[j])):
                        if records[j][k]['STATUS'] == 'Failed':
                                test_execute += records[j][k]['COUNTOF']
                                test_total += records[j][k]['COUNTOF']
                                test_total_release += records[j][k]['COUNTOF']
                                test_failed = records[j][k]['COUNTOF']
                        if records[j][k]['STATUS'] == 'Passed':
                                test_execute += records[j][k]['COUNTOF']
                                test_total += records[j][k]['COUNTOF']
                                test_total_release += records[j][k]['COUNTOF']
                                test_passed = records[j][k]['COUNTOF']
                        if records[j][k]['STATUS'] == 'No Run':
                                test_total += records[j][k]['COUNTOF']
                                test_norun = records[j][k]['COUNTOF']
                cycle_summary.append('{cycle} = {total} [Passed = {passed}%, Failed = {failed}%, No Run = {norun}% ]'.format(cycle = records[j][k]['RELEASE_FOLDER'], \
                                total = test_execute,passed=(test_passed*100)/test_total,failed=(test_failed*100)/test_total,norun=(test_norun*100)/test_total))

        reportdata['execution_summary'] = cycle_summary
        reportdata['total_test_executed_release'] = test_total_release


def get_mwtestnotescount(db,reportdata):
        """This function is to fetch stats on testnotes for failure tests only MWDEV """
        query_testnotes = """(SELECT TC_USER_09 AS TESTNOTE,
                                COUNT(*) AS COUNTOF
                                FROM V_ALL_CYCLE_TEST_DETAILS
                                Where TC_STATUS = 'Failed'
                                AND TC_USER_09 LIKE '%MWDEV%'
                                AND TC_USER_09 NOT LIKE '%/%'
                                AND CFOLDER_L2 LIKE '%Release {release_version} Rig {rig_version}%' 
                                AND CFOLDER_L3 NOT LIKE '%00. Smoke%' 
                                GROUP by TC_USER_09)
                                ORDER BY 1""".format(release_version=reportdata['release_version'],rig_version=reportdata['rig_version'])

        testnotes_count = db.execute_query(query_testnotes)
        
        jira_id_string = []

        for i in range(len(testnotes_count)):
                jira_id_string.append(testnotes_count[i]['TESTNOTE'])
        reportdata['jira_ids'] = jira_id_string

        tests_failed_count=[]
        for j in range(len(testnotes_count)):
                tests_failed_count.append(testnotes_count[j]['COUNTOF'])
                
        reportdata['tests_failed_count_jira'] = tests_failed_count

def get_clientversion(db,reportdata):
        """ This function is to fetch client version affected due to MWDEV """
        defect_client_version =[]
        client_found=""
        for jira_id in reportdata['jira_ids']:
                client_version = ''
                client_found = ''
                query_client = """(SELECT Distinct(RCYC_NAME) AS CLIENT
                                FROM V_ALL_CYCLE_TEST_DETAILS
                                Where TC_STATUS = 'Failed'
                                AND TC_USER_09 = '{MWDEV_id}' 
                                AND CFOLDER_L2 LIKE '%Release {release_version} Rig {rig_version}%' 
                                AND CFOLDER_L3 NOT LIKE '%00. Smoke%')
                                ORDER BY 1""".format(MWDEV_id=jira_id.replace('"','\''),rig_version=reportdata['rig_version'],  \
                                release_version=reportdata['release_version'])

                fetch_data = db.execute_query(query_client)
                for i in range(len(fetch_data)):
                        client_version = str(fetch_data[i]['CLIENT'])
                        client_version = client_version.split('-')
                        client_version = str(client_version[1]).replace(' Client',',')
                        client_found += client_version
              
                defect_client_version.append(client_found)

        reportdata['defect_client_version'] = defect_client_version
        

def get_jira_data(reportdata):
        """ This function is to setup connection with Jira to fetch Defects Count, Smoke Execution count, Short Notice count etc"""

        username = getpass.getuser()

        with open(os.path.join(os.environ['USERPROFILE'], 'p.txt'), 'rt') as f:
                password = f.read()

        reportdata['jira'] = JIRA({'server': 'https://msjira.markitserv.com'}, basic_auth=(username,password))

        reporters = ["akhil.gupta","alan.caddy","apurv.gupta","jeong.lee","john.christopher","may.wong","paramjeet.singh","peter.lockwood", \
                     "rachel.beth","stephen.swannell","suraj.murari","vaibhav.sagar","rohan.mehta","durga.nunna","apoorv.parmar"]

        reporters_string = ', '.join('"{0}"'.format(w) for w in reporters)

        #Defect raised for MW
        search_string_MW = 'reporter in ({reporters}) AND created >= {date} AND project = MWDEV'.format(reporters = reporters_string,date=reportdata['start_date_cycle'])
        
        list_of_issues_MW = reportdata['jira'].search_issues(search_string_MW)
        reportdata['count_defect_MW'] = list_of_issues_MW.total

        # Defect raised for MTM
        search_string_MTM = 'reporter in ({reporters}) AND created >= {date} AND project = MTM'.format(reporters = reporters_string,date=reportdata['start_date_cycle'])
        list_of_issues_MTM = reportdata['jira'].search_issues(search_string_MTM)
        reportdata['count_defect_MTM'] = list_of_issues_MTM.total

        # Total Defectraised
        reportdata['count_defect'] = reportdata['count_defect_MW'] + reportdata['count_defect_MTM']

        # Total number of ShortNotice Requests closed after start date
        search_string_shortnotice = 'resolved >= {date} AND summary ~ "Short" AND summary ~ "Notice" AND project = "Regression Execution"'.format(date=reportdata['start_date_cycle'])
        list_of_shortnoticeitem = reportdata['jira'].search_issues(search_string_shortnotice)
        reportdata['count_short_notice'] = list_of_shortnoticeitem.total

        # Total number of Smoke Execution
        search_smoke_string = 'project = "Smoke Execution" AND resolved >= "' + reportdata['start_date_cycle'] + '"'
        list_of_smoke = reportdata['jira'].search_issues(search_smoke_string)
        reportdata['count_smoke'] = list_of_smoke.total         


def get_defect_data(reportdata):
        """ This function for tidy up defect summary - fetching Jira ID, Status, Priority, Programme, Fix Version """
        defect_id=[]
        defect_status=[]
        defect_program=[]
        defect_priority=[]
        defect_fixversion=[]
        defects_comment_author=[]
        comment_authors=""

        for issue1 in reportdata['jira_ids']:
            search_jira = 'id = ' + issue1 + ''
            defect_jira_data = reportdata['jira'].search_issues(search_jira)
            defect_id.append(defect_jira_data[0].key)
            defect_status.append(defect_jira_data[0].fields.status.name)
            defect_program.append(defect_jira_data[0].fields.customfield_14000.value)
            defect_priority.append(defect_jira_data[0].fields.priority.name)
            defect_fixversion.append(defect_jira_data[0].fields.fixVersions[0].name)
            issue2 = reportdata['jira'].issue(defect_jira_data[0].key, expand='comment')
            for comment in issue2.fields.comment.comments:
                comment_authors += ', ' + comment.author.displayName

            defects_comment_author.append(comment_authors)
            
            reportdata['defect_id'] = defect_id
            reportdata['defect_status'] = defect_status
            reportdata['defect_program'] = defect_program
            reportdata['defect_priority'] = defect_priority
            reportdata['defect_fixversion'] = defect_fixversion
            reportdata['defect_status'] = defect_status
            reportdata['defects_comment_author'] = defects_comment_author
                
      

def format_email_content(impediments,reportdata):
        """This function is to format email content which need to send for platform meeting"""
        regression_dash_board = "https://msjira.markitserv.com/secure/RapidBoard.jspa?rapidView=310"
        smoke_dash_board = "https://msjira.markitserv.com/secure/RapidBoard.jspa?rapidView=311"

        html = """\
        <!DOCTYPE html>
        <html>
          <head></head>
          <body>
        Hello,<br><br>

        Cycle failure report for {release_version} Release is as follow:<br><br>

        <u>Reported Impediments this week:</u><br>
        {impediments}<br><br>


        <u>Short Notice Execution (since {start_date_cycle}):</u><br>
        1. Smoke execution = {count_smoke}<br>
        2. Short notice sanity execution= {count_short_notice}<br><br>

        <b>Notes:</b><br>
        <i>The following boards contain the tickets and results of all short notice execution:<br>
        Regression execution regression board {regression_dash_board}<br>
        Smoke execution board {smoke_dash_board}</i><br><br>


        <u>Unique Defects Raised</u><br>
        Since {release_version} cycle 1 started = {count_defect} (MW = {count_defect_MW} & MTM = {count_defect_MTM})<br><br>



        """.format(release_version=reportdata['release_version'], impediments=impediments, start_date_cycle=reportdata['start_date_cycle'], \
            count_smoke=reportdata['count_smoke'], count_short_notice=reportdata['count_short_notice'], smoke_dash_board=smoke_dash_board, \
            regression_dash_board=regression_dash_board, count_defect=reportdata['count_defect'], count_defect_MTM=reportdata['count_defect_MTM'], \
            count_defect_MW=reportdata['count_defect_MW'])

        html += '<u>Regression Tests Executed {release} :</u><br>'.format(release = reportdata['release_version'])
        for cycle_execution in reportdata['execution_summary']:
                html += str(cycle_execution) + '<br>'

        html += 'Total number of tests executed = {total_test} <br><br>'.format(total_test = reportdata['total_test_executed_release'])

        html += """<u>Latest Cycle:</u><br>
        {latest_cycle}<br>
        Execution start date - {latest_cycle_startdate}<br>
        Execution end date ~ {latest_tentative_enddate}<br><br>""".format(latest_cycle_startdate=reportdata['latest_cycle_startdate'], \
        latest_cycle=reportdata['latest_cycle'], latest_tentative_enddate=reportdata['latest_tentative_enddate'])

        html += '<u>Incidents in Cycles</u><br>'

        html += '<b>Key</b><br>'

        html += '<font color = "#FFA62F">Amber = Completed triage but not resolved or closed</font><br>'

        html += '<font color = "green">Green = Resolved and awaiting retest</font><br>'
         
        html += '<font color="red">RED = Awaiting triage and not resolved or closed </font><br>'

        html += '<table border=1>'
                
        html += '<tr><th>Source Incident</th><th>Tests Failing</th><th>Programme</th><th>Priority</th><th>Fix Version</th><th>Client</th>  \
        <th>Comment</th>'

        for i in xrange(len(reportdata['jira_ids'])):
                if str(reportdata['defect_status'][i]) == "Closed" or str(reportdata['defect_status'][i]) == "Resolved":
                        pass
                else:
                        anycomment = ""
                        anycomment = (color_code(reportdata['defects_comment_author'][i],reportdata['defect_fixversion'][i],reportdata))
                        if anycomment != "":
                                html += '<tr>'
                                html += '<td><a href="https://msjira.markitserv.com/browse/' + reportdata['defect_id'][i] + '">' + \
                                        reportdata['defect_id'][i] + '</a></td>'
                                html += '<td><font color = "red">' + str(reportdata['tests_failed_count_jira'][i]) + '</td>'
                                html += '<td><font color = "red">' + str(reportdata['defect_program'][i]) + '</td>'
                                html += '<td><font color = "red">' + str(reportdata['defect_priority'][i]) + '</td>'
                                html += '<td><font color = "red">' + str(reportdata['defect_fixversion'][i]) + '</td>'
                                html += '<td><font color = "red">' + str(reportdata['defect_client_version'][i]) + '</td>'
                                html += '<td><font color = "red">' + str(anycomment) + '</td>'
                        else:
                                html += '<tr>'
                                html += '<td><font color = "#FFA62F"><a href="https://msjira.markitserv.com/browse/' + reportdata['defect_id'][i] + \
                                        '">' + reportdata['defect_id'][i] + '</a></font></td>'
                                html += '<td><font color = "#FFA62F">' + str(reportdata['tests_failed_count_jira'][i]) + '</font></td>'
                                html += '<td><font color = "#FFA62F">' + str(reportdata['defect_program'][i]) + '</font></td>'
                                html += '<td><font color = "#FFA62F">' + str(reportdata['defect_priority'][i]) + '</font></td>'
                                html += '<td><font color = "#FFA62F">' + str(reportdata['defect_fixversion'][i]) + '</font></td>'
                                html += '<td><font color = "#FFA62F">' + str(reportdata['defect_client_version'][i]) + '</font></td>'

        html += '</tr>\n'
        html += '</table><br><br>'
        html += 'Thank you'
        
        html += '</html>'
        return html


def color_code(author_comment,fixversion,reportdata):
        """ This function is provide comment & color code as per fix version of MWDEV """
        current_month = int(time.strftime("%m")) - 1 # minus one, so month starts at 0 (0 to 11)
        current_year = time.strftime("%Y")
        comment = ''
        current_quarter = ''
        
        if fixversion[:1] == 'Q':
                current_quarter = current_month/3 + 1
                current_quarter = 'Q' + str(current_quarter)
                if current_quarter<=fixversion[:2] and  fixversion[3:]==current_year:
                        pass
                elif fixversion[3:]>current_year:
                        pass
                else:
                        comment = "Fix period is in the past"

        elif fixversion.find('release') > 0 :
                split_fixver = fixversion.split(' ')
                if reportdata['release_version']<=split_fixver[0]:
                        pass
                else:
                        comment = 'Defect fix version <= Production version'
        elif fixversion == 'TBD':
                comment = 'Please assign fix-version'
        else:
                pass

        return comment

def execute_platform_report():

        reportdata = {}

        parser = argparse.ArgumentParser()
        parser.add_argument('releaseversion', help='MarkitWire release version i.e. 11.2.1')
        parser.add_argument('rig', help='MarkitWire rig i.e 2')
        args = parser.parse_args()
        
        reportdata['release_version'] = args.releaseversion
        reportdata['rig_version'] = args.rig

        
        file_path = r"N:\Perforce\testing\MarkitWire_QTP\Auto_Python\KeywordTest\reports\auto_execution\Config_NGR.txt"
        impediments = get_impediments(file_path)

        with OracleConnection('QC_MW', 'markitwire_read', 'testteam') as db:
                
                get_startdate_cycle(db,reportdata)

                get_latest_cycle(db,reportdata)

                get_cycle(db,reportdata)

                get_execution_summary(db,reportdata)

                get_mwtestnotescount(db,reportdata)

                get_clientversion(db,reportdata)

        get_jira_data(reportdata)

        get_defect_data(reportdata)


        message = format_email_content(impediments,reportdata)
        subject = (time.strftime("%d/%m/%Y"))+ ' - Cycle Failure Analysis'
        emailmessage.sendemail("paramjeet.singh@markit.com","paramjeet.singh@markit.com",subject,message)

execute_platform_report()
        