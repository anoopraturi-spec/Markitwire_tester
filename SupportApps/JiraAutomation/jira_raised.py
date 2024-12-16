import getpass
import os
import jira_email
from jira.client import JIRA
from sys import argv

username = getpass.getuser()

with open(os.path.join(os.environ['USERPROFILE'], 'p.txt'), 'rt') as f:
    password = f.read()

fixVersion = environment = argv[1]

jira = JIRA({'server': 'https://msjira.markitserv.com'}, basic_auth=(username,password))

reporters = ["akhil.gupta","alan.caddy","apurv.gupta","John.Christopher","may.wong","paramjeet.singh","peter.lockwood","rachel.beth","stephen.swannell","suraj.murari","vaibhav.sagar","rohan.mehta"]

reporters_string = ', '.join('"{0}"'.format(w) for w in reporters)

search_string = 'reporter in (' + reporters_string + ') AND affectedVersion = "' + fixVersion + '" AND project = MWDEV'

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
html += ".jiraopen TD\n"
html += "{\n"
html += "background-color: #FFAAAA;\n"
html += "}\n"
html += ".jiraclosed TD\n"
html += "{\n"
html += "background-color: #AAFFAA;\n"
html += "}\n"
html += "</STYLE>\n"
html += "<body CLASS=\"jirabody\">"
html += "MarkitWire defects raised by the automation team in " + fixVersion + ":<br><br>"
html += "</body>"
html += "<table border=1 CLASS=\"jiratable\">\n"
html += "<tr><th>Key</th><th>Summary</th><th>Reporter</th><th>Priority</th><th>Status</th></tr>\n"

for issue in jira.search_issues(search_string):
    
    if issue.fields.status.name == 'Closed':
        html += '<tr class=\"jiraclosed\">'
    else:
        html += '<tr class=\"jiraopen\">'
        
    html += '<td><a href="https://msjira.markitserv.com/browse/' + issue.key + '">' + issue.key + '</a></td>'
    html += '<td>' + issue.fields.summary + '</td><td>' + issue.fields.reporter.displayName + '</td>'
    html += '<td>' + issue.fields.priority.name + '</td><td>' + issue.fields.status.name + '</td>'
    html += '</tr>\n'
    
html += "</table>\n"        
html += "</html>\n"

jira_email.send_email('MarkitWire defects raised by the automation team', html)






























