import os
import sys
import inspect

# This includes the parent directory so we can import core.logs
current = os.path.dirname(os.path.abspath(inspect.getfile(inspect.currentframe())))
parent = os.path.dirname(current)
sys.path.insert(0, parent)

import zmq
import time
import paramiko
from socket import gethostname
from time import strftime, gmtime
from core.logs import Logger

timestamp = strftime("%d-%m-%Y_%I.%M.%S", gmtime())
log_path = r'\\lnp6fas001dv01-cifs2\robots\Logs\{0}\RigStatus'.format(gethostname())
log_filename = r'{timestamp}_{host}_RigStatus_Server.log'.format(timestamp=timestamp, host=gethostname())
os.environ['AUTOPYTHON_LOG'] = os.path.join(log_path, log_filename)

log = Logger().get_logger()


class SSHConnection(object):
    def __init__(self, host, username, password):
        self.host = host
        self.username = username
        self.password = password
        self.client = paramiko.SSHClient()
        self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        self.client.connect(self.host, username=self.username, password=self.password)

    def execute_command(self, command):
        stdin, stdout, stderr = self.client.exec_command(command)
        stdin.write(self.password + "\n")
        stdin.flush()
        return stdout.read(), stderr.read()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if isinstance(exc_val, Exception):
            log.error('{0}{1}{2}'.format(exc_type, exc_val, exc_tb))
        if self.client is not None:
            self.client.close()
            self.client = None


def convert_output_to_xml(output):
    """ Convert the rig manager output to XML. """

    result = '<RigStatus>'
    for code in ['TMS', 'WEB', 'REPO', 'REFEED']:
        state = 'Unknown'
        for line in output.split('\n'):
            if line.startswith(code):
                if 'UP' in line:
                    state = 'Up'
                elif 'DOWN' in line:
                    state = 'Down'
        result += '<{code}>{status}</{code}>'.format(code=code, status=state)
    result += '</RigStatus>'
    return result


def get_rig_status(_rig):
    """ Query rig manager script in order the get the rig status. """
    try:
        with SSHConnection(host='msrvadm00.mserv.local', username='sswannell', password='D0ntFearTheReaper') as s:
            command = "sudo -S -p '' /export/system/tools/mwire/scripts/rigmgr.ksh -r {0}".format(_rig)

            output, error = s.execute_command(command)
    except Exception as e:
        return '<RigStatus><Error>{e}</Error></RigStatus>'.format(e=e)

    if error:
        return '<RigStatus><Error>{e}</Error></RigStatus>'.format(e=error)

    log.info(output)

    return convert_output_to_xml(output)


context = zmq.Context()

socket = context.socket(zmq.REP)

socket.bind("tcp://*:5011")

log.info("Running server on port: 5011")

rigs = {}

allowed_rigs = ['Rig1', 'Rig2', 'Rig3', 'Rig4', 'Rig5', 'Rig6', 'Rig7', 'Rig8', 'Rig9', 'Rig10']

while True:
    rig = socket.recv()

    if rig not in allowed_rigs:
        socket.send('<RigStatus><Error>Rig should be one of: {r}</Error></RigStatus>'.format(r=', '.join(allowed_rigs)))

    # If we've not previously got the status for this Rig
    # Or the data we have is more than 180 seconds old
    # Update the rig status
    if rig not in rigs or time.time() - rigs[rig]['last_update'] > 180:
        log.info("Updating rig status for {r}".format(r=rig))

        rigs[rig] = {
            'status': get_rig_status(rig),
            'last_update': time.time()
        }

    log.info("Sending back rig status for {r}: {s}".format(r=rig, s=rigs[rig]['status']))

    socket.send(rigs[rig]['status'])