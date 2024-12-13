import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from contextlib import contextmanager

def sendemail(sender,receiver,subject,message):
        
        # send email
        me = sender
        to = receiver
        # Create message container - the correct MIME type is multipart/alternative.
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = me
        msg['To'] = to
        # Record the MIME types
        message = MIMEText(message, 'html')
        msg.attach(message)
        s = smtplib.SMTP('uksmtp.markit.partners')
        s.sendmail(me, to, msg.as_string())
