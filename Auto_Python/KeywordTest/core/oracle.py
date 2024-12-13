import cx_Oracle
from logs import Logger, logged


class OracleConnection(cx_Oracle.Connection):
    @logged()
    def __init__(self, database, username, password):
        """ Initialise class and connect to the database.

            Additionally create a cursor which will be used for database commands.
        """
        super(OracleConnection, self).__init__(dsn=database, user=username, password=password)

        self.log = Logger().get_logger()

        self.cur = self.cursor()

    @logged()
    def __enter__(self, *args, **kwargs):
        """ Logged version of the __enter__ method for context manager usage. """
        return super(OracleConnection, self).__enter__(*args, **kwargs)

    @logged()
    def __exit__(self, *args, **kwargs):
        """ Logged version of the __exit__ method for context manager usage. """
        super(OracleConnection, self).__exit__(*args, **kwargs)

    @logged()
    def closing_db(self):
        self.log.debug('Closing db connection')
        try:
            self.cur.close()
            self.close()
        except cx_Oracle.InterfaceError as e:
            if 'not open' in e.message:
                self.log.debug('Connection not open')
            else:
                raise e

    @logged()
    def execute_stored_procedure(self, name, *args, **kwargs):
        """ Execute the stored procedure against self.cur cursor. """
        result = self.cur.callproc(name, *args, **kwargs)
        self.cur.execute('commit')
        return result

    @logged()
    def execute_pl_sql(self, statement, *args, **kwargs):
        """ Execute the PL/SQL script. """
        self.log.debug(self.cur.execute(statement, *args, **kwargs))

        self.cur.execute('commit')

    @logged()
    def execute_query(self, sql):
        """ Execute the query and return the result as a list of dictionaries. """
        result = self.cur.execute(sql)

        return self._rows_to_list_of_dictionaries(result)

    @staticmethod
    def _rows_to_list_of_dictionaries(cursor):
        """ Method to convert a cursor result as a list of dictionaries. """
        columns = [i[0] for i in cursor.description]

        return [dict(zip(columns, row)) for row in cursor]

    @logged()
    def get_single_value_from_db(self, sql, *args, **kwargs):
        """ Run the query and return just the first row first column value. """
        cursor = self.cur.execute(sql, *args, **kwargs)
        result = cursor.fetchone()
        if result and len(result) >= 1:
            return result[0]

    @logged()
    def _get_cursor_var(self, *args):
        """ Get a cursor var specified by *args. """
        return self.cur.var(*args)

    @logged()
    def _get_number_var(self):
        """ Get a NUMBER variable. """
        return self._get_cursor_var(cx_Oracle.NUMBER)

    @logged()
    def _get_string_var(self):
        """ Get a STRING variable. """
        return self._get_cursor_var(cx_Oracle.STRING)

    @logged()
    def _get_cursor_variable(self):
        return self._get_cursor_var(cx_Oracle.CURSOR)