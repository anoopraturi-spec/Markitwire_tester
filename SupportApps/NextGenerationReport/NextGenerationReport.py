import argparse
import datetime
import cx_Oracle
import getpass
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from jira.client import JIRA
import time
from contextlib import contextmanager


def get_impediments(file_path):
        # Read Config file for List of Impediments
        with open (file_path, 'rt') as f:
                return f.read()


@contextmanager
def connection_alm(reportdata):
        # setup connection with ALM to fetch data from ALM
        # Setup cursor_alm
        try:
                dsn_tns_alm = cx_Oracle.makedsn('lon2infpdorc001a-vip', 1521, 'hpqcpd1')
                db_alm = cx_Oracle.connect('markitwire_read','testteam', dsn_tns_alm)
                cursor_alm = db_alm.cursor()
                out_parameter = cursor_alm.var(cx_Oracle.STRING)
                yield cursor_alm
        except Exception as e:
                print e.message                
        finally:
                db_alm.close()


def format_date(raw_date):
        # Format start date to YYYY-MMM-DD to use in jira query
        format_date = str(raw_date)
        format_date = format_date.replace('(datetime.datetime(','')
        format_date = format_date.replace('),)','')
        format_date = format_date.replace(' ','')
        return format_date



def get_startdate_cycle(cursor_alm,reportdata):
        # query for start date of cycle 1 on Release. Start date will use in Jira query for # of smoke and short notice reques
        query_startdate_cycle1 = """(Select MIN(TC_EXEC_DATE)
                                FROM V_ALL_CYCLE_TEST_DETAILS
                                WHERE CFOLDER_L2 LIKE '%Release {release_version} Rig {rig_version}%'
                                AND CFOLDER_L3 NOT LIKE '%00. Smoke%')""".format(release_version=reportdata['release_version'], \
                                rig_version=reportdata['rig_version'])

        
        cursor_alm.execute(query_startdate_cycle1)
        start_date_cycle= cursor_alm.fetchall()
        # Format start date to YYYY-MMM-DD to use in jira query
        start_date_cycle = format_date(start_date_cycle[0])
        
        reportdata['start_date_cycle'] = datetime.datetime.strptime(start_date_cycle, '%Y,%m,%d,%H,%M').strftime('%Y-%m-%d')


def get_latest_cycle(cursor_alm,reportdata):
        #query to fetch latest execution date. latest execution date will use in query to fetch latest regression cycle 
        query_latest_exedate = """(Select MAX(TC_EXEC_DATE)
                                FROM V_ALL_CYCLE_TEST_DETAILS
                                WHERE CFOLDER_L2 LIKE '%Release {release_version} Rig {rig_version}%'
                                AND CFOLDER_L3 NOT LIKE '%00. Smoke%')""".format(release_version=reportdata['release_version'],  \
                                rig_version=reportdata['rig_version'])

        cursor_alm.execute(query_latest_exedate)
        latest_date = cursor_alm.fetchall()

        latest_date = format_date(latest_date[0])
        reportdata['latest_date'] = datetime.datetime.strptime(latest_date, '%Y,%m,%d,%H,%M').strftime("%d-%b-%y")

        # query to fetch the latest latest cycle using latest execution date
        query_latest_cycle = """SELECT MAX(CFOLDER_L2) FROM V_ALL_CYCLE_TEST_DETAILS WHERE
                                TC_EXEC_DATE >= '{latest_date}'
                                AND CFOLDER_L2 LIKE '%Release {release_version} Rig {rig_version}%'
                                AND CFOLDER_L3 NOT LIKE '%00. Smoke%'""".format(latest_date=reportdata['latest_date'], \
                                release_version=reportdata['release_version'],rig_version=reportdata['rig_version'])


        cursor_alm.execute(query_latest_cycle)
        release_latest_cycle = cursor_alm.fetchall()
        reportdata['latest_cycle'] = str("|".join(['%s' % (latestcycle[0]) for latestcycle in release_latest_cycle]))
        
        

def get_start_end_date_latestcycle(cursor_alm,reportdata):
        #query to fetch latest cycle start date
        query_latest_cycle_startdate =  """(Select MIN(TC_EXEC_DATE)
                                            FROM V_ALL_CYCLE_TEST_DETAILS
                                            WHERE CFOLDER_L2 = '{latest_cycle}'
                                            AND CFOLDER_L3 NOT LIKE '%00. Smoke%')""".format(latest_cycle=reportdata['latest_cycle'])

        cursor_alm.execute(query_latest_cycle_startdate)
        latest_cycle_startdate = cursor_alm.fetchall()

        latest_cycle_startdate = format_date(latest_cycle_startdate[0])

        
        reportdata['latest_cycle_startdate'] = datetime.datetime.strptime(latest_cycle_startdate, '%Y,%m,%d,%H,%M').strftime("%d-%b-%y")

        # calculate tentative end date by add 8 days to execution start date of latest cycle
        latest_tentative_enddate = datetime.timedelta(days=8) + datetime.datetime.strptime(latest_cycle_startdate, '%Y,%m,%d,%H,%M')

        reportdata['latest_tentative_enddate']=datetime.datetime.strptime(str(latest_tentative_enddate), '%Y-%m-%d %H:%M:%S').strftime('%d-%b-%y')
        


