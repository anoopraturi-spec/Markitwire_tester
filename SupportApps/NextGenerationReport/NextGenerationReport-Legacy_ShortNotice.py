import argparse
import datetime
import cx_Oracle
import getpass
import os
import time
from jira.client import JIRA
import executionreport

def get_shortnotice_folder(reportdata,cursor_alm):
        query_shortnotice_folder = """Select DISTINCT(CFOLDER_FULLPATH)
                                FROM V_ALL_CYCLE_TEST_DETAILS
                                WHERE CFOLDER_L2 LIKE '%Release {release_version} Rig {rig_version}~~06. QTP Cycle {cycle_version}%' AND
                                CFOLDER_FULLPATH LIKE '%02 Sanity%' AND
                                CFOLDER_FULLPATH NOT LIKE '%02 Sanity~~Retired%' AND
                                RCYC_NAME LIKE '{release_version} Rig {rig_version} - {client_version} Client'
                                Order by 1""".format(release_version=reportdata['release_version'],rig_version=reportdata['rig_version'], \
                                                     cycle_version=reportdata['cycle_version'], client_version=reportdata['client_version'])
        
        cursor_alm.execute(query_shortnotice_folder)
        current_sn_folder=cursor_alm.fetchall()
        shortnotice_folders = str("|".join(['%s' % (recordss1[0]) for recordss1 in current_sn_folder]))
        shortnotice_folders = shortnotice_folders.split('|')
        sn_folders = []
        for record in shortnotice_folders:
                split_folders = record.split('~~')
                sn_folders.append(split_folders[-2])
        reportdata['current_sn_folders'] = sn_folders
        

def get_shortnotices_summary(reportdata,cursor_alm):
        # query for start date of cycle 1 on Release. Start date will use in Jira query for # of smoke and short notice reques
        query_shortnotice_summary = """Select CFOLDER_FULLPATH, TC_STATUS, COUNT(*)
                                    FROM V_ALL_CYCLE_TEST_DETAILS
                                    WHERE CFOLDER_L2 LIKE '%Release {release_version} Rig {rig_version}~~06. QTP Cycle {cycle_version}%' AND
                                    CFOLDER_L3 LIKE '%Trade Data%' AND
                                    RCYC_NAME LIKE '{release_version} Rig {rig_version} - {client_version} Client' AND
                                    CFOLDER_ITEM_NAME IN ('02 Sanity', 'NovationEquities', 'NovationsRates', 'Reporting', 'Equity DF') AND
                                    CFOLDER_ITEM_NAME NOT LIKE 'Retired - Don not run'
                                    GROUP BY CFOLDER_FULLPATH,TC_STATUS
                                    Order by 1""".format(release_version=reportdata['release_version'],rig_version=reportdata['rig_version'], \
                                                         cycle_version=reportdata['cycle_version'], client_version=reportdata['client_version'])
        cursor_alm.execute(query_shortnotice_summary)
        short_notice_summary=cursor_alm.fetchall()

        shortnotice_testset = str("|".join(['%s' % (recordss1[0]) for recordss1 in short_notice_summary]))
        testset = shortnotice_testset.split('|')
        folder=[]
        for record in testset:
                split_folder = record.split('~~')
                folder.append(split_folder[-2])

        reportdata['shortnotice_folder'] = folder
        status_all = str("|".join(['%s' % (recordss1[1]) for recordss1 in short_notice_summary]))
        reportdata['shortnotice_status'] = status_all.split('|')
        count_all = str("|".join(['%s' % (recordss1[2]) for recordss1 in short_notice_summary]))
        reportdata['shortnotice_test_count'] = count_all.split('|')


