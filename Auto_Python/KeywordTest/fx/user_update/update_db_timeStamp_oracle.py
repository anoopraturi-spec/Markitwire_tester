#!/usr/bin/python

"""
This script will extract information from db and test if the user's last modified timestamp needs to be updated.
This is done, to prevent the user's password from expiring, and automated test failing.
Also an email will be sent, with an update to FX DL
"""
from datetime import datetime, timedelta
from db_update_email_report import *
import cx_Oracle

__author__ = "Chayan Mazumder"
__credits__ = ["Rohan Mehta", "Vaibhav Sagar", "Dave Allan"]

fx_user_list = []
current_datetime = datetime.now()
connection_success_list = []


class DbConnection:
    def __init__(self, db_user, user_pass, service):
        conn_str = ("%s/%s@%s" % (db_user, user_pass, service))
        try:
            self.db = cx_Oracle.connect(conn_str)
        except Exception as err:
            self.db = None
            connection_success_list.append(service + " : " + err.message.message)
        if self.db:
            self.cursor = self.db.cursor()
            self.to_be_updated_user_list = []
            connection_success_list.append('yes')

    def __del__(self):
        class_name = self.__class__.__name__
        print "\n<-- %s destroyed --> " % class_name

    '''Test if user needs to be updated by comparing last modified timestamp with today's date'''

    def test_lastmodified_timestamp(self):
        today = current_datetime.strftime('%d-%m-%y')
        sql = """SELECT principalname, lastupdateddatetime
        FROM AUTH_PRINCIPAL_ENTITY WHERE LASTUPDATEDDATETIME < to_date('{0}', 'dd-mm-yy')""".format(today)
        sql = str(sql)
        try:
            self.cursor.execute(sql)
            result = self.cursor.fetchall()  # Fetch the rows in a list of lists.
            for row in result:
                lastupdate_timeStamp = row[1].strftime('%d-%m-%y %I:%M:%S.%f000 %p')
                pname = str(row[0])
                timestmp = datetime.strptime(lastupdate_timeStamp, '%d-%m-%y %I:%M:%S.%f000 %p')
                # if timestmp < (current_datetime + timedelta(days=45)) and pname not in fx_user_list:
                # Need to update only if timestamp older than 45 days.
                if timestmp < current_datetime and pname not in fx_user_list:
                    try:
                        self.to_be_updated_user_list.append(pname)
                    except:
                        print "Value Error"
        except:
            print "Error: unable to fetch data"

        if self.to_be_updated_user_list:
            self.commit_to_db()

    '''Func to commit to db the new and update last modified timeStamp ofr a user'''

    def commit_to_db(self):
        sql = """UPDATE AUTH_PRINCIPAL_ENTITY
                    SET REQUIREPASSWORDRESET = '0', LASTUPDATEDDATETIME = TO_TIMESTAMP(TO_CHAR(ADD_MONTHS(systimestamp,3),
                    'DDMMYYHH12:MI:SS'), 'DDMMYYHH12:MI:SS')
                    WHERE PRINCIPALNAME in ({0})""".format(str(self.to_be_updated_user_list)[1:-1])
        sql = str(sql)
        try:
            self.cursor.execute(sql)
            self.db.commit()
        except Exception as e:
            self.db.rollback()  # Rollback in case there is any error
            print e


'''To get the list of automation users'''


def get_auto_mservid_list():
    try:
        f = open('/Exception_list_FXUser.txt', 'r')
        test_txt = f.read().split('\n')
        for item in test_txt:
            if item not in fx_user_list and item != '':
                fx_user_list.append(item)
        return True
    except IOError:
        return False


if __name__ == "__main__":
    if get_auto_mservid_list() and fx_user_list:
        try:
            dbWork1 = DbConnection('fxadmin_owner', 'utOhHB0MB1', 'TST01FXW')
            if dbWork1: dbWork1.test_lastmodified_timestamp()

            dbWork2 = DbConnection('fxadmin_owner', 'utOhHB0MB1', 'TST02FXW')
            if dbWork2: dbWork2.test_lastmodified_timestamp()

            dbWork3 = DbConnection('fxadmin_owner', 'dTazxlsdO0cg4nx4pF35', 'TST03FXW')
            dbWork3.test_lastmodified_timestamp()

        except Exception as err:
            for x in connection_success_list:
                if x != 'yes':
                    prepare_email_error(err=x, s_date=current_datetime.strftime('%d-%b-%Y'))
            print err

        finally:
            if (dbWork1 and dbWork2 and dbWork3):
                prepare_email(list_1=dbWork1.to_be_updated_user_list, list_2=dbWork2.to_be_updated_user_list,
                              list_3=dbWork3.to_be_updated_user_list, s_date=current_datetime.strftime('%d-%b-%Y'))
                dbWork1.db.close()
                dbWork2.db.close()
                dbWork3.db.close()
    else:
        prepare_email_read_fail(s_date=current_datetime.strftime('%d-%b-%Y'))

    print "done"
