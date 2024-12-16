import cx_Oracle

class OracleConnection(cx_Oracle.Connection):

    def __init__(self, database, username, password):
        """ Initialise class and connect to the database.

            Additionally create a cursor which will be used for database commands.
        """
        super(OracleConnection, self).__init__(dsn=database, user=username, password=password)

        self.cur = self.cursor()

    def __enter__(self, *args, **kwargs):
        """ Logged version of the __enter__ method for context manager usage. """
        return super(OracleConnection, self).__enter__(*args, **kwargs)

    def __exit__(self, *args, **kwargs):
        """ Logged version of the __exit__ method for context manager usage. """
        super(OracleConnection, self).__exit__(*args, **kwargs)

    def execute_stored_procedure(self, name, *args, **kwargs):
        """ Execute the stored procedure against self.cur cursor. """
        result = self.cur.callproc(name, *args, **kwargs)
        self.cur.execute('commit')
        return result


def main():

    database = raw_input("Please enter DBName e.g TST04MSV OR Type ALL to run from DB 1 to 11 - ")

    communityprefix = raw_input("Please enter CommunityPrefix e.g TST154 - ")

    if database == 'ALL':
        db_list = ['TST01MSV', 'TST02MSV', 'TST03MSV', 'TST04MSV', 'TST05MSV', 'TST09MSV', 'TST10MSV', 'TST11MSV',
                   'GLD00MSV']
    else:
        db_list = [database]

    for d in db_list:
        print "connecting to {0}".format(d)

        try:
            with OracleConnection(d, 'SWROBOT', 'SWROBOT') as db:

                print "connected to {0}".format(d)

                for sPartyList in ['A', 'B', 'C', 'D', 'E']:

                    bank = communityprefix+'bank'+sPartyList

                    superadmin_values = ('OPSWIRE - DMS Internal', bank+'owintsuadmin1', bank + 'opswireinternalsuperadmin1', 'SuperAdmin')

                    rwadmin_values = ('OPSWIRE - DMS Internal', bank+'owintrwadmin1', bank + 'opswireinternalreadwriteadmin1', 'AdminW')

                    readonly_values = ('OPSWIRE - DMS Internal', bank+'owintradmin1', bank + 'opswireinternalreadadmin1', 'AdminR')

                    try:

                        db.execute_stored_procedure('swref_owner.swcommunity.create_dms_user', superadmin_values)
                        print "Completed - {0}".format(bank+'owintsuadmin1')

                        db.execute_stored_procedure('swref_owner.swcommunity.create_dms_user', rwadmin_values)
                        print "Completed -  {0}".format( bank+'owintrwadmin1')

                        db.execute_stored_procedure('swref_owner.swcommunity.create_dms_user', readonly_values)
                        print "Completed - {0}".format(bank+'owintradmin1')

                    except Exception as e:
                        print "Error: Exception %s" % e

        except Exception as e:
            print "Could not connect to {0}".format(d)

    raw_input("Press ENTER to exit")

if __name__ == '__main__':
    main()





