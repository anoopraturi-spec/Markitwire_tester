from core.process_sheet import ProcessSheet
from core.parameters import Parameters
from report_process_functions import RPProcessFunctions
import core.utils
import argparse
from email_report import EmailReport
import traceback
from core.logs import Logger, StreamToLogger

parser = argparse.ArgumentParser()

# Add arguments
parser.add_argument('--process', help='Process sheet to run')
parser.add_argument('--release', help='test release')
parser.add_argument('--rig', help='test rig')
parser.add_argument('--email_exceptions', default=False, help='whether to deal with exceptions')

args = parser.parse_args()

try:
    parameters = Parameters()

    process_functions = RPProcessFunctions(parameters)

    base_path = parameters.get_parameter('BasePath')

    parameters.add_parameter('Release', args.release)
    parameters.add_parameter('Rig', args.rig)

    process_sheet_name = core.utils.path_join(base_path, 'TestProcesses', args.process)

    process_sheet = ProcessSheet(process_sheet_name, parameters, process_functions)

    process_sheet.execute()

except:
    if args.email_exceptions == 'True':
        e = traceback.format_exc()
        log = StreamToLogger()
        log.write(e)
        l = Logger.SingleLogger()
        log_file = l.get_log_file()
        email = EmailReport()
        email.add_heading("Below is the Stack trace for the failure, please see log file for more details")
        email.add_text(e)
        email.add_text("Debug log file: {l}".format(l=log_file))
        email.send('suraj.murari@markit.com', 'MSERV-MarkitWireAutomatedTesting@markit.com',
                         'The regression report failed please check')
    else:
        raise