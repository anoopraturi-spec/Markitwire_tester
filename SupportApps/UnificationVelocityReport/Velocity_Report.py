__author__ = 'joshua.john'

from jira import JIRA
import xlsxwriter
import os


excel_file = "X:\\Unification_Velocity_Report\\Sprint.xlsx"

if os.path.isfile(excel_file):
    os.remove(excel_file)

workbook = xlsxwriter.Workbook(excel_file)
worksheet = workbook.add_worksheet()

def get_original_actual_estimate(issue_value):
    """ get the original and actual estimate """
    try:
        issue = jira.issue(str(issue_value), fields='worklog,timetracking')
        return issue.fields.timetracking.originalEstimate, issue.fields.timetracking.timeSpent
    except Exception as e:
        return 0, 0


#Login to JIRA and execute the Query
jira = JIRA({'server': 'https://jira.markit.com'}, basic_auth=('joshua.john', 'XXXXX'))
issues = jira.search_issues("""Sprint in (openSprints()) AND
                                project = 22832 AND
                                assignee in (stephen.swannell, joshua.john, vaibhav.sagar, Apurv.Gupta,
                                            neeru.sharma, jagat.thapa, Balaji.Krishna, Jaime.Fabregat, Rohan.Mehta)""")

# Write the header in spreadsheet
worksheet.write('A1', 'JIRA')
worksheet.write('B1', 'ORIGINAL ESTIMATE')
worksheet.write('C1', 'LOGGED HOURS')
worksheet.write('D1', 'ASSIGNEE')
worksheet.write('E1', 'STATUS')
worksheet.write('F1', 'ORIGINALESTIMATE_IN_SECONDS')
worksheet.write('G1', 'ACTUALESTIMATE_IN_SECONDS')
worksheet.write('H1', 'ORIGINALESTIMATE_IN_HOURS')
worksheet.write('I1', 'ACTUALESTIMATE_IN_HOURS')

i = 2

#Loop each issue i.e JIRA and get the value out from each JIRA
for issue in issues:

    JIRA_ticket = issue.key
    original, actual = get_original_actual_estimate(issue.key)
    assignee = issue.fields.assignee.name
    status = issue.fields.status.name
    summary = issue.fields.summary


    total_time_estimated = issue.fields.timeoriginalestimate #Estimated #print issue.fields.timeestimate #Remaining
    toatl_time_logged = issue.fields.timespent

    # There are JIRA where the logged and time spent hours field is not enabled. When you try to get the
    # value from those JIRA you will get None
    if total_time_estimated is None:
        total_time_estimated = 0
    if toatl_time_logged is None:
        toatl_time_logged = 0

    #calculate the seconds into hours
    original_time_in_hours = total_time_estimated / 3600
    actual_time_in_hours = toatl_time_logged / 3600

    #Prepare a list and write into excel
    data = [[JIRA_ticket, original, actual, assignee, status, total_time_estimated, toatl_time_logged,
             original_time_in_hours, actual_time_in_hours]]

    print data[0]
    cellvalue = "A{0}".format(i)
    worksheet.write_row(cellvalue, data[0])
    i = i+1
workbook.close()



