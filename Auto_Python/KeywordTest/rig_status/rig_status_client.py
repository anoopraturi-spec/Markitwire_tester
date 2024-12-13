import os
import sys
import inspect

# This includes the parent directory so we can import core.logs
current = os.path.dirname(os.path.abspath(inspect.getfile(inspect.currentframe())))
parent = os.path.dirname(current)
sys.path.insert(0, parent)
     
import argparse
import zmq
from socket import gethostname
from time import strftime, gmtime
from core.logs import Logger

timestamp = strftime("%d-%m-%Y_%I.%M.%S", gmtime())
log_path = r'\\lnp6fas001dv01-cifs2\robots\Logs\{0}\RigStatus'.format(gethostname())
log_filename = r'{timestamp}_{host}_RigStatus_Client.log'.format(timestamp=timestamp, host=gethostname())
os.environ['AUTOPYTHON_LOG'] = os.path.join(log_path, log_filename)

log = Logger().get_logger()

context = zmq.Context(1)


def connect_to_host(_hostname):
    """ Connect to the host, print error if unsuccessful. """

    _client = context.socket(zmq.REQ)

    try:
        _client.connect(_hostname)
    except zmq.error.ZMQError as e:
        message = "Error connecting to rig_status_server.py: {e} (hostname: {h})".format(e=e, h=_hostname)
        log.info("{message}".format(message=message))
        print "<RigStatus><Error>{message}</Error></RigStatus>".format(message=message)
        exit(1)
    return _client


parser = argparse.ArgumentParser()
parser.add_argument('--host', required=True, help='Name of the host where rig_status_server.py is running')
parser.add_argument('--rig', required=True, help='Name of the rig to query stats of. E.g. Rig1')
args = parser.parse_args()

allowed_rigs = ['Rig1', 'Rig2', 'Rig3', 'Rig4', 'Rig5', 'Rig6', 'Rig7', 'Rig8', 'Rig9', 'Rig10']
if args.rig not in allowed_rigs:
    print "<RigStatus><Error>Rig must be one of {rigs}</Error></RigStatus>".format(rigs=', '.join(allowed_rigs))
    exit(1)

REQUEST_TIMEOUT = 3000
REQUEST_RETRIES = 10
hostname = "tcp://{host}".format(host=args.host)

log.info("Connecting to {hostname}".format(hostname=hostname))

client = connect_to_host(hostname)

poll = zmq.Poller()
poll.register(client, zmq.POLLIN)

retries_left = REQUEST_RETRIES

log.info("Sending {rig}".format(rig=args.rig))
client.send(args.rig)

while retries_left:
    socks = dict(poll.poll(REQUEST_TIMEOUT))
    
    if socks.get(client) == zmq.POLLIN:
        reply = client.recv()
        print reply
        client.setsockopt(zmq.LINGER, 0)
        client.close()
        context.term()
        exit(0)
    else:
        log.info("No response from server, retrying...")
        
        client.setsockopt(zmq.LINGER, 0)
        client.close()
        poll.unregister(client)
        retries_left -= 1
        if retries_left == 0:
            log.info("Server seems to be offline, abandoning")
            break
        
        log.info("I: Reconnecting and resending {rig}".format(rig=args.rig))
        
        # Create new connection
        client = connect_to_host(hostname)
        poll.register(client, zmq.POLLIN)
        client.send(args.rig)

message = """<RigStatus><Error>Timeout while requesting the status of {rig}.

Please check the rigs status server is running.</Error></RigStatus>""".format(rig=args.rig)
log.info(message)
print message
exit(1)

