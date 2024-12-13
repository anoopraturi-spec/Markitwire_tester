import logging
import os
import sys
from socket import gethostname
from time import gmtime, strftime


def fnInfo():
    """
    A decorator to output argument details to debug log as well as return value
    """
    log = AutoLogger().getAutoLogger()

    def decorator(fn):
        def run(*args, **kwargs):
            log.debug("calling: {func}({args},{kwargs})".format(func=fn.__name__, args=args, kwargs=kwargs))
            ret = fn(*args, **kwargs)
            log.debug("returning: {func} with {ret}".format(func=fn.__name__, ret=ret))
            return ret
        return run
    return decorator


class AutoLogger(object):
    class __singleAutoLogger():
        def __init__(self):
            self.fileCreationTS = strftime("%d-%m-%Y_%I.%M.%S", gmtime())
            self.hostName = gethostname()
            self.logFile = self.getLogFileName()
            self.logFilePath = self.getLogFilePath()

            self.autoLogger = logging.getLogger('AutoPython.TestBase')
            self.autoLogger.setLevel('DEBUG')
            logFormatter = logging.Formatter('%(asctime)s.%(msecs).03d|%(levelname)-3.3s|%(message)s',
                                             datefmt='%m-%d-%Y_%I:%M:%S')
            fileHandler = logging.FileHandler(self.logFilePath)
            fileHandler.setFormatter(logFormatter)
            self.autoLogger.addHandler(fileHandler)
            #Output to the screen
            consoleHandler = logging.StreamHandler()
            consoleHandler.setFormatter(logFormatter)
            self.autoLogger.addHandler(consoleHandler)

        def getLogFileName(self):
            return r'%s_%s_AutoPython.log' % (self.fileCreationTS, self.hostName)

        def getLogFilePath(self):
            try:
                if os.getenv('AUTOPYTHON_LOG', None):
                    return os.getenv('AUTOPYTHON_LOG')
                self.logPath = r'\\lnp6fas001dv01-cifs2\robots\Logs\{0}\AutoPythonLogs'.format(self.hostName)
                self.touch(os.path.join(self.logPath, self.logFile))
            except:
                self.logPath = r'C:\Logs\{0}\AutoPythonLogs'.format(self.hostName)
                self.touch(os.path.join(self.logPath, self.logFile))
            return os.path.join(self.logPath, self.logFile)

        def touch(fname, times=None):
            pass

    instance = None

    def __init__(self):
        if not AutoLogger.instance:
            AutoLogger.instance = AutoLogger.__singleAutoLogger()

    def getAutoLogger(self):
        return AutoLogger.instance.autoLogger


class StreamToLogger(object):
    """
    Fake file-like stream object that redirects writes to a logger instance.
    """
    def __init__(self):
        self.logger = AutoLogger().getAutoLogger()

    def write(self, buf):
        for line in buf.rstrip().splitlines():
            self.logger.log(logging.DEBUG, line.rstrip())

    def flush(self):
        pass


class OutputRedirector():
    """
    Context manager to re-direct stdout and stderr to a logger object.
    """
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