def get_testnotes_shortnotice(reportdata,cursor_alm):
        # Query to fetch testnotes of short notices
        testnotes=[]
        for i in range(len(reportdata['current_sn_folders'])):
                query_testnotes_shortnotice =  """SELECT TC_USER_09 AS TestNOTE,
                                                COUNT(*) AS COUNTOF
                                                FROM V_ALL_CYCLE_TEST_DETAILS
                                                Where TC_STATUS = 'Failed' AND
                                                CFOLDER_L2 LIKE '%Release {release_version} Rig {rig_version}~~06. QTP Cycle {cycle_version}%' AND
                                                CFOLDER_L3 LIKE '%Trade Data%' AND
                                                RCYC_NAME LIKE '{release_version} Rig {rig_version} - {client_version} Client' AND
                                                CFOLDER_ITEM_NAME = '{folder}' AND
                                                CFOLDER_ITEM_NAME NOT LIKE 'Retired - Don not run'GROUP by TC_USER_09,CFOLDER_ITEM_NAME
                                                ORDER BY 1""".format(release_version=reportdata['release_version'],rig_version=reportdata['rig_version'], \
                                                cycle_version=reportdata['cycle_version'], client_version=reportdata['client_version'],folder=reportdata['current_sn_folders'][i])
                
                cursor_alm.execute(query_testnotes_shortnotice)
                all_testnotes_shortnotice = cursor_alm.fetchall()
                all_jira_id_sn = str(', '.join(['%s = %s' % (recordss1[1],recordss1[0]) for recordss1 in all_testnotes_shortnotice]))
                testnotes.append(reportdata['current_sn_folders'][i]+'|'+ all_jira_id_sn)
        reportdata['testnote_shortnotice']=testnotes
                        
                
def get_legacy_folder(reportdata,cursor_alm):
        # Query to fetch folder/Testset in Legacy
        query_folder_legacy = """Select distinct(CFOLDER_ITEM_NAME)
                                FROM V_ALL_CYCLE_TEST_DETAILS
                                WHERE CFOLDER_L2 LIKE '%Inflight Trades%'
                                AND CFOLDER_FULLPATH LIKE '{build_version}'
                                GROUP BY CFOLDER_ITEM_NAME, TC_STATUS
                                Order by 1""".format(build_version='%'+ reportdata['build_version']+'%')
        
        cursor_alm.execute(query_folder_legacy)
        all_folder_legcay = cursor_alm.fetchall()
        folder_legacy = str("|".join(['%s' % (recordss1[0]) for recordss1 in all_folder_legcay]))
        reportdata['all_folder_legacy'] = folder_legacy.split('|')


def get_legacy_summary(reportdata,cursor_alm):
        #query to fetch latest execution date. latest execution date will use in query to fetch latest regression cycle
        query_legacy_summary = """Select CFOLDER_ITEM_NAME, TC_STATUS,COUNT(*)
                                FROM V_ALL_CYCLE_TEST_DETAILS
                                WHERE CFOLDER_L2 LIKE '%Inflight Trades%'
                                AND CFOLDER_FULLPATH LIKE '{build_version}'
                                GROUP BY CFOLDER_ITEM_NAME, TC_STATUS
                                Order by 1""".format(build_version='%'+ reportdata['build_version']+'%')
        cursor_alm.execute(query_legacy_summary)
        legacy_summary = cursor_alm.fetchall()
        testset_leg = str("|".join(['%s' % (recordss1[0]) for recordss1 in legacy_summary]))
        reportdata['folder_legacy'] = testset_leg.split('|')
        status_all = str("|".join(['%s' % (recordss1[1]) for recordss1 in legacy_summary]))
        reportdata['legacy_status'] = status_all.split('|')
        count_all = str("|".join(['%s' % (recordss1[2]) for recordss1 in legacy_summary]))
        reportdata['legacy_test_count'] = count_all.split('|')



