import sys
sys.path.append(r'M:\MarkitWire_QTP\Auto_Python\KeywordTest')

import argparse
import datetime
import getpass
import os
import time
from core.oracle import OracleConnection
from jira.client import JIRA
import emailmessage

def get_shortnotice_folder(reportdata,db):
        """This function is to fetch sanity testset/folder in particular cycle"""
        query_shortnotice_folder = """Select DISTINCT(CFOLDER_FULLPATH) As FOLDER
                                FROM V_ALL_CYCLE_TEST_DETAILS
                                WHERE CFOLDER_L2 LIKE '%Release {release_version} Rig {rig_version}~~06. QTP Cycle {cycle_version}%' AND
                                CFOLDER_FULLPATH LIKE '%02 Sanity%' AND
                                CFOLDER_FULLPATH NOT LIKE '%02 Sanity~~Retired%' AND
                                RCYC_NAME LIKE '{release_version} Rig {rig_version} - {client_version} Client'
                                Order by 1""".format(release_version=reportdata['release_version'],rig_version=reportdata['rig_version'], \
                                                     cycle_version=reportdata['cycle_version'], client_version=reportdata['client_version'])
        fetch_data = db.execute_query(query_shortnotice_folder)
        reportdata['current_sn_folders'] = []
        for records in fetch_data:
                split_folders = str(records['FOLDER']).split('~~')
                reportdata['current_sn_folders'].append(split_folders[-2])
        

def get_shortnotices_summary(reportdata,db):
        """This function is to fetch execution summary - Passed, Failed, No Run as per testset in Sanity"""
        folderlist = str(', '.join(['\'%s\'' % (recordss1) for recordss1 in reportdata['current_sn_folders']]))
        query_shortnotice_summary = """Select CFOLDER_FULLPATH AS FOLDER,
                                       TC_STATUS AS TEST_STATUS,
                                       COUNT(*) AS COUNTS
                                       FROM V_ALL_CYCLE_TEST_DETAILS
                                       WHERE CFOLDER_L2 LIKE '%Release {release_version} Rig {rig_version}~~06. QTP Cycle {cycle_version}%' AND
                                       CFOLDER_L3 LIKE '%Trade Data%' AND
                                       RCYC_NAME LIKE '{release_version} Rig {rig_version} - {client_version} Client' AND
                                       CFOLDER_ITEM_NAME IN ({folders}) AND
                                       CFOLDER_ITEM_NAME NOT LIKE 'Retired - Don not run'
                                       GROUP BY CFOLDER_FULLPATH,TC_STATUS
                                       Order by 1""".format(release_version=reportdata['release_version'],rig_version=reportdata['rig_version'], \
                                                         cycle_version=reportdata['cycle_version'], client_version=reportdata['client_version'],  \
                                                         folders = folderlist)

        fetch_data = db.execute_query(query_shortnotice_summary)
        reportdata['shortnotice_folder'] = []
        reportdata['shortnotice_status'] = []
        reportdata['shortnotice_test_count'] = []
        for records in fetch_data:
                split_folders = str(records['FOLDER']).split('~~')
                reportdata['shortnotice_folder'].append(split_folders[-2])
                reportdata['shortnotice_status'].append(records['TEST_STATUS'])
                reportdata['shortnotice_test_count'].append(records['COUNTS'])
                

def get_testnotes_shortnotice(reportdata,db):
        """This function is to fetch stats on testnotes updated for failure tests in Sanity"""       
        reportdata['testnote_shortnotice'] = []
        for i in range(len(reportdata['current_sn_folders'])):
                query_testnotes_shortnotice =  """SELECT COUNT(*) AS COUNTS,
                                                TC_USER_09 AS TESTNOTE
                                                FROM V_ALL_CYCLE_TEST_DETAILS
                                                Where TC_STATUS = 'Failed' AND
                                                CFOLDER_L2 LIKE '%Release {release_version} Rig {rig_version}~~06. QTP Cycle {cycle_version}%' AND
                                                CFOLDER_L3 LIKE '%Trade Data%' AND
                                                RCYC_NAME LIKE '{release_version} Rig {rig_version} - {client_version} Client' AND
                                                CFOLDER_ITEM_NAME = '{folder}' AND
                                                CFOLDER_ITEM_NAME NOT LIKE 'Retired - Don not run'GROUP by TC_USER_09,CFOLDER_ITEM_NAME
                                                ORDER BY 1""".format(release_version=reportdata['release_version'],rig_version=reportdata['rig_version'], \
                                                cycle_version=reportdata['cycle_version'], client_version=reportdata['client_version'],folder=reportdata['current_sn_folders'][i])
                
                fetch_data = db.execute_query(query_testnotes_shortnotice)
                testnote_shortnotice = str(', '.join(['%s = %s' % (str(records['COUNTS']), str(records['TESTNOTE'])) for records in fetch_data]))
                reportdata['testnote_shortnotice'].append(reportdata['current_sn_folders'][i] +'|' + testnote_shortnotice)
                        
                