def get_cycle(cursor_alm,reportdata):
        # QUERY for distinct regression cycles
        query_cycle = """(Select distinct(CFOLDER_L2) FROM V_ALL_CYCLE_TEST_DETAILS
                Where CFOLDER_L2 LIKE '%Release {release_version} Rig {rig_version}%'
                AND CFOLDER_L2 NOT LIKE '%ToBeDeleted%'
                AND CFOLDER_L3 NOT LIKE '%00. Smoke%')
                ORDER BY 1""".format(release_version=reportdata['release_version'],rig_version=reportdata['rig_version'])

        cursor_alm.execute(query_cycle)
        release_cycle = cursor_alm.fetchall()
        release_cycles = str("|".join(['%s' % (cycle[0]) for cycle in release_cycle]))
        reportdata['report_cycle'] = release_cycles.split('|')
        release_cycles = release_cycles.replace('~~', ' ')
        test_cycle = release_cycles.split('|')


        

def get_execution_summary(cursor_alm,reportdata):
        
        # QUERY for execution summary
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
                cursor_alm.execute(query_execution_stats)
                records.append(cursor_alm.fetchall())

        cycle_summary = []
        test_total_release = 0
        for j in range(len(records)):
                test_execute = 0
                test_total = 0
                for k in range(len(records[j])):
                        if records[j][k][1] == 'Failed':
                                test_execute += records[j][k][2]
                                test_total += records[j][k][2]
                                test_total_release += records[j][k][2]
                                test_failed = records[j][k][2]
                        if records[j][k][1] == 'Passed':
                                test_execute += records[j][k][2]
                                test_total += records[j][k][2]
                                test_total_release += records[j][k][2]
                                test_passed = records[j][k][2]
                        if records[j][k][1] == 'No Run':
                                test_total += records[j][k][2]
                                test_norun = records[j][k][2]
                cycle_summary.append('{cycle} = {total} [Passed = {passed}%, Failed = {failed}%, No Run = {norun}% ]'.format(cycle = records[j][k][0], \
                                total = test_execute,passed=(test_passed*100)/test_total,failed=(test_failed*100)/test_total,norun=(test_norun*100)/test_total))
        reportdata['execution_summary'] = cycle_summary
        reportdata['total_test_executed_release'] = test_total_release


def get_mwtestnotescount(cursor_alm,reportdata):
        #Query to find MWDEV and count of testnotes
        query_testnotes = """(SELECT TC_USER_09 AS TestNOTE,
                                COUNT(*) AS COUNTOF
                                FROM V_ALL_CYCLE_TEST_DETAILS
                                Where TC_STATUS = 'Failed'
                                AND TC_USER_09 LIKE '%MWDEV%'
                                AND TC_USER_09 NOT LIKE '%/%'
                                AND CFOLDER_L2 LIKE '%Release {release_version} Rig {rig_version}%' 
                                AND CFOLDER_L3 NOT LIKE '%00. Smoke%' 
                                GROUP by TC_USER_09)
                                ORDER BY 1""".format(release_version=reportdata['release_version'],rig_version=reportdata['rig_version'])

        cursor_alm.execute(query_testnotes)

        testnotes_count = cursor_alm.fetchall()

        jira_id_string = str("|".join(['"%s"' % (jira_id[0]) for jira_id in testnotes_count]))

        jira_ids = jira_id_string.split('|')

        reportdata['jira_ids'] = jira_ids

        tests_failed_count = str("|".join(['%s' % (jira_id[1]) for jira_id in testnotes_count]))

        tests_failed_count_jira = tests_failed_count.split("|")

        reportdata['tests_failed_count_jira'] = tests_failed_count_jira


