import io
import os
import sys

class Unbuffered(io.TextIOBase):
    def __init__(self, stream):
        self.stream = stream
    def write(self, data):
        self.stream.write("\n" + data)
        self.stream.flush()
    def __getattr__(self, attr):
        return getattr(self.stream, attr)

class RedirectOutput():
    def __init__(self, logFile, mode='a'):
        self.logFile = logFile
        self.createLogDir()
        self.stdout_bkup = sys.stdout
        self.stderr_bkup = sys.stderr
        sys.stdout = sys.stderr = open(self.logFile, mode)

    def restore(self):
        sys.stdout = self.stdout_bkup
        sys.stderr = self.stderr_bkup
        
    def createLogDir(self):
        # Make dir for log output
        logDir = os.path.dirname(self.logFile)
        if not os.path.exists(logDir):
            os.makedirs(logDir)