def get_legacy_folder(reportdata,db):
        """This function is to fetch Legacy testset/folder in particular cycle"""
        query_folder_legacy = """Select distinct(CFOLDER_ITEM_NAME) AS FOLDER
                                FROM V_ALL_CYCLE_TEST_DETAILS
                                WHERE CFOLDER_L2 LIKE '%Inflight Trades%'
                                AND CFOLDER_FULLPATH LIKE '{build_version}'
                                GROUP BY CFOLDER_ITEM_NAME, TC_STATUS
                                Order by 1""".format(build_version='%'+ reportdata['build_version']+'%')
        
        fetch_data = db.execute_query(query_folder_legacy)
        reportdata['all_folder_legacy'] = []
        for records in fetch_data:
                reportdata['all_folder_legacy'].append(records['FOLDER'])


def get_legacy_summary(reportdata,db):
        """This function is to fetch execution summary - Passed, Failed, No Run as per testset in Legacy"""        
        query_legacy_summary = """Select CFOLDER_ITEM_NAME AS FOLDER,
                                TC_STATUS AS STATUS,
                                COUNT(*) AS COUNTS
                                FROM V_ALL_CYCLE_TEST_DETAILS
                                WHERE CFOLDER_L2 LIKE '%Inflight Trades%'
                                AND CFOLDER_FULLPATH LIKE '{build_version}'
                                GROUP BY CFOLDER_ITEM_NAME, TC_STATUS
                                Order by 1""".format(build_version='%'+ reportdata['build_version']+'%')
        fetch_data = db.execute_query(query_legacy_summary)

        reportdata['folder_legacy'] = []
        reportdata['legacy_status'] = []
        reportdata['legacy_test_count'] = []
        for records in fetch_data:
                reportdata['folder_legacy'].append(records['FOLDER'])
                reportdata['legacy_status'].append(records['STATUS'])
                reportdata['legacy_test_count'].append(records['COUNTS'])


def get_testnotes_legacy(reportdata,db):
        """This function is to fetch stats on testnotes updated for failure tests in Legacy"""
        reportdata['testnote_count_legacy'] = []
        for i in range(len(reportdata['all_folder_legacy'])):
                query_testnotes_legacy =  """SELECT TC_USER_09 AS TESTNOTE,
                                          COUNT(*) AS COUNTS
                                          FROM V_ALL_CYCLE_TEST_DETAILS
                                          Where TC_STATUS = 'Failed'
                                          AND CFOLDER_L2 LIKE '%Inflight Trades%'
                                          AND CFOLDER_FULLPATH LIKE '{build_version}'
                                          AND CFOLDER_ITEM_NAME = '{testset}'
                                          GROUP by TC_USER_09
                                          ORDER BY 1""".format(build_version='%'+ reportdata['build_version']+'%',testset=reportdata['all_folder_legacy'][i])                
                fetch_data = db.execute_query(query_testnotes_legacy)
                testnote_legacy = str(', '.join(['%s = %s' % (str(records['COUNTS']), str(records['TESTNOTE'])) for records in fetch_data]))

                reportdata['testnote_count_legacy'].append(reportdata['all_folder_legacy'][i] +'|' + testnote_legacy)
                        
      
def format_email_content(reportdata):
        """This function is to format email content"""
        smoke_dash_board = "https://msjira.markitserv.com/secure/RapidBoard.jspa?rapidView=310"
        regression_dash_board = "https://msjira.markitserv.com/secure/RapidBoard.jspa?rapidView=311"

        html = """\
        <!DOCTYPE html>
        <html>
          <head></head>
          <body>
        Hello,<br><br>

        Execution summary of Short Notice and Legacy tests on Rig {rig_version} is as follow:<br><br>""".format(rig_version = reportdata['rig_version'])

        html += '<b><u>Short Notice: Execution Summary</u></b><br>'
        
        summary_shortnotice = create_execution_grid(reportdata,reportdata['current_sn_folders'], reportdata['shortnotice_folder'], reportdata['shortnotice_test_count'], reportdata['shortnotice_status'], reportdata['testnote_shortnotice'])

        html += summary_shortnotice
        
        html += '<b><u>Legacy: Execution Summary</u></b><br>'
        
        summary_legacy = create_execution_grid(reportdata,reportdata['all_folder_legacy'], reportdata['folder_legacy'], reportdata['legacy_test_count'], reportdata['legacy_status'], reportdata['testnote_count_legacy'])
        
        html += summary_legacy
        
        html += """<b>Notes:</b><br>
        <i>The following boards contain the tickets and results of all short notice & Legacy execution:<br>
        Regression Execution regression board {regression_dash_board}<br>
        Execution Smoke board {smoke_dash_board}</i><br><br>""".format(smoke_dash_board=smoke_dash_board, regression_dash_board=regression_dash_board)

        html += '<br>Thank you'
        html += '</html>'
        return html



