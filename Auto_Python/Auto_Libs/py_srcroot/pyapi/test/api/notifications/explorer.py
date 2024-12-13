#!/usr/bin/env python
from __future__ import with_statement, print_function

from notifications import (GetSession, DealEngine, DirectDealEngine,TraceSession,
    BrokerDealEngine, PrimeBrokerDealEngine, NovationDealEngine, TestNotifications,
    BROKER_USER_SUFFIX, PARTYA_USER_SUFFIX, PARTYA_USER2_SUFFIX,
    PARTYB_USER_SUFFIX, PARTYB_USER2_SUFFIX, PARTYC_USER_SUFFIX)

from swig_pyapi import SW_GetLibraryVersionEx
import swig_pyapi

from tracer import TestTrace, ActionTrace
from time import time, strftime
from optparse import OptionParser
from collections import deque
from Queue import Queue
import cPickle as pickle
import os, sys, traceback
import threading

from nbase import logger
_print = print
def print(*args, **kwargs):
    logger.debug(" ".join([str(arg) for arg in args]))

from twisted.python.threadpool import ThreadPool

try:
    from termcolor import colored
except ImportError:
    colored = lambda x, **kwargs: x

VERBOSE = True
CWD = 'explorer'

class SpaceProbe(object):
    """This is a mixin class. Do not instantiate it.
    It is to be used as a base class together with *DealEngine classes e.g.:

    class SomeDealExplorer(SomeDealEngine, SpaceProbe):
        USER_PREFIX = 'ONNAx'
        users = {
            "A" : PARTYA_USER_SUFFIX,
            "B" : PARTYB_USER_SUFFIX,
        }
    """

    # prefixes need to have proper permissions, so allowing overriding this list in subclasses
    user_prefixes = ['ONNAD', 'ONNAE', 'ONNAF', 'ONNAG', 'ONNAH', 'ONNAJ', 'ONNAK', 'ONNAL', 'ONNAM', 'ONNAN']

    def johnnieWalker(self, stamina=10):
        """create a generator which exectues trade actions until stamina is exhausted

        >>> go_johnnie_go = engine.johnnieWalker(stamina=10)
        >>> action = None
        >>> while True:
        ...     try:
        ...         possible_paths = go_johnnie_go.send(action)
        ...     except StopIteration:
        ...         print('Johnnie is tired.')
        ...         break
        ...
        ...     action = random.choice(possible_paths)
        """

        self.notional = str(int(strftime('%Y%j%H%M%S')) - 2010000000000) + '.' + str(int(time() * 100) % 100)

        action = yield self.next_step()

        # XXX debug
        prefix = self.users.values()[0].user[:5]

        for session in self.users.values():
            TraceSession.downcast(session)

        for x in xrange(stamina):

            who = action[0]
            what = action[1:]

            param = []
            if what.endswith(")"):
                what, t = what.split("(", 1)
                param = t.strip("()").split(",")

            try:
                self.tracer.append(ActionTrace(who, what, param))
            except:
                pass

            if action in self.action_codes:
                self.action_codes[action](who, param)
            elif what in self.what_codes:
                self.what_codes[what](who, param)
            else:
                raise NotImplementedError, 'Unknown action %s' % (what, )

            try:
                self.tracer.collect(self.tradeDVHs)
            except:
                pass

            try:
                self._checkDeal()
            except:
                print(prefix, 'wlk>', 'exception in _checkDeal()')
                raise

            action = yield self.next_step()

        print(prefix, 'wlk>', 'depth limit reached')

        try:
            self.dvhSets.CheckActionsComplete()
        except AssertionError:
            pass # depth-limit reached, and this is not the end


    def next_step(self):
        user_actions = []
        for user in self.users:
            try:
                dvhs = self.tradeDVHs[user]
            except KeyError:
                continue

            user_actions.extend(user + action for action in \
                                filter(lambda f: f in self.what_codes or \
                                                 f in self.action_codes,
                                       dvhs.excludeFns))

        return user_actions


    @classmethod
    def get_users(cls, prefix=None):
        prefix = prefix or cls.USER_PREFIX
        major, minor = SW_GetLibraryVersionEx()[1].split('_')[1:3]
        port = '90' + major + minor
        return dict( (k, GetSession(prefix + user)) #, host='devapp05:' + port))
                        for k, user in cls.users.iteritems())


