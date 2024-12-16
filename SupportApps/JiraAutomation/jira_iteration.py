import os
import getpass
import jira_email
from jira.client import JIRA
from sys import argv

username = getpass.getuser()

project_name = argv[1]

with open(os.path.join(os.environ['USERPROFILE'], 'p.txt'), 'rt') as f:
    password = f.read()

jira = JIRA({'server': 'https://msjira.markitserv.com'}, basic_auth=(username,password))

html = ""
html += "<html>\n"
html += "<STYLE TYPE=\"text/css\">"
html += ".jiratable, .jiratable TD, .jiratable TH\n"
html += "{\n"
html += "font-family:calibri;\n"
html += "font-size:10pt;\n"
html += "}\n"
html += ".jiratable TH\n"
html += "{\n"
html += "background-color: #AAAAAA;\n"
html += "}\n"
html += ".jirabody\n"
html += "{\n"
html += "font-family:calibri;\n"
html += "font-size:11pt;\n"
html += "}\n"
html += "</STYLE>\n"
html += "<body CLASS=\"jirabody\">"
html += "Items in the current sprint for the " + project_name + " project:<br><br>"
html += "</body>"
html += "<table border=1 CLASS=\"jiratable\">\n"
html += "<tr><th>Key</th><th>Summary</th><th>Assignee</th></tr>\n"

for item in jira.search_issues('project=\'' + project_name + '\' and sprint in openSprints() order by key'):
    html += '<tr>\n'
    html += '<td><a href="https://msjira.markitserv.com/browse/' + item.key + '">' + item.key + '</a></td>\n'
    html += '<td>' + str(item.fields.summary.replace(u'\u2013', '-')) + '</td>\n'
    
    if item.fields.assignee is None:
        html += '<td>Unassigned</td>\n'
    else:
        html += '<td>' + str(item.fields.assignee.displayName) + '</td>\n'
    
    html += '</tr>\n'

html += "</table>\n"        
html += "</html>\n"

jira_email.send_email('Items in the current sprint for the ' + project_name + ' project', html)

































