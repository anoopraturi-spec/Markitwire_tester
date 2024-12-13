#! /usr/bin/env python

'''Connect to Oracle database, run database test procedures and
process test results'''

import cx_Oracle
from optparse import OptionParser

def run_test(cursor, name, return_code, report):
    cursor.callproc('tstmain.test_main', (name, return_code, report))
    print 'DB Test ID: %s' % name
    print 'return code: %s' % return_code.getvalue()
    print 'report: %s' % report.getvalue()


if __name__ == '__main__':

    parser = OptionParser(usage='%prog proc1 proc2 ...', description=__doc__)
    parser.add_option('-v', '--verbose', action='store_true', dest='verbose',
                      default=False, help='Show verbose output')
    (options, args) = parser.parse_args()

    # Connect to database
    #connection = cx_Oracle.connect(user='/', dsn='dev_d')
    connection = cx_Oracle.connect(user='OPS$YZHU',
                                   password='welc0m3', dsn='dev_d')

    cursor = connection.cursor()

    return_code = cursor.var(cx_Oracle.STRING)
    report = cursor.var(cx_Oracle.STRING)

    # Run database test procedures
    # e.g. args = ['TST_SUCCESS', 'TST_FAILURE', 'TST_FOOBAR']
    # Return success code, failure code and unknown option respectively
    for name in args:
        try:
            run_test(cursor, name, return_code, report)
        except cx_Oracle.DatabaseError as e:
            print 'Database Error: test ID: %s\n%s' % (name, e)
        except Exception as e:
            print 'Error: test ID: %s\n%s' % (name, e)

    connection.close()
