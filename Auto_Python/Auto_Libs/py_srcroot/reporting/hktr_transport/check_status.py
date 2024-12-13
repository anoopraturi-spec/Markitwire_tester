import sys
import argparse
from upload import *


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--proc-id', action='store', type=int, help='Id of this process')
    parser.add_argument('-s', '--settings', action='store', default='upload.ini',
                        help='Path to settings .ini file (default: "upload.ini")')
    parser.add_argument('-d', '--directory', action='store', metavar='DIRECTORY',
                        help='Directory in which to place copies of the reports (default:'
                             'do not save copies)')
    parser.add_argument('-m', '--manual', action='store_const', default=False, const=True,
                        help='Do not auto upload files (default: auto-upload files)')
    parser.add_argument('-x', '--exclude', action='store_const', default=False, const=True,
                        help='Exclude db update when retreiving results (default: update db)')
    args = parser.parse_args()
    if args.directory and not os.path.isdir(args.directory):
        print 'Directory "%s" does not exist. Terminating.' % args.directory
        sys.exit(1)
    if args.manual and not args.directory:
        print 'A directory must be specified when running in manual mode.'
        sys.exit(1)

    dispatcher = ReportDispatcher(args.proc_id, 0,
            args.settings, args.manual, args.directory, args.exclude)
    dispatcher.run(fetcher=True)
