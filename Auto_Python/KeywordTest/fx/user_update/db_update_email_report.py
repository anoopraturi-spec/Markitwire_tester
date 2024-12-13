#! /usr/bin/python

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

__author__ = "Chayan Mazumder"
signature = """
               <p><font size="3" color="black">Regards,<br>Preeti<p>
            <font size="2" color="black"><i>This is an auto generated email. Please contact preeti.narag@ihsmarkit.com
            for further information</i></font></p> </body> </html>"""

def compose_email(list_1, list_2, list_3):
    """
     Create the body of the message (HTML version)
     """
    email_body = """<html> <head><style>
        table {
            width:100%;
        }
        table, th, td {
            border: 2px solid black;
            border-collapse: seperated;
        }
        th, td, tr {
            padding: 5px;
             text-align: center;
            font-family: calibri;
            font-size: 16px;
            vertical-align: top
        }
        table#t01 tr:nth-child(even) {
            background-color: #e6e6e6;
        }
        table#t01 tr:nth-child(odd) {
           background-color: #fff;
        }
        table#t01 th {
            background-color: #000066;
            color: white;
        }
        </style></head>
        <body> <basefont face="calibri" size="3" color="Black"> <p>Hi,<br><br>"""

    if list_1 or list_2 or list_3:
        email_body += """FX BA test users updated!</p> <table id="t01">
        <tr>
            <th valign="middle">Service<br><i>(Database)</i></th> <th>Users updated</th> <th>User
            Name</th> </tr>"""

        """
        Creating the body of the email, based on how many dbs have been updated
        """
        if list_1:
            email_body += """
            <tr>
                <td>TST0{0}FXW<br><i>(DB {0})</i></td> <td><font color=#990000><b>{1}</font></td> <td align="left">
                {2}</td> </tr>""".format(1, len(list_1), ', '.join(list_1))

        if list_2:
            email_body += """
            <tr>
                <td>TST0{0}FXW<br><i>(DB {0})</i></td> <td><font color=#990000><b>{1}</font></td> <td align="left">
                {2}</td> </tr>""".format(2, len(list_2), ', '.join(list_2))

        if list_3:
            email_body += """
            <tr>
                <td>TST0{0}FXW<br><i>(DB {0})</i></td> <td><font color=#990000><b>{1}</font></td> <td align="left">
                {2}</td> </tr>""".format(3, len(list_3), ', '.join(list_3))

        email_body += "</table>"
    else:
        email_body += "No update required, in timestamp value for FX BA test users</p>"

    global signature
    email_body += signature
    return email_body


def send_email(from_add, to_add, email_list, email_content, date):
    """
    from_add == my email address
    to_add == recipient's email address
    """
    msg = MIMEMultipart()
    msg['Subject'] = "Status | FX BA test users | {}".format(str(date))
    msg['From'] = from_add
    msg['To'] = to_add

    part = MIMEText(email_content, 'html')
    msg.attach(part)
    # Send the message via local SMTP server.
    mail = smtplib.SMTP('uksmtp.markit.partners')
    mail.sendmail(from_add, email_list, msg.as_string())
    mail.quit()


"""
This will be called when main list is not empty
"""


def prepare_email(list_1, list_2, list_3, s_date):
    body = compose_email(list_1, list_2, list_3)

    to_addr = "MSERV-FXTestTeam@markitserv.com"
    email_to_list = ["MSERV-FXTestTeam@markitserv.com"]
    send_email(from_add="preeti.narang@ihsmarkit.com", to_add=to_addr,  email_list=email_to_list,
               email_content=body, date=s_date)


"""
This will be called when there was an error fetching the list of test users
"""


def prepare_email_readFail(s_date):
    email_body = """<html> <head></head> <body> <basefont face="calibri" size="3" color="red">
     <b>Problem in reading from file!<br><br>Nothing updated!</p></body></html>"""
    to_addr = "MSERV-FXTestTeam@markitserv.com"
    email_to_list = ["MSERV-FXTestTeam@markitserv.com"]

    global signature
    email_body += signature

    send_email(from_add="preeti.narang@ihsmarkit.com", to_add=to_addr, email_list=email_to_list,
               email_content=body, date=s_date)


def prepare_email_error(err, s_date):
    email_body = """<html><body> <font face="calibri" size="3" color="red"><b>ERROR - <br><br>{}</b></p>""" .fomrat(err)

    to_addr = "MSERV-FXTestTeam@markitserv.com"
    email_to_list = ["MSERV-FXTestTeam@markitserv.com"]

    global signature
    email_body += signature
    send_email(from_add="preeti.narang@ihsmarkit.com", to_add=to_addr, email_list=email_to_list,
               email_content=body, date=s_date)