# now this is scary!!!
class DirectDealExplorer(DirectDealEngine, SpaceProbe):
    USER_PREFIX = 'ONNAA'
    users = {
        "A" : PARTYA_USER_SUFFIX,
        "X" : PARTYA_USER2_SUFFIX,
        "B" : PARTYB_USER_SUFFIX,
        "Y" : PARTYB_USER2_SUFFIX,
    }

    def next_step(self):
        # XXX DirectDeal does not have any explicit possible actions
        # out of the initiation. So allowing AS and ASD just once
        # and swap to default behaviour right after
        self.next_step = super(DirectDealExplorer, self).next_step
        return ['AS', 'ASD']

class BrokerDealExplorer(BrokerDealEngine, SpaceProbe):
    USER_PREFIX = 'ONNAC'
    users = {
        "K" : BROKER_USER_SUFFIX,
        "A" : PARTYA_USER_SUFFIX,
        "X" : PARTYA_USER2_SUFFIX,
        "B" : PARTYB_USER_SUFFIX,
    }

class BrokerPreAcceptedDealExplorer(BrokerDealExplorer):
    # others are not permissioned to submit SwitchFix deals
    user_prefixes = ['ONNAC']

    def __init__(self, *args, **kwargs):
        kwargs['isPreAccepted'] = True
        BrokerDealExplorer.__init__(self, *args, **kwargs)

class PrimeBrokerDealExplorer(PrimeBrokerDealEngine, SpaceProbe):
    USER_PREFIX = 'ONNAD'
    users = {
        "A" : PARTYA_USER_SUFFIX,
        "B" : PARTYB_USER_SUFFIX,
        "P" : PARTYC_USER_SUFFIX,
    }

class NovationDealExplorer(NovationDealEngine, SpaceProbe):
    USER_PREFIX = 'ONNAW'
    users = {
        "O" : PARTYA_USER_SUFFIX,
        "R" : PARTYB_USER_SUFFIX,
        "I" : PARTYC_USER_SUFFIX,
    }

    def __init__(self, users):
        # first complete a direct deal
        engine = DirectDealEngine({"A": users["O"], "B": users["R"]})
        engine.Run(["*<", "AS", "BP", "BA", "AR", "BR", "*>"])

        super(NovationDealExplorer, self).__init__(users, engine.dealId)

class BackloadAndNovateCreditDealExplorer(NovationDealEngine, SpaceProbe):
    USER_PREFIX = 'ONNBR'
    users = {
        "O" : PARTYA_USER_SUFFIX,
        "R" : PARTYC_USER_SUFFIX,
        "I" : PARTYB_USER_SUFFIX,
    }

    user_prefixes = ['ONNBR', 'ONNBS', 'ONNBT', 'ONNBU', 'ONNBV', 'ONNBW', 'ONNBX', 'ONNBY', 'ONNBZ']

    def __init__(self, users, requiresReaffirm = False):
        dealId = TestNotifications.backloadDeal(users, requiresReaffirm = requiresReaffirm)
        super(BackloadAndNovateCreditDealExplorer, self).__init__(users, dealId, novationConsent = True, requiresReaffirm = requiresReaffirm)

    def next_step(self):
        user_actions = []
        for user in self.users:
            try:
                dvhs = self.tradeDVHs[user]
            except KeyError:
                continue

            user_actions.extend(user + action for action in
                                filter(lambda f: user + f in self.action_codes or \
                                                 f in self.what_codes and f not in self.ignore_actions,
                                       dvhs.excludeFns))
        return user_actions

class BackloadAndNovateCreditRPDealExplorer(BackloadAndNovateCreditDealExplorer, SpaceProbe):
    USER_PREFIX = 'ONNCA'
    users = {
        "O" : PARTYA_USER_SUFFIX,
        "R" : PARTYC_USER_SUFFIX,
        "I" : PARTYB_USER_SUFFIX,
    }

    user_prefixes = ['ONNCA', 'ONNCB', 'ONNCC', 'ONNCD', 'ONNCE', 'ONNCF', 'ONNCG', 'ONNCH', 'ONNCI']

    def __init__(self, users):
        super(BackloadAndNovateCreditRPDealExplorer, self).__init__(users, True)