def get_testnotes_legacy(reportdata,cursor_alm):
        #query to fetch latest cycle start date
        testnotes = []
        for i in range(len(reportdata['all_folder_legacy'])):
                query_testnotes_legacy =  """SELECT TC_USER_09 AS TestNOTE,
                                          COUNT(*) AS COUNTOF
                                          FROM V_ALL_CYCLE_TEST_DETAILS
                                          Where TC_STATUS = 'Failed'
                                          AND CFOLDER_L2 LIKE '%Inflight Trades%'
                                          AND CFOLDER_FULLPATH LIKE '{build_version}'
                                          AND CFOLDER_ITEM_NAME = '{testset}'
                                          GROUP by TC_USER_09
                                          ORDER BY 1""".format(build_version='%'+ reportdata['build_version']+'%',testset=reportdata['all_folder_legacy'][i])                
                cursor_alm.execute(query_testnotes_legacy)
                all_testnotes_legacy = cursor_alm.fetchall()
                all_jira_id = str(','.join(['%s = %s' % (recordss1[1],recordss1[0]) for recordss1 in all_testnotes_legacy]))
                testnotes.append(reportdata['all_folder_legacy'][i]+'|'+all_jira_id)
        reportdata['testnote_count_legacy'] = testnotes
        


def format_email_content(reportdata):
        smoke_dash_board = "https://msjira.markitserv.com/secure/RapidBoard.jspa?rapidView=310"
        regression_dash_board = "https://msjira.markitserv.com/secure/RapidBoard.jspa?rapidView=311"
        type_jira = ['MWDEV', 'CLR', 'ARGN', 'ASMK', 'FRA', 'ASEF', 'AREG']
        
        html = """\
        <!DOCTYPE html>
        <html>
          <head></head>
          <body>
        Hello,<br><br>

        Execution summary of Short Notice and Legacy tests on Rig {rig_version} is as follow:<br><br>""".format(rig_version = reportdata['rig_version'])

        html += '<b><u>Short Notice: Execution Summary</u></b><br>'
        html += '<table border=1>'
        html += '<tr><th>Testset Name</th><th>Failed</th><th>No Run</th><th>Passed</th><th>TestNotes</th>'
        
        total_pass_sn = 0
        total_fail_sn = 0
        total_norun_sn = 0
        
        for i in range(len(reportdata['current_sn_folders'])):
                
                html += '<tr>'
                html += '<td>' + reportdata['current_sn_folders'][i] + '</td>'
              
                no_pass = 0
                no_fail = 0
                no_norun = 0
                for j in range(len(reportdata['shortnotice_folder'])):
                        if reportdata['current_sn_folders'][i] == reportdata['shortnotice_folder'][j]:
                                if reportdata['shortnotice_status'][j] == 'Failed':
                                        html += '<td>' + reportdata['shortnotice_test_count'][j] + '</td>'
                                        no_fail = 1
                                        total_fail_sn += int(reportdata['shortnotice_test_count'][j])
                                elif reportdata['shortnotice_status'][j] == 'No Run':
                                        if no_fail == 0:
                                                html += '<td>0</td>'
                                                html += '<td>' + reportdata['shortnotice_test_count'][j] + '</td>'
                                                no_norun = 1
                                        else:
                                                html += '<td>' + reportdata['shortnotice_test_count'][j] + '</td>'
                                                no_norun = 1
                                        total_norun_sn += int(reportdata['shortnotice_test_count'][j])
                                elif reportdata['shortnotice_status'][j] == 'Passed':
                                        if no_fail == 0 and no_norun == 0:
                                                html += '<td>0</td>'
                                                html += '<td>0</td>'
                                        elif no_norun == 0:
                                                html += '<td>0</td>'
                                        html += '<td>' + reportdata['shortnotice_test_count'][j] + '</td>'
                                        total_pass_sn += int(reportdata['shortnotice_test_count'][j])

                item_type_sn = str(reportdata['testnote_shortnotice'][i]).split('|')
                html += '<td>{testnote}</td>'.format(testnote=item_type_sn[1].replace(',','<br>'))        

        html += '</tr>'
        html += '<tr>'
        html += '<td><b>Total</b></td>'
        html += '<td><b>'+str(total_fail_sn)+'</b></td>'
        html += '<td><b>'+str(total_norun_sn)+'</b></td>'
        html += '<td><b>'+str(total_pass_sn)+'</b></td>'
        html += '</tr>'
        html += '</table><br><br>'



        html += '<b><u>Legacy: Execution Summary</u></b><br>'
        html += '<table border=1>'
        html += '<tr><th>Testset Name</th><th>Failed</th><th>No Run</th><th>Passed</th><th>TestNotes</th>'

        total_pass_lg = 0
        total_fail_lg = 0
        total_norun_lg = 0
        
        for i in range(len(reportdata['all_folder_legacy'])):
                html += '<tr>'
                html += '<td>' + reportdata['all_folder_legacy'][i] + '</td>'
                
                no_pass = 0
                no_fail = 0
                no_norun = 0
                for j in range(len(reportdata['folder_legacy'])):
                        if reportdata['all_folder_legacy'][i] == reportdata['folder_legacy'][j]:
                                if reportdata['legacy_status'][j] == 'Failed':
                                        html += '<td>' + reportdata['legacy_test_count'][j] + '</td>'
                                        no_fail = 1
                                        total_fail_lg += int(reportdata['legacy_test_count'][j])
                                elif reportdata['legacy_status'][j] == 'No Run':
                                        if no_fail == 0:
                                                html += '<td>0</td>'
                                                html += '<td>' + reportdata['legacy_test_count'][j] + '</td>'
                                                no_norun = 1
                                        else:
                                                html += '<td>' + reportdata['legacy_test_count'][j] + '</td>'
                                                no_norun = 1
                                        total_norun_lg += int(reportdata['legacy_test_count'][j])
                                elif reportdata['legacy_status'][j] == 'Passed':
                                        if no_fail == 0 and no_norun == 0:
                                                html += '<td>0</td>'
                                                html += '<td>0</td>'
                                        elif no_norun == 0:
                                                html += '<td>0</td>'
                                        html += '<td>' + reportdata['legacy_test_count'][j] + '</td>'
                                        total_pass_lg += int(reportdata['legacy_test_count'][j])
                item_type_legacy = str(reportdata['testnote_count_legacy'][i]).split('|')
                html += '<td>{testnote_legacy}</td>'.format(testnote_legacy=item_type_legacy[1].replace(',','<br>'))        
                
        html += '</tr>'
        html += '<td><b>Total</b></td>'
        html += '<td><b>'+str(total_fail_lg)+'</b></td>'
        html += '<td><b>'+str(total_norun_lg)+'</b></td>'
        html += '<td><b>'+str(total_pass_lg)+'</b></td>'
        html += '</table><br><br>'

       
        html += """<b>Notes:</b><br>
        <i>The following boards contain the tickets and results of all short notice & Legacy execution:<br>
        Regression Execution regression board {regression_dash_board}<br>
        Execution Smoke board {smoke_dash_board}</i><br><br>""".format(smoke_dash_board=smoke_dash_board, regression_dash_board=regression_dash_board)

        html += '<br>Thank you'
        html += '</html>'
        return html

