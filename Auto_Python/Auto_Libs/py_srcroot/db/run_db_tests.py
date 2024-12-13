import os
import os.path
import sys
import cx_Oracle
from new import instancemethod
from importlib import import_module
from unittest import TestCase, main
from functools import wraps

this_module = __import__(__name__)


def print_dbms_output(cursor):
    status = 0
    any_lines = False
    while status == 0:
        line, status = cursor.callproc('dbms_output.get_line', [' '*32767, 0])
        if status == 0:
            any_lines = True
            print line,
    if any_lines:
        print


def linebreak_after(fun):
    @wraps(fun)
    def wrapper(*args, **kwargs):
        try:
            return fun(*args, **kwargs)
        finally:
            print  # line break after each test output
    return wrapper


def create_test_case(path, name):
    # Create class scaffolding
    class cls(TestCase):
        @staticmethod
        def execute_file(cursor, name):
            with open(name) as f:
                cursor.callproc('dbms_output.enable', [100000000])
                cursor.execute(f.read())
                print_dbms_output(cursor)

        @linebreak_after
        def setUp(self):
            try:
                config = import_module('tests.{}.config'.format(name))
            except ImportError:
                config = None
            db_env_var = 'SW_DB_PYTESTS_{}_DATABASE'.format(name.upper())
            user_env_var = 'SW_DB_PYTESTS_{}_USERNAME'.format(name.upper())
            password_env_var = 'SW_DB_PYTESTS_{}_PASSWORD'.format(name.upper())
            env_db, env_user, env_password = \
                map(os.getenv, [db_env_var, user_env_var, password_env_var])
            assert config or env_db, \
                ("Either tests/{0}/config.py must be created or {1} "
                 "environment variable must be set to run this test.".format(
                    name, db_env_var))

            user = env_user or getattr(config, 'USERNAME', '')
            password = env_password or getattr(config, 'PASSWORD', '')
            db = env_db or config.DATABASE
            self.connection = cx_Oracle.connect(user, password, db)

    cls.__name__ = '{}TestCase'.format(name.capitalize())

    # Collect test functions:
    for cur_path, dirnames, filenames in os.walk(path):
        if 'test.sql' not in filenames: continue
        def closure(cur_path):
            @linebreak_after
            def test(self):
                cursor = self.connection.cursor()
                setup_file = os.path.join(cur_path, 'setup.sql')
                test_file = os.path.join(cur_path, 'test.sql')
                result_file = os.path.join(cur_path, 'result.sql')
                teardown_file = os.path.join(cur_path, 'teardown.sql')
                try:
                    # setup:
                    if os.path.isfile(setup_file):
                        self.execute_file(cursor, setup_file)
                    # test:
                    self.execute_file(cursor, test_file)
                    # result:
                    if os.path.isfile(result_file):
                        self.execute_file(cursor, result_file)
                finally:
                    print_dbms_output(cursor)
                    # teardown:
                    if os.path.isfile(teardown_file):
                        self.execute_file(cursor, teardown_file)
            return test
        test = closure(cur_path)
        test.__name__ = 'test_{}'.format(cur_path[len(path)+1:].replace('/', '__'))
        setattr(cls, test.__name__, instancemethod(test, None, cls))

    setattr(this_module, cls.__name__, cls)


TESTS_DIR = os.path.join(os.path.dirname(__file__), 'tests')


def collect_test_cases():
    # Collect test subdirectories (corresponding to environments)
    for directory in os.listdir(TESTS_DIR):
        cur_path = os.path.join(TESTS_DIR, directory)
        if not os.path.isdir(cur_path):
            continue

        create_test_case(cur_path, directory)


collect_test_cases()


if __name__ == '__main__':
    main()
