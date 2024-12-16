import getpass
import os
import jira_email
from jira.client import JIRA
from sys import argv

username = getpass.getuser()

project_name = argv[1]
epic_name = argv[2]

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
html += "Items in the EPIC \"" + epic_name + "\":<br><br>"
html += "</body>"
html += "<table border=1 CLASS=\"jiratable\">\n"
html += "<tr><th>Key</th><th>Summary</th></tr>\n"


for epic in jira.search_issues('\'Epic Name\' = \'' + epic_name + '\' and project=' + project_name):
    for item in jira.search_issues('\'Epic Link\' = ' + epic.key + ' and project=' + project_name + ' order by key'):
        html += '<tr><td>' + item.key + '</td><td>' + item.fields.summary + '</td></tr>\n'

html += "</table>\n"        
html += "</html>\n"

jira_email.send_email('Information from Jira', html)



































