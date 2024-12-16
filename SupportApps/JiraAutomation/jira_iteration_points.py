import os
import getpass
from jira.client import GreenHopper
from sys import argv
import webbrowser

username = getpass.getuser()

project_name = argv[1]

with open(os.path.join(os.environ['USERPROFILE'], 'p.txt'), 'rt') as f:
    password = f.read()

options = {'server': 'https://jira.markit.com'}

# Build a version of the GreenHopper class with a new method to get all the information in the Backlog
class GreenHopper2(GreenHopper):
    def backlog(self, id):
        return self._get_json('xboard/plan/backlog/data.json?rapidViewId=%s' % id, base=self.GREENHOPPER_BASE_URL)

gh = GreenHopper2(options, basic_auth=(username, password))

html = """
<html>\n
<STYLE TYPE="text/css">
.jiratable, .jiratable TD, .jiratable TH\n
{\n
font-family:calibri;\n
font-size:10pt;\n
}\n
.jiratable TH\n
{\n
background-color: #AAAAAA;\n
}\n
.jirabody\n
{\n
font-family:calibri;\n
font-size:11pt;\n
}\n
</STYLE>\n
<body CLASS="jirabody">
"""

def is_integer(s):
    try:
        int(s)
        return True
    except TypeError, ValueError:
        return False

# Build a dictionary of lists of all the items in the backlog
# Only outputs the points for tickets which have been assigned
unplanned_sprints = {}
issues = {}

def utf8_encoding(input_):
    if isinstance(input_, unicode):
        input_ = input_.encode('utf-8')
    return input_

def getIssueKey(issue):
    if 'key' in issue:
        return issue['key']
    return '&nbsp'

def getIssueSummary(issue):
    if 'summary' in issue:
        return utf8_encoding(issue['summary'])
    return '&nbsp'

def getStoryPoints(issue):
    if 'estimateStatistic' in issue and 'statFieldValue' in issue['estimateStatistic'] and 'value' in issue['estimateStatistic']['statFieldValue']:
        return int(issue['estimateStatistic']['statFieldValue']['value'])
    return 0

def getAssignee(issue):
    assignee = 'Unassigned'
    if 'assigneeName' in issue and issue['assigneeName']:
        assignee = issue['assigneeName']
    return assignee

def getIssueStatus(issue):
    if 'status' in issue and 'name' in issue['status']:
        return issue['status']['name']
    return '&nbsp'

def addStoryPointsForAssignee(points_by_user, issue):
    assignee = getAssignee(issue)
    storyPoints = getStoryPoints(issue)
    if assignee not in points_by_user:
        points_by_user[assignee] = 0
    points_by_user[assignee] += storyPoints

def prepareIssueInfo(issues):
    issuesInfo = {}
    for aIssue in issues:
        issuesInfo[aIssue['id']] = aIssue
    return issuesInfo

for b in gh.boards():
    if b.name == project_name:
        backlog = gh.backlog(b.id)
        
        issues = prepareIssueInfo(backlog['issues'])
        sprints = backlog['sprints']
        for sprint in sprints:
            points_by_user = {}
            html += """
                <br>Items in <b>{sprint_name}</b> for <b>{project_name}</b> project:<br><br>
                <table border=1 CLASS="jiratable">\n
                <tr><th>Key</th><th>Status</th><th>Summary</th><th>Assignee</th><th>Points</th></tr>\n
                """.format(sprint_name=sprint['name'], project_name=project_name)
            for issueId in sprint['issuesIds']:
                issueInfo = issues[issueId]
                html += """
                <tr>\n
                <td><a href="https://jira.markit.com/browse/{key}">{key}</a></td>\n
                <td>{status}</td>\n
                <td>{summary}</td>\n
                <td>{assignee}</td>\n
                <td>{storyPoint}</td>\n
                </tr>\n
                """.format(key=getIssueKey(issueInfo),
                           status=getIssueStatus(issueInfo),
                           summary=getIssueSummary(issueInfo),
                           assignee=getAssignee(issueInfo),
                           storyPoint=getStoryPoints(issueInfo))
                addStoryPointsForAssignee(points_by_user, issueInfo)
            html += "</table><br>\n"

            # Build the summary of the number of points per user
            for user in points_by_user:
                html += '{assignee} has {points} points<br>\n'.format(assignee=user, points=points_by_user[user])
                    
html += "</body>"
html += "</html>\n"

filename = "C:\\temp\\output.html"
with open(filename, "w") as f:
    f.write(html)

# Open the output in a web browser
url = "file://" + filename.replace("\\", "/")

webbrowser.open(url, new=2)

#jira_email.send_email('Items in planned sprints for the ' + project_name + ' project', html)

































