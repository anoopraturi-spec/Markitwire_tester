import logging
import os
import sys
from socket import gethostname
from time import gmtime, strftime


TESTSTEP_LEVELV_NUM = 60
logging.addLevelName(TESTSTEP_LEVELV_NUM, "STEP")


def logged():
    """ A decorator to output argument details to debug log as well as return value. """

    log = Logger().get_logger()

    def decorator(fn):
        """ A decorator generator function. """
        def run(*args, **kwargs):
            """ Function to run the passed in function fn, logging the inputs and outputs to the log. """
            try:
                args[0].log = Logger().get_logger()
            except (AttributeError, IndexError):
                pass

            disable_logs = os.getenv('AUTOPYTHON_DISABLE_FUNC_LOGGING', 'False').lower()
            if disable_logs != 'true':
                log.debug("begin: {func}({args},{kwargs})".format(func=fn.__name__, args=args, kwargs=kwargs))

            ret = fn(*args, **kwargs)
            if disable_logs != 'true':
                if os.getenv('AUTOPYTHON_DISABLE_FUNC_LOGGING_OUT', 'false').lower() == 'false':
                    log.debug("end: {func} with {ret}".format(func=fn.__name__, ret=ret))

            return ret
        return run
    return decorator


class Logger(object):
    class SingleLogger():
        def __init__(self):
            self.fileCreationTS = strftime("%d-%m-%Y_%H.%M.%S", gmtime())
            self.hostname = gethostname()
            self.logger_actual = logging.getLogger('AutoPython.TestBase')
            self.logger_actual.setLevel(os.environ.get('AUTOPYTHON_LOG_LEVEL', 'DEBUG'))
            self.logger = self.logger_actual
            self.set_logging_adapter()
            self.add_stream_handler()
            self.add_master_debug_log()
            self.xml_index = 0
            setattr(self.logger, 'step', self.step)

        def step(self, message):
            self.logger.log(TESTSTEP_LEVELV_NUM, message)

        def set_logging_format(self):
            """
            Defines the format for all log messages
            """
            self.formatter = logging.Formatter(
                '%(asctime)s.%(msecs).03d|%(cluster)s|%(namespace)s|%(hostname)s|%(levelname)s|%(message)s',
                datefmt='%d-%m-%Y_%H:%M:%S')

        def set_logging_adapter(self):
            """
            overrides the logger to include additional context to msgs
            """
            extra = {
                'hostname': self.hostname,
                'namespace': os.getenv('KUBERNETES_NAMESPACE', '__namespace__'),
                'cluster': os.getenv('AWS_CLUSTER_ID', '__cluster__')
            }
            self.set_logging_format()
            self.logger = logging.LoggerAdapter(self.logger_actual, extra)

        def add_file_handler(self, filename=None, handler=None):
            """ Add a file handler to the logging object
            """
            if os.getenv('AUTOPYTHON_NODEBUGOUT', None):
                return
            if not handler:
                handler = logging.FileHandler(filename)
                handler.setFormatter(self.formatter)
            self.logger_actual.addHandler(handler)
            return handler

        def remove_file_handler(self, handler):
            """ Removes the specified handler from logging object
            """
            self.logger_actual.removeHandler(handler)

        def add_stream_handler(self):
            """ Add a stream handler to the logging object
            """
            if os.getenv('AUTOPYTHON_NOSTDOUT', None):
                return
            _handler = logging.StreamHandler()
            _handler.setFormatter(self.formatter)
            self.logger_actual.addHandler(_handler)
            return _handler

        def get_handlers(self):
            """
            """
            return self.logger_actual.handlers

        def add_master_debug_log(self, handler=None):
            """
            """
            if handler:
                self.add_file_handler(handler=handler)
            else:
                self.log_file = self.get_log_file()
                self.master_file_hndl = self.add_file_handler(filename=self.log_file)

        def remove_master_debug_log(self):
            """
            """
            self.remove_file_handler(self.master_file_hndl)

        def get_log_file(self):
            """ Return configured log file if provided else return default log file path
            """
            if os.getenv('AUTOPYTHON_LOG', None):
                return os.getenv('AUTOPYTHON_LOG')
            else:
                return os.path.join(self.get_log_path(), self.get_log_filename())

        def get_log_filename(self):
            """ Get the log filename based on timestamp and hostname. """
            return r'{timestamp}_{host}_AutoPython.log'.format(timestamp=self.fileCreationTS, host=self.hostname)

        def get_screenshot_filename(self):
            """ Get a screenshot filename based on timestamp and hostname. """
            filename = r'{timestamp}_{host}_Screenshot.png'.format(timestamp=strftime("%d-%m-%Y_%H.%M.%S", gmtime()),
                                                                   host=self.hostname)

            return os.path.join(self.get_log_path(), filename)

        def get_xml_filename(self, text):
            """ Get an XML filename based on timestamp, hostname, some unique text and incremental index """
            filename = r'{timestamp}_{host}_{text}_{i}.xml'.format(timestamp=strftime("%d-%m-%Y_%H.%M.%S", gmtime()),
                                                                   host=self.hostname,
                                                                   text=text,
                                                                   i=self.xml_index)
            self.xml_index += 1

            return os.path.join(self.get_log_path(), filename)

        def get_csv_filename(self, text):
            """ Get a csv filename based on timestamp, hostname and some unique text. """
            filename = r'{timestamp}_{host}_{text}.csv'.format(timestamp=strftime("%d-%m-%Y_%H.%M.%S", gmtime()),
                                                               host=self.hostname,
                                                               text=text)

            return os.path.join(self.get_log_path(), filename)

        def get_date(self):
            """ Date to use in log name. """

            return r'{timestamp}'.format(timestamp=strftime("%d-%m-%Y_%H.%M.%S", gmtime()))

        def get_log_path(self):
            """ Get the path to store log files in.
                If the directory does not exist, create it recursively along with any missing parent directories.
            """
            log_path = os.getenv('QA_DEBUG_LOG_PATH', None)
            if not log_path:
                if os.name == 'nt':
                    home = r'\\markit.partners\DFS\UK\Shared\ukrobot\Testing\Unification\PythonLogs'
                else:
                    home = '/robots/Logs'
                log_path = os.path.join(home,self.hostname,'AutoPythonLogs')

            if not os.path.exists(log_path):
                os.makedirs(log_path)

            return log_path

    instance = None

    def __init__(self):
        if not Logger.instance:
            Logger.instance = Logger.SingleLogger()

    @staticmethod
    def get_logger():
        return Logger.instance.logger


class StreamToLogger(object):
    """ Fake file-like stream object that redirects writes to a logger instance. """
    def __init__(self):
        self.logger = Logger().get_logger()

    def write(self, buf):
        for line in buf.rstrip().splitlines():
            self.logger.log(logging.DEBUG, line.rstrip())

    def flush(self):
        pass


class OutputRedirector():
    """ Context manager to re-direct stdout and stderr to a logger object. """
    def __init__(self):
        self.sl = StreamToLogger()

    def __enter__(self):
        self.stdout_bkup = sys.stdout
        self.stderr_bkup = sys.stderr
        sys.stdout = sys.stderr = self.sl

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            pass
        else:
            print exc_type, exc_val, exc_tb
        sys.stdout = self.stdout_bkup
        sys.stderr = self.stderr_bkup
