import unittest
import cx_Oracle
from core.oracle import OracleConnection


class TestOracle(unittest.TestCase):
    def test_pl_sql_string_out(self):
        """ Call a script which outputs a string and check the result. """
        with OracleConnection('TST01MSV', 'mwtest_ro', 'mwtest_ro') as db:
            out = db._get_string_var()

            db.execute_pl_sql("""BEGIN
                                    :out := 'Hello World';
                                 END;""",
                              out=out)

            self.assertEqual(out.getvalue(), 'Hello World')

    def test_pl_sql_number_out(self):
        """ Call a script which outputs a number and check the result. """
        with OracleConnection('TST01MSV', 'mwtest_ro', 'mwtest_ro') as db:
            out = db._get_number_var()

            db.execute_pl_sql("""BEGIN
                                    :out := 123;
                                 END;""",
                              out=out)

            self.assertEqual(out.getvalue(), 123)

    def test_execute_query(self):
        """ Get query result against a test table from dual and check validity of the result. """
        with OracleConnection('TST01MSV', 'mwtest_ro', 'mwtest_ro') as db:
            result = db.execute_query("""SELECT 1 as "A", 2 as "B", 3 as "C" from dual
                                         UNION ALL SELECT 4 as "A", 5 as "B", 6 as "C" from dual
                                         UNION ALL SELECT 7 as "A", 8 as "B", 9 as "C" from dual""")

            self.assertEqual(len(result), 3)

            self.assertEqual(len(result[0]), 3)
            self.assertEqual(len(result[1]), 3)
            self.assertEqual(len(result[2]), 3)

            self.assertEqual(result[0]['A'], 1)
            self.assertEqual(result[0]['A'], 1)
            self.assertEqual(result[0]['A'], 1)

            self.assertEqual(result[0]['B'], 2)
            self.assertEqual(result[0]['B'], 2)
            self.assertEqual(result[0]['B'], 2)

            self.assertEqual(result[0]['C'], 3)
            self.assertEqual(result[0]['C'], 3)
            self.assertEqual(result[0]['C'], 3)

    def test_get_single_value_from_db(self):
        """ Get single value against a test table from dual. """
        with OracleConnection('TST01MSV', 'mwtest_ro', 'mwtest_ro') as db:
            result = db.get_single_value_from_db("""SELECT 1 as "A", 2 as "B", 3 as "C" from dual
                                                    UNION ALL SELECT 4 as "A", 5 as "B", 6 as "C" from dual
                                                    UNION ALL SELECT 7 as "A", 8 as "B", 9 as "C" from dual""")

            self.assertEqual(result, 1)

    def test_execute_stored_procedure(self):
        """ Set product permission on unused user in smoke participants to check stored procedures can be run. """
        with OracleConnection('TST01MSV', 'SWROBOT', 'SWROBOT') as db:
            values = ('MWTESTbankDt15', 'Single Currency Interest Rate Swap')

            db.execute_stored_procedure('swref_owner.swrobot.grant_product_to_user', values)

    def test_execute_stored_procedure_error(self):
        """ Set product permission against duff user to check exceptions handled correctly. """
        with OracleConnection('TST01MSV', 'SWROBOT', 'SWROBOT') as db:
            values = ('aaaaaa', 'Single Currency Interest Rate Swap')

            with self.assertRaisesRegexp(cx_Oracle.DatabaseError, 'ORA-20001: The supplied username does not exist.'):
                db.execute_stored_procedure('swref_owner.swrobot.grant_product_to_user', values)

    def test_execute_stored_procedure_with_cursor_argument(self):
        """Get list of user books from MW Sync table by calling 'SPROC with cursor argument'"""

        with OracleConnection('TST04MSV', 'SWROBOT', 'SWROBOT') as db:

            cursor = db.cur.var(cx_Oracle.CURSOR)

            db.execute_stored_procedure('swref_owner.SWROBOT.check_sync_book_for_users', ('MWTESTbankDt15', cursor))

            result = []

            for c in cursor.getvalue():
                username, book = c
                result.append(book)
            self.assertEqual(['TIW_POSITION', 'Book1', 'Book2', 'Book3', 'Book4', 'Book5'], result)

if __name__ == '__main__':
    unittest.main()