def main():

        reportdata = {}
        parser = argparse.ArgumentParser()
        parser.add_argument('release_version', help='MarkitWire release version i.e. 11.2.1')
        parser.add_argument('rig', help='MarkitWire rig i.e 2')
        parser.add_argument('cycle_version', help='MarkitWire cycle version i.e 1')
        parser.add_argument('client_version', help='MarkitWire client version i.e. 11_2')
        parser.add_argument('build_version', help='MarkitWire build version i.e. SW_11_2A_231787')

        args = parser.parse_args()
        
        reportdata['release_version'] = args.release_version
        reportdata['rig_version'] = args.rig
        reportdata['cycle_version'] = args.cycle_version
        reportdata['client_version'] = args.client_version
        reportdata['build_version'] = args.build_version

       
        with executionreport.connection_alm(reportdata) as cursor_alm:
                get_shortnotice_folder(reportdata,cursor_alm)

                get_legacy_folder(reportdata,cursor_alm)

                get_shortnotices_summary(reportdata,cursor_alm)

                get_testnotes_shortnotice(reportdata,cursor_alm)

                get_legacy_summary(reportdata,cursor_alm)
                
                get_testnotes_legacy(reportdata,cursor_alm)

        message = format_email_content(reportdata)
        subject = 'Automation execution summary on prod candidate build'

        executionreport.sendemail("paramjeet.singh@markit.com","paramjeet.singh@markit.com",subject,message)

main()
        