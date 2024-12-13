#!/usr/bin/env python

from optparse import OptionParser
from chat.tool.common.options import MyOption

def main():
    from chat.process.browser import Process

    usage = """\
%prog [options] <protocol-uri>

where protocol-uri is:
algebra:<protocol-path>
xml:[view:]<path-to-xml>
trace:<protocol>:module
imitate:<protocol>:module

- a protocol path is e.g. direct.sender or direct.sender.aux
- an optional view is currently just going to be raw

The raw view is for rendering process trees constructed from the api notification tests. If a view name <v> is supplied, then <v>_view is used as the view name in the protocol's relevant view module e.g. xml:view:<path-to-a-direct-protocol>

-> chat.protocols.direct.view.raw_view

Examples:

algebra:direct
algebra:direct.sender
xml:chat/protocols/direct/direct.xml
xml:raw:
trace:direct:protocols.direct.traces
imitate:direct:protocols.direct.traces

A trace is a process graph constructed from notifications.py output (namely running tests with --trace).
An imitation is a transformation of a trace. It also works on a trace, but fills in notifications using the protocol model.
If the protocol can imitate a collection of traces, then it should be able to be used in place of the notifications.py expect logic.
"""

    parser = OptionParser(usage = usage, option_class = MyOption)

    parser.add_option('-e', '--exclude', action = 'extend',
                      help = 'exclude comma-separated actions from the view')
    parser.add_option('-i', '--include', action = 'extend',
                      help = 'include comma-separated actions in the view')
    parser.add_option('-m', '--minimise', default = False, action = 'store_true',
                      help = 'minimise the constructed graph')
    parser.add_option('-o', '--output_dir',
                      help = 'output dot files to named directory (default is to output to $CWD/<protocol>)')

    parser.add_option('-p', '--project', default = False, action = 'store_true',
                      help = 'optimise child views, removing transitions that cannot occur in parent')
    parser.add_option('-t', '--tree', default = False, action = 'store_true',
                      help = 'construct the entire tree of views for the protocol')
    parser.add_option('-x', '--xml', default = False, action = 'store_true',
                      help = 'create xml output as well as views')
    parser.add_option('-X', '--XML', default = False, action = 'store_true',
                      help = 'create deep xml i.e. xml with a possibly nested protocol structure')

    parser.add_option('-s', '--suffix', default = 'dot',
                      help = 'specify the type of output (default is %default)')

    options, args = parser.parse_args()

    if len(args) != 1:
        parser.error('missing protocol')

    if options.xml and options.XML:
        parser.error('you cannot dump shallow and deep xml representations of the protocol at the same time')

    process = Process(uri = args[0], project = options.project)

    if options.tree:
        processes = process.get_hierarchy().values()
    else:
        processes = [ process ] + process.children.values()

    def should_draw(P):
        if options.tree:
            return True
        else:
            return P is not process

    def should_dump(P):

        return options.xml or options.XML and P is process

    for P in processes:

        if options.include:
            P.include(options.include)
        if options.exclude:
            P.exclude(options.exclude)
        if options.minimise:
            P.minimise()

    # do this in a loop after the include/exclude/minimise
    # because dump works on children, so need to guarantee that
    # they are minimised / excluded etc before we dump
    for P in processes:
        draw = should_draw(P)
        dump = should_dump(P)

        if not (dump or draw):
            continue

        if draw:
            P.draw(directory = options.output_dir, suffix = options.suffix)
        if dump:
            P.dump(directory = options.output_dir, deep = options.XML)


    if options.tree:
        # might get rid of this url in a while as it embeds absolute
        # path information (rels do not seem to work for pdf)

        def url_fun(path):

            from os.path import abspath
            p = abspath(options.output_dir or process.path[-1])
            return 'file://%s/%s.%s' % (p, '.'.join(path), options.suffix)

        process.draw_hierarchy(
            directory = options.output_dir,
            url_fun = url_fun,
            suffix = options.suffix)

if __name__ == '__main__':
    main()