def get_clientversion(cursor_alm,reportdata):
        # to find client version affected due to MWDEV
        defect_client_version =[]
        client_found=""
        for jira_id in reportdata['jira_ids']:
                
                query_client = """(SELECT Distinct(RCYC_NAME) AS Client
                                FROM V_ALL_CYCLE_TEST_DETAILS
                                Where TC_STATUS = 'Failed'
                                AND TC_USER_09 = {MWDEV_id} 
                                AND CFOLDER_L2 LIKE '%Release {release_version} Rig {rig_version}%' 
                                AND CFOLDER_L3 NOT LIKE '%00. Smoke%')
                                ORDER BY 1""".format(MWDEV_id=jira_id.replace('"','\''),rig_version=reportdata['rig_version'],  \
                                release_version=reportdata['release_version'])

                cursor_alm.execute(query_client)
                client_version = cursor_alm.fetchall()

                str_client_version = str(",".join(['"%s"' % (client_ver[0]) for client_ver in client_version]))

                if str_client_version.find("10_0")>0:
                    client_found += "10_0, "
                if str_client_version.find("10_2")>0:
                    client_found += "10_2, "
                if str_client_version.find("11_0")>0:
                    client_found += "11_0, "
                if str_client_version.find("11_2")>0:
                    client_found += "11_2 "

                defect_client_version.append(client_found)
                client_found=""

        reportdata['defect_client_version'] = defect_client_version

def get_jira_data(reportdata):
        #setup connection with Jira to fetch Defects Count, Smoke Execution count, Short Notice count etc

        username = getpass.getuser()

        with open(os.path.join(os.environ['USERPROFILE'], 'p.txt'), 'rt') as f:
                password = f.read()

        
        reportdata['jira'] = JIRA({'server': 'https://msjira.markitserv.com'}, basic_auth=(username,password))

        reporters = ["akhil.gupta","alan.caddy","apurv.gupta","jeong.lee","john.christopher","may.wong","paramjeet.singh","peter.lockwood", \
                     "rachel.beth","stephen.swannell","suraj.murari","vaibhav.sagar","rohan.mehta","durga.nunna","apoorv.parmar"]

        reporters_string = ', '.join('"{0}"'.format(w) for w in reporters)

        #Defect raised for MW
        search_string_MW = 'reporter in ({reporters}) AND created >= {date} AND project = MWDEV'.format(reporters = reporters_string,date=reportdata['start_date_cycle'])
        print search_string_MW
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
        # for defect summary - fetching Jira ID, Status, Priority, Programme, Fix Version
        defect_id=[]
        defect_status=[]
        defect_program=[]
        defect_priority=[]
        defect_fixversion=[]
        defect_status=[]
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
                
      

def sendemail(sender,receiver,message):
        
        # send email

        me = sender
        to = receiver

        # Create message container - the correct MIME type is multipart/alternative.
        msg = MIMEMultipart('alternative')
        msg['Subject'] = (time.strftime("%d/%m/%Y"))+ ' - Cycle Failure Analysis'
        msg['From'] = me
        msg['To'] = to


        # Record the MIME types
        message = MIMEText(message, 'html')

        msg.attach(message)

        s = smtplib.SMTP('uksmtp.markit.partners')

        s.sendmail(me, to, msg.as_string())


def format_email_content(impediments,reportdata):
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
        triage_name = ['Jacques Wucherpfennig', 'Ian Gatenby', 'Ujjwal Lahiri']
        current_month = time.strftime("%b")
        current_year = time.strftime("%Y")
        comment = ''
        current_quarter = ''
        print fixversion
        if fixversion[:1] == 'Q':
                if any (months in current_month for months in ['Jan', 'Feb', 'Mar']):
                        current_quarter = 'Q1'
                elif any (months in current_month for months in ['Apr', 'May', 'Jun']):
                        current_quarter = 'Q2'
                elif any (months in current_month for months in ['Jul', 'Aug', 'Sep']):
                        current_quarter = 'Q3'
                elif any (months in current_month for months in ['Oct', 'Nov', 'Dec']):
                        current_quarter = 'Q4'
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
                        comment = 'Defect fix version is older than Prod version'
        elif fixversion == 'TBD':
                comment = 'Please assign fix-version'
        else:
                pass

        return comment

def main():

        reportdata = {}

        parser = argparse.ArgumentParser()
        parser.add_argument('releaseversion', help='MarkitWire release version i.e. 11.2.1')
        parser.add_argument('rig', help='MarkitWire rig i.e 2')
        args = parser.parse_args()
        
        reportdata['release_version'] = args.releaseversion
        reportdata['rig_version'] = args.rig

        
        file_path = r"n:\perforce\testing\MarkitWire_QTP\SupportApps\NextGenerationReport\Config_NGR.txt"
        impediments = get_impediments(file_path)

        with connection_alm(reportdata) as cursor_alm:
                
                get_startdate_cycle(cursor_alm,reportdata)

                get_latest_cycle(cursor_alm,reportdata)

                get_start_end_date_latestcycle(cursor_alm,reportdata)

                get_cycle(cursor_alm,reportdata)

                get_execution_summary(cursor_alm,reportdata)

                get_mwtestnotescount(cursor_alm,reportdata)

                get_clientversion(cursor_alm,reportdata)

        get_jira_data(reportdata)

        get_defect_data(reportdata)


        message = format_email_content(impediments,reportdata)

        sendemail("paramjeet.singh@markit.com","paramjeet.singh@markit.com",message)

main()
        