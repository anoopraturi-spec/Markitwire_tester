#!/usr/bin/env python

def main():

    from optparse import OptionParser, Option

    usage = """\
%prog <file1 ... filen>

Read in some notifications test traces from files or stdin and strip out everything that we cannot model."""

    parser = OptionParser(usage = usage)

    parser.parse_args()

    import tempfile

    suffix = '.py'
    module_name = 'strippedtrace'
    tmpdir = tempfile.mkdtemp()
    path = tmpdir + '/' + module_name + suffix
    tmpfile = open(path, mode = 'w+r')

    import fileinput
    for line in fileinput.input():
        print >> tmpfile, line,

    tmpfile.seek(0)

    import sys
    sys.path = [ tmpdir ] + sys.path

    import chat.process.trace_if as tif

    traces = tif.Traces(module_name, strip_properties = True)

    traces.dump()

    tmpfile.close()
    import os
    os.remove(path)
    os.remove(path + 'c')
    os.rmdir(tmpdir)

if __name__ == '__main__':
    main()