class Node(object):

    def __init__(self, parent, rev, paths):
        self.parent, self.rev = parent, rev

        self._paths = dict((action, UnexploredNode(self, action, [])) for action in paths)

    def __setitem__(self, key, value):
        self._paths[key] = value

    def __getitem__(self, key):
        return self._paths[key]


    def __repr__(self):
        return '<%s %s>' % (self.rev, self._paths.keys())

    def __len__(self):
        return len(self._paths)


    def paths(self):
        return self._paths.values()


    def root(self):
        parent = self

        while parent.parent is not None:
            parent = parent.parent

        return parent


    def rev_path(self):
        rpath = [self.rev]

        parent = self.parent
        while parent is not None:
            rpath.append(parent.rev)
            parent = parent.parent

        return rpath[::-1]



class TerminalNode(Node):

    def __init__(self, parent, rev, paths=[]):
        assert paths == [] # argument for compatibility with Node
        super(TerminalNode, self).__init__(parent, rev, [])


class UnexploredNode(Node):

    def explored(self, node):
        self.parent[self.rev] = node


    def __repr__(self):
        return '<%s ???>' % (self.rev, )



class DeadEndNode(TerminalNode):

    def __repr__(self):
        return '<%s (END)>' % (self.rev, )



class ErrorNode(TerminalNode):

    def __init__(self, parent, rev, error, tb=None):
        super(ErrorNode, self).__init__(parent, rev)
        self.error = error.__class__.__name__
        self.error_msg = str(error)
        self.tb = tb


    def __repr__(self):
        if VERBOSE:
            return '<%s ERR: %s(%s)>:\n %s' % (self.rev,
                    colored(self.error, color='blue'), self.error_msg,
                    self.tb)

        return '<%s ERR: %s>' % (self.rev, self.error)


class Tree(object):

    def __init__(self, root=None):
        self.lock = threading.Lock()
        self.root = root
        self.tmp_filename = None


    def load(self, filename):
        self.root = pickle.load(open(filename, 'rb'))


    def dump(self, filename):
        with self.lock:
            print('sys>', 'dumping tree to a file: %s' % (filename, ))
            pickle.dump(self.root, open(filename, 'wb'))


    def update(self, parent, subtree):
        """Update tree with subtree as an parent[action] branch."""
        with self.lock:
            subtree.parent = parent
            parent[subtree.rev] = subtree

        if self.tmp_filename is not None:
            self.dump(self.tmp_filename)



def dig_in(walker, start_node, start_action, prefix):
    assert isinstance(start_node, Node)

    start_path = start_node.rev_path()

    # detach from a original tree
    tree = parent = None
    action = start_action

    engine = walker.gi_frame.f_locals['self']
    if hasattr(engine, 'lastState'):
        del engine.lastState

    while True:
        try:
            paths = walker.send(action)
            node = (Node if paths else DeadEndNode)(parent, action, paths)
            if hasattr(engine, 'lastState'):
                node.lastState = engine.lastState
                del engine.lastState

            print(prefix, 'dig>', action, '->', paths)

        except StopIteration, e:
            paths = []
            node = UnexploredNode(parent, action, [])

        except Exception, e:
            tb = traceback.format_tb(sys.exc_info()[2])[-1]

            paths = []
            node = ErrorNode(parent, action, e, tb)
            print(prefix, 'dig>', start_path, node.rev_path(), node)

        if parent is not None:
            parent[action] = node
        else:
            tree = node

        parent = node

        # decide on next path
        try:
            action = paths[0]
        except IndexError:
            # DeadEndNode
            break

    return tree


def walk_to_node(engine, node, stamina, trace=False):
    path = node.rev_path()

    walker = engine.johnnieWalker(stamina)
    if trace:
        engine.tracer = TestTrace()

    for action in path:
        # what if we have some errors
        walker.send(action)

    return walker

visited_errors = set()
def dfs(root, to_visit=None, visited=None, node_cls=UnexploredNode, retry_errors=()):
    """Given a starting vertex, root, do a depth-first search."""

    if to_visit is None: to_visit = []

    if visited is None: visited = set()

    to_visit.append(root) # Start with root

    while len(to_visit) != 0:
        node = to_visit.pop()

        if node not in visited:
            if isinstance(node, node_cls) or \
               (isinstance(node, ErrorNode) and (not tuple(node.rev_path()) in visited_errors and node.error in retry_errors)):
                if isinstance(node, ErrorNode):
                    visited_errors.add(tuple(node.rev_path()))
                yield node

            # we do not want UnexploredNode(s) in visited set
            if not isinstance(node, UnexploredNode):
                visited.add(node)
                to_visit.extend(node.paths())


