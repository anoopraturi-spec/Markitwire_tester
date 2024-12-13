#!/usr/bin/env python


from chat.process.view import ProcessGraphView

class Table(object):

    def __init__(self, options):

        protocol = [ 'protocol' ]
        counts = [ 'edges', 'traced', '% traced' ]
        summary_headers = protocol + [ 'nodes' ] + counts
        action_headers = protocol + [ 'action' ] + counts

        self.summary_table = [ summary_headers ]
        self.action_table = [ action_headers ]

        self.stats = options.stats
        self.action_stats = options.action_stats

    def __add_action_row(self, G, traced):

        actions = {}
        for u,v,k in G.edges_iter(keys=True):
            act = k.name
            if act not in actions:
                actions[act] = (0, 0)

            num, num_traced = actions[act]

            if (u,v,k) in traced:
                actions[act] = (num+1, num_traced+1)
            else:
                actions[act] = (num+1, num_traced)

        for act in sorted(actions):

            num, num_traced = actions[act]
            protocol = G.name
            if num:
                pct_traced = (100.0 * num_traced) / num
            else:
                pct_traced = 0.0

            self.action_table.append(
                [ G.name, act, num, num_traced, pct_traced ])

    def __add_summary_row(self, G, traced):
        num_nodes = G.number_of_nodes()
        num_edges = G.number_of_edges()
        num_traced = len(traced)
        if num_edges:
            pct_traced = (100.0 * num_traced) / num_edges
        else:
            pct_traced = 0.0
        self.summary_table.append(
            [ G.name, num_nodes, num_edges, num_traced, pct_traced ])

    def add_row(self, G, traced):

        if self.stats:
            self.__add_summary_row(G, traced)

        if self.action_stats:
            self.__add_action_row(G, traced)

    def dump(self):
        from chat.tool.common.display import print_table

        if self.stats:
            print_table(self.summary_table)

            if self.action_stats:
                print

        if self.action_stats:
            print_table(self.action_table)

class TraceView(ProcessGraphView):

    def __init__(self, view, reachable):

        ProcessGraphView.__init__(self, view.path, view.order, view.colors, view.weights, view.role_weight)

        self.reachable = reachable

    def arrow_properties(self, process, arrow, view_properties):

        ProcessGraphView.arrow_properties(self, process, arrow, view_properties)

        if not self.reachable(arrow.source, arrow.target, arrow.action):

            view_properties['fontcolor'] = view_properties['color']
            view_properties['color'] = 'grey'

def main():

    from optparse import OptionParser
    from chat.tool.common.options import MyOption
    from chat.process.browser import Process
    import chat.process.view as v
    from chat.process.process import trace

    usage = """\
%prog <tracing-uri> <traced-uri>

where uri is a protocol uri. See view.py help for examples.

Show what actions in the traced-uri protocol are reachable via the tracing-uri protocol."""

    parser = OptionParser(usage = usage, option_class = MyOption)

    parser.add_option('-o', '--output_dir',
                      help = 'output dot files to named directory (default is $CWD/<protocol>)')

    parser.add_option('-s', '--stats', default = False, action = 'store_true',
                      help = 'show coverage statistics. NOTE this is only really meaningful for working out coverage if you are creating canonical graphs (so minimise and project the target-uri)')

    parser.add_option('-S', '--action_stats', default = False, action = 'store_true',
                      help = 'show full coverage broken down by actions')

    parser.add_option('-d', '--data', default = False, action = 'store_true',
                      help = 'trace requires matching edge data as well as actions')

    parser.add_option('-p', '--project', default = False, action = 'store_true',
                      help = 'project the traced-uri')

    parser.add_option('-m', '--minimise', default = False, action = 'store_true',
                      help = 'minimise the traced-uri')

    parser.add_option('-e', '--exclude', action = 'extend',
                      help = 'exclude comma-separated actions from the view')

    parser.add_option('-i', '--include', action = 'extend',
                      help = 'include comma-separated actions in the view')

    options, args = parser.parse_args()

    if len(args) != 2:
        parser.error('missing args')

    uri1, uri2 = args
    process1 = Process(uri = uri1, project = True)
    process2 = Process(uri = uri2, project = options.project)

    process1.minimise(deep = True)

    if options.minimise:
        process2.minimise(deep = True)

    if options.include:
        process1.include(options.include, deep = True)
        process2.include(options.include, deep = True)
    if options.exclude:
        process1.exclude(options.exclude, deep = True)
        process2.exclude(options.exclude, deep = True)

    assert process1.path == process2.path

    out_dir = options.output_dir or process1.path[0]

    table = Table(options)

    for name in sorted(process1.children):

        P1 = process1[name].PG
        P2 = process2[name].PG

        traced = trace(P1, P2, options.data)

        path = process1.path + [ name ]
        protocol_view = v.get_by_convention(path, source = process1.source)
        view = TraceView(view = protocol_view, reachable = lambda source, target, action: (source, target, action) in traced)

        S, numbering = v.create(P2, view)
        filename = '%s/%s.dot' % (out_dir, '.'.join(path))
        v.write(S, file = filename)
        table.add_row(P2.G, traced)

    table.dump()

if __name__ == '__main__':
    main()
