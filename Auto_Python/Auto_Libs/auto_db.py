import os
import cx_Oracle
from auto_logger import AutoLogger, fnInfo


class DBConnection(object):
    @fnInfo()
    def __init__(self, dbName=os.getenv('SW_UNIT_TEST_DB'), username='mwtest_ro', password='mwtest_ro',
                 useConnection=None):
        self.log = AutoLogger().getAutoLogger()
        self.useConnection = useConnection
        if self.useConnection is not None:
            self.dbConnection = self.useConnection.dbConnection
        else:
            self.log.debug('Setting up new connection to DB')
            self.dbName = dbName
            self.username = username
            self.password = password
            self.dbConnection = self.connect()
        self.cursor = self.dbConnection.cursor()

    def __iter__(self):
        for item in self.cursor:
            yield item

    def __enter__(self):
        return self

    def __exit__(self, ext_type, exc_value, traceback):
        self.cursor.close()
        if isinstance(exc_value, Exception):
            self.rollback()
        else:
            self.commit()
        if self.useConnection is None:
            self.disconnect()

    @fnInfo()
    def connect(self):
        return cx_Oracle.connect('{0}/{1}@{2}'.format(self.username, self.password, self.dbName))

    @fnInfo()
    def disconnect(self):
        self.dbConnection.close()

    @fnInfo()
    def commit(self):
        self.dbConnection.commit()

    @fnInfo()
    def rollback(self):
        self.dbConnection.rollback()

def testDB():
    sql = 'select \'Gateway Migrated\' from all_users where username = \'GTR_LINK_OWNER\''
    try:
        with DBConnection(dbName='TST04MSV', username='SWROBOT', password='SWROBOT') as db:
            db.execute(sql)
            result = db.fetchall()
            print (result)
    except Exception as e:
        print e

if __name__ == "__main__":
    testDB()
