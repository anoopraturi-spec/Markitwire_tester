import cx_Oracle
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from contextlib import contextmanager


@contextmanager
def connection_alm(dict_nextgen):
        # setup connection with ALM to fetch data from ALM
        # Setup cursor_alm
        try:
                dsn_tns_alm = cx_Oracle.makedsn('lon2infpdorc001a-vip', 1521, 'hpqcpd1')
                db_alm = cx_Oracle.connect('markitwire_read','testteam', dsn_tns_alm)
                cursor_alm = db_alm.cursor()
                out_parameter = cursor_alm.var(cx_Oracle.STRING)
                yield cursor_alm
        except Exception as e:
                print e.message                
        finally:
                cursor_alm.close()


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