def explore_branch(Explorer, tree, node, depth_limit, acquire_user, release_user, trace=None):
    """This is thread-safe function which explores a tree below a <node>

    It can be run in thread pool, results will be returned
    by calling tree.update which has to be thread-safe."""

    prefix = acquire_user()
    users = Explorer.get_users(prefix)

    for u in users.values():
        u.poll(100, 500)

    # discard old notifications
    for u in users.values():
        u.notifications.clear()

    engine = None
    ae = None
    for times in xrange(5):
        try:
            engine = Explorer(users)
            break

        except AssertionError, ae:
            print(prefix, colored('ERR> starting new deal x%d' % (times+1, ), color='red'), file=sys.stderr)
            # discard old notifications
            for u in users.values():
                u.poll(100, (times+1) * 500)

            for u in users.values():
                u.notifications.clear()

        except Exception, e:
            print(prefix, colored('ERR> restart session', color='red'), file=sys.stderr)
            print(prefix, e, file=sys.stderr) #traceback.print_exc(file=sys.stderr), file=sys.stderr)
            break

    if not engine:
        print(prefix, colored('ERR> new deal failed x5: %s' % ae, color='red'), file=sys.stderr)

    if engine is None:
        release_user(prefix)
        return

    subtree = None
    try:
        walker = walk_to_node(engine, node.parent, stamina=depth_limit, trace=(trace is not None))

    except Exception, e:
        print(prefix, colored('ERR> walking to node', color='red'), node.rev_path(), file=sys.stderr)
        print(prefix, e, file=sys.stderr)
        traceback.print_exc(file=sys.stderr)

    else:
        subtree = dig_in(walker, node.parent, node.rev, prefix)
        tree.update(node.parent, subtree)
        if trace is not None:
            engine.tracer.dump(trace)

    finally:
        release_user(prefix, subtree)


def explore(Explorer, tree, node_cls, depth_limit=7, trace=None, retry_errors=(), ignore_actions=()):
    Explorer.ignore_actions = ignore_actions
    users = Explorer.get_users()
    engine = Explorer(users)

    if tree.root is None:
        walker = engine.johnnieWalker(stamina=depth_limit)
        paths = walker.send(None)
        tree.root = Node(None, None, paths)

        subtree = dig_in(walker, tree.root, paths[0], Explorer.USER_PREFIX)
        tree.update(tree.root, subtree)

    treeq = Queue()
    treeq.put(tree.root)

    # deque has atomic append and popleft operations
    user_prefixes = deque(engine.user_prefixes)
    #user_prefixes = deque(['ONNAA'])

    def release_user(user, subtree=None):
        treeq.put(subtree)
        user_prefixes.append(user)

        print(user, '<-')

    def acquire_user():
        user = user_prefixes.popleft()

        print(user, '->')
        return user

    pool = ThreadPool(minthreads=1, maxthreads=len(user_prefixes))
    pool.start()

    try:

        while pool.working or not treeq.empty():
            print(colored('main dfs>', color='green'), 'waiting for subtree')
            subtree = treeq.get(block=True)
            print(colored('main dfs>', color='green'), 'subtree', subtree)

            if subtree is None:
                continue # no more subtrees to process

            for node in dfs(subtree, node_cls=node_cls, retry_errors=retry_errors):
                path = node.rev_path()
                print('dfs>', node, path,)
                if len(path) > depth_limit + 1:
                    print('LIMIT')
                    continue

                print

                pool.callInThread(explore_branch, Explorer, tree, node, depth_limit,
                        acquire_user, release_user, trace)

    except KeyboardInterrupt:
        try: # throw away not started 'jobs'
            while 1: pool.q.get(block=False)
        except:
            pass
    finally:
        pool.stop()

import re
dvh_re = re.compile("[\['][0-9A-F]{64}[\]']")
num_re = re.compile("'[0-9]+'")

def clean_error(error_msg):
    error_msg = num_re.sub('NUM', dvh_re.sub('DVH', error_msg))
    if 'No matching notifications received' in error_msg:
        error_msg = 'Missing Notifications'
    if 'has unexpected Extra Notifications' in error_msg:
        error_msg = 'Extra Notifications'
    if 'Unexpected Extra DVH' in error_msg:
        error_msg = 'Extra DVH'
    return error_msg

