#! /usr/bin/python
import smtplib

from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

def send_email(subject, html):
    me = "peter.lockwood@markitserv.com"
    to = "peter.lockwood@markitserv.com"

    msg = MIMEMultipart('alternative')
    
    msg['Subject'] = subject
    msg['From'] = me
    msg['To'] = to
    
    msg.attach(MIMEText(html, 'html'))

    s = smtplib.SMTP('10.43.35.25')
    s.sendmail(me, to, msg.as_string())
    s.quit()