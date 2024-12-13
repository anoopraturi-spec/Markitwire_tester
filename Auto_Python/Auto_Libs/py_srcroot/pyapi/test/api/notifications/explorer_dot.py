import networkx as nx
import sys, optparse

import explorer
from explorer import (Tree, dfs, Node, UnexploredNode)

try:
    from termcolor import colored
except ImportError:
    colored = lambda x, **kwargs: x


def strip_action(action):
    to_skip = set(('<', '>', 'U', 'T'))

    action = action.split('(')[0] # ignore params
    who, what = action[0], action[1:]
    if what in to_skip:
        return None

    return who + what


color = {
            "A" : 'red',
            "B" : 'blue',
            "P" : 'green',
            "K" : 'yellow',
            "O" : 'red',
            "R" : 'blue',
            "I" : 'green',
        }

if __name__ == '__main__':
    parser = optparse.OptionParser(usage= "%prog [options] tree_file")
    parser.add_option('-V', '--verbose', default=False, action='store_true',
                help='Be verbose on Errors.')
    parser.add_option('-u', '--unexplored', default=False, action='store_true',
                help='Show unexplored nodes on a graph.')
    parser.add_option('-t', '--test-module', metavar='TEST_MODULE', dest='module',
                help='Show on graph test coverage for a test module.')

    (options, args) = parser.parse_args()

    explorer.VERBOSE = options.verbose

    tree = Tree()
    try:
        tree_name = args[0]
        tree.load(tree_name)
    except Exception, e:
        parser.error('tree file not provided or unable to load')
        sys.exit(2)

    if options.module:
        try:
            test_module = __import__(options.module, locals(), globals(), ['tests'], -1)
            mtests = test_module.tests
        except (ImportError, AttributeError):
            parser.error('test module not provided or unable to module.tests')
            sys.exit(2)

    dot_name = tree_name.rsplit('_', 1)[0] + '.dot'
    G = nx.DiGraph()

    max_depth = 0
    for node in dfs(tree.root, node_cls=Node):
        shape = 'box' if len(node) == 0 else 'ellipse'

        if isinstance(node, UnexploredNode):
            if not options.unexplored:
                # mark a node which has unexplored paths underneath
                G.node[node.parent]['style'] = 'dashed'
                continue

        elif shape == 'box':
            # check for max depth (not counting UnexploredNnode(s))
            max_depth = max(max_depth, len(node.rev_path()) - 1)

        G.add_node(node, shape=shape)

        if node.parent is not None:
            G.add_edge(node.parent, node,
                    label=node.rev, color=color[node.rev[0]])

    if options.module:
        for test in mtests:
            node = tree.root
            for idx, action in enumerate(test):
                action = strip_action(action)
                if action is None:
                        continue

                try:
                    node = node[action]
                    G[node.parent][node]['style'] = 'bold'
                    G.node[node]['style'] = 'bold'
                except KeyError:
                    print 'tst>', colored(test[:idx], color='green'), \
                                  colored(test[idx:], color='red')
                    break

    print 'sys> dumping dot-graph of depth=%d to a file: %s' \
            % (max_depth, dot_name, )
    nx.write_dot(G, dot_name)