if __name__ == '__main__':

    parser = OptionParser(usage= "%prog [options] [tree_file]")
    parser.add_option('-d', '--deal', default='Broker',
                help='Deal type.',
                choices=['Direct', 'Broker', 'BrokerPreAccepted', 'PrimeBroker', 'Novation', 'BackloadAndNovateCredit', 'BackloadAndNovateCreditRP'])
    parser.add_option('-E', '--no-explore', dest='explore', default=True, action='store_false',
                help='Do not explore, just print interesting nodes from tree.')
    parser.add_option('-s', '--source', dest='source', default=False, action='store_true',
                help='Print action sequences in format suitable for specifying notification test cases.')
    parser.add_option('-n', '--node', default='UnexploredNode',
                help='Search for nodes of type NODE in a tree.',
                choices=['UnexploredNode', 'ErrorNode', 'TerminalNode', 'DeadEndNode'])
    parser.add_option('-l', '--limit', type='int', default=7,
                help='Exploration depth limit.')
    parser.add_option('-t', '--trace', default=False, action='store_true',
                help='Generate test traces on exploration.')
    parser.add_option('-r', '--retry-errors', default='',
                      help='Optional comma-delimited list of error class names to retry action sequences for.')
    parser.add_option('-i', '--ignore-actions', default='',
                      help='Optional comma-delimited list of what codes to ignore.')


    (options, args) = parser.parse_args()

    tree = Tree()

    if args:
        tree.load(args[0])

    node_cls = locals()[options.node]
    assert issubclass(node_cls, Node)

    if options.explore:
        deal_cls = locals()[options.deal + 'DealExplorer']
        assert issubclass(deal_cls, DealEngine)
        out_file = '%s_l%d_%s.p' % (options.deal, options.limit, strftime('%j%H%M%S'))
        tree.tmp_filename = out_file + '.tmp'
        out_filepath = os.path.join(os.getcwd(), out_file)

        trace_stream = None
        if options.trace:
            trace_stream = open(out_filepath.replace('.p', '.trace'), 'a')

        explore(deal_cls, tree, node_cls, depth_limit=options.limit, trace=trace_stream,
                retry_errors=options.retry_errors.split(','), ignore_actions=options.ignore_actions)

        tree.dump(out_filepath)
        try:
            os.unlink(tree.tmp_filename)
            trace_stream.close()
        except:
            pass

    elif tree.root is not None:
        if options.source:
            passing = []
            failing = []
        for node in dfs(tree.root, node_cls=node_cls):
            if options.source:
                if isinstance(node, ErrorNode):
                    failing.append(node)
                else:
                    passing.append(node)
            else:
                path = node.rev_path()
                print(colored('dfs>', color='green'), node, path)
        if options.source:
            for node in passing:
                comment = []
                n = node
                any_states = False
                while n.rev is not None:
                    r = 2
                    if getattr(n, 'lastState', None):
                        def getState(s):
                            return {swig_pyapi.SWDS_PendingDirectDealWithCptyPulled: colored('L', color='red', attrs=['bold']),
                                    swig_pyapi.SWDS_PendingDirectDealWithCpty: colored('P', color='magenta', attrs=['bold']),
                                    swig_pyapi.SWDS_AwaitingMyAction: colored('M', color='blue', attrs=['bold']),
                                    swig_pyapi.SWDS_AwaitingCptyAction: colored('C', color='cyan', attrs=['bold'])}[s]
                        sl = n.lastState if isinstance(n.lastState, list) else [n.lastState]
                        comment.append(':%s' % ''.join(getState(s) for s in sl))
                        r -= min(2, len(sl)-1)
                        any_states = True
                    else:
                        comment.append("'")
                    comment.append(n.rev)
                    if not getattr(n, 'lastState', None):
                        comment.append("'")
                    if n.parent.rev:
                        comment.append(', '[:r])
                    n = n.parent
                if any_states:
                    comment.reverse()
                    print('#%s' % ''.join(comment))
                print('%s,' % node.rev_path()[1:])


            def error_msg(node):
                return '%s: %s' % (node.error, clean_error(node.error_msg))
            prev_msg = "[not an error]"
            for node in sorted(failing, key=error_msg):
                cur_msg = error_msg(node)
                if cur_msg != prev_msg:
                    print('\n# %s' % error_msg(node))
                    prev_msg = cur_msg
                print('%s,' % node.rev_path()[1:])