def create_execution_grid(reportdata,current_folder,testset_folder,test_counts,test_status,test_notes):
        summary_grid = ''
        summary_grid += '<table border=1>'
        summary_grid += '<tr><th>Testset Name</th><th>Failed</th><th>No Run</th><th>Passed</th><th>TestNotes</th></tr>'

        reportdata['total_fail'] = 0
        reportdata['total_norun'] = 0
        reportdata['total_pass'] = 0
        
        for i in range(len(current_folder)):
                
                summary_grid += '<tr>'
                summary_grid += foldername(reportdata,str(current_folder[i]))

                summary_grid += getvalue_grid(reportdata,current_folder[i],testset_folder,test_counts,test_status,test_notes[i])

        summary_grid += '</tr>'
        summary_grid += '<tr>'
        summary_grid += '<td><b>Total</b></td>'
        summary_grid += '<td><b>'+str(reportdata['total_fail'])+'</b></td>'
        summary_grid += '<td><b>'+str(reportdata['total_norun'])+'</b></td>'
        summary_grid += '<td><b>'+str(reportdata['total_pass'])+'</b></td>'
        summary_grid += '</tr>'
        summary_grid += '</table><br><br>'
        return summary_grid


def getvalue_grid(reportdata,current_folder,testset_folder,test_counts,test_status,test_notes):
        grid_value = ''
        no_pass = 0
        no_fail = 0
        no_norun = 0
        for j in range(len(testset_folder)):
                if current_folder == testset_folder[j]:
                        if test_status[j] == 'Failed':
                                grid_value += '<td>{counts}</td>'.format(counts = test_counts[j])
                                no_fail = 1
                                reportdata['total_fail'] += int(test_counts[j])
                        elif test_status[j] == 'No Run':
                                if no_fail == 0:
                                        grid_value += '<td>0</td>'
                                        grid_value += '<td>{counts}</td>'.format(counts = test_counts[j])
                                        no_norun = 1
                                else:
                                        grid_value += '<td>{counts}</td>'.format(counts = test_counts[j])
                                        no_norun = 1
                                reportdata['total_norun'] += int(test_counts[j])
                        elif test_status[j] == 'Passed':
                                if no_fail == 0 and no_norun == 0:
                                        grid_value += '<td>0</td>'
                                        grid_value += '<td>0</td>'
                                elif no_norun == 0:
                                        grid_value += '<td>0</td>'
                                grid_value += '<td>{counts}</td>'.format(counts = test_counts[j])
                                reportdata['total_pass'] += int(test_counts[j])
        item_type = str(test_notes).split('|')
        grid_value += '<td>{testnote}</td>'.format(testnote=item_type[1].replace(',','<br>'))

        return grid_value


def foldername(reportdata,testset):
        folder_name= ''
        if testset.find('02 Sanity') > -1:
                folder_name = '<td>Sanity</td>'
        elif testset.find(reportdata['cycle_version']) > -1:
                folder_name = '<td>Legacy</td>'
        else:
                folder_name += '<td>' + testset + '</td>'
        return folder_name


def execute_legacy_santiy_report():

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

       
        with OracleConnection('QC_MW', 'markitwire_read', 'testteam') as db:
                get_shortnotice_folder(reportdata,db)

                get_legacy_folder(reportdata,db)

                get_shortnotices_summary(reportdata,db)

                get_testnotes_shortnotice(reportdata,db)

                get_legacy_summary(reportdata,db)
                
                get_testnotes_legacy(reportdata,db)

        message = format_email_content(reportdata)
        subject = 'Automation execution summary on prod candidate build'

        emailmessage.sendemail("paramjeet.singh@markit.com","paramjeet.singh@markit.com",subject,message)

execute_legacy_santiy_report()
        