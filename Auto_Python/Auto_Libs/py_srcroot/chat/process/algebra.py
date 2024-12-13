from chat.process.state import Tuplet, Equivalent, Comparable
import process
import types
import copy

class RightAssociativeWrapper(object):

    def __init__(self, lhs, rhs):

        self.lhs = lhs
        self.rhs = rhs

    def __add__(self, rhs):

        if isinstance(rhs, self.rhs.__class__):
            return RightAssociativeWrapper(self, rhs)
        else:
            return self.lhs + (self.rhs + rhs)

class Mode(object):
    OUT = 'out'
    IN = 'in'

class Action(object):

    def __init__(self, name, mode = Mode.OUT, other = None):

        self.name = name
        self.mode = mode
        self.neg = other or Action(name = self.name, mode = other_mode(self.mode), other = self)

    def __add__(self, rhs):
        if isinstance(rhs, Action):
            return RightAssociativeWrapper(self, rhs)
        else:
            return SequenceProcess(self, rhs)

    def __neg__(self):
        return self.neg

    def __repr__(self):

        return 'Action(mode = %s, name = %s)' % (self.mode, self.name)

    def is_output(self):

        return self.mode is Mode.OUT

    def is_input(self):

        return self.mode is Mode.IN

def other_mode(mode):
    if mode is Mode.OUT:
        return Mode.IN
    elif mode is Mode.IN:
        return Mode.OUT
    else:
        return KeyError('Bad action type')

def InAction(name):
    return Action(name, mode = Mode.IN)

def OutAction(name):
    return Action(name, mode = Mode.OUT)

class NullProcess(object):

    def transitions(self):
        """(self) -> {action: process}"""
        return {}

    def __or__(self, rhs):

        return ChoiceProcess(self, rhs)

    def __and__(self, rhs):

        return ParallelProcess(self, rhs)

    def bind(self, binding):
        pass

    def terminal(self):
        return None

def is_function(f):
    # not the same as callable(f) because
    # that might apply to a function object
    return type(f) == types.FunctionType

def hold(p, callback):
    if is_function(p):
        return ProcessHolder(p, callback)
    else:
        return p

class TerminalProcess(NullProcess):

    def __init__(self, name = None):
        self.term = name

    def terminal(self):
        return self.term

O = NullProcess()
X = TerminalProcess('bad')
A = TerminalProcess('good')

class ProcessHolder(NullProcess):

    """A holder for a process that we do not yet know.

    Need this to handle recursive definitions. This is where binding takes place."""

    def __init__(self, spec, callback):

        self.spec = spec
        self.callback = callback

    def bind(self, binding):
        process = binding.bind(self.spec)
        # and now we drop ourselves out of the equation
        self.callback(process)

class SequenceProcess(NullProcess):

    def __init__(self, action, process):
        self.action = action

        def callback(p):
            self.child = p

        self.child = hold(process, callback)

    def transitions(self):
        return { self.action: self.child }

    def bind(self, binding):
        self.child.bind(binding)

def choose_terminal(P,Q):

        term1 = P.terminal()
        term2 = Q.terminal()

        term = term1
        if not term:
            term = term2

        if term1 and term2:
            assert term1 == term2

        return term

class ChoiceProcess(NullProcess):

    def __init__(self, process1, process2):

        def lhs_callback(p):
            self.lhs = p
        self.lhs = hold(process1, lhs_callback)

        def rhs_callback(p):
            self.rhs = p
        self.rhs = hold(process2, rhs_callback)

    def transitions(self):

        lhs = self.lhs.transitions()
        rhs = self.rhs.transitions()

        nondeterministic = set(lhs.keys()).intersection(set(rhs.keys()))

        assert not nondeterministic, 'Non-deterministic operations not supported: %s' % nondeterministic
        lhs.update(rhs)
        return lhs

    def bind(self, binding):
        self.lhs.bind(binding)
        self.rhs.bind(binding)

    def terminal(self):

        return choose_terminal(self.lhs, self.rhs)

class ParallelProcess(NullProcess, Tuplet):
    """A process P||Q where the reduction can take place on one process without altering the state of the other.

    At the moment we aren't allowing internal actions (where P interacts with Q).
    Subclasses Tuplet to avoid infinite recursion."""

    def __init__(self, process1, process2):

        def lhs_callback(p):
            self.lhs = p
        self.lhs = hold(process1, lhs_callback)

        def rhs_callback(p):
            self.rhs = p

        self.rhs = hold(process2, rhs_callback)

        if self.__class__ == ParallelProcess:
            self.post_initialise()

    def transitions(self):

        lhs = self.lhs.transitions()
        rhs = self.rhs.transitions()

        nondeterministic = set(lhs.keys()).intersection(set(rhs.keys()))
        assert not nondeterministic, 'Non-deterministic parallel processes not supported: %s' % nondeterministic

        transitions = {}
        for action, process in lhs.iteritems():
            transitions[action] = ParallelProcess(process, self.rhs)

        for action, process in rhs.iteritems():
            transitions[action] = ParallelProcess(self.lhs, process)

        return transitions

    def bind(self, binding):
        self.lhs.bind(binding)
        self.rhs.bind(binding)

    def terminal(self):

        return choose_terminal(self.lhs, self.rhs)

class Binding(object):

    def __init__(self, entrypoints, defs, specnames = None):
        """Bind together a collection of definitions.

        All of this Binding nonsense is about working around python definition limitations.
        You don't have pointers and you can't forward declare variables, but you can have function definitions including
        references to as yet undefined variables.

        However, method scopes do not include class variables. You can't have:

        class A(object):
            i = 3
            f = lambda: i

        You have to have:

        class A(object):
            i = 3
            f = lambda: A.i

        That doesn't seem like a big deal but it's really annoying when you want to have a clean and readable specification.
        Nor can you work around this by modifying the contents of locals() to import i - you can only do that with globals().

        Hence, if you want a vaguely readable collection of mutually recursive definitions uncluttered by namespace prefixes
        you have to work with globals within a module. But that then makes redefinition a pain -
        and redefinition is important for extending protocols.

        This then is why we have defs and specnames.
        defs is a dict of { name: definition } containing the target definitions.
        specnames is a dict of { definition: name } containing all the specifications and their names.
        Extending the protocol will lead to you having more than one specification with the same name.
        We lookup initial specifications, find their names in specnames, look up their new definitions in defs and then
        re-plug everything back together.
        """

        # map names to definitions
        self.defs = defs
        self.entrypoints = entrypoints

        # work out the name of each spec
        if specnames:
            self.specnames = specnames
        else:
            self.specnames = dict([(v,k) for k,v in self.defs.iteritems()])

        # defs must be invertible, specnames must invert and range of specnames
        # must be domain of defs
        for name, spec in self.defs.iteritems():
            assert (self.specnames[spec] == name), name
        assert (set(self.specnames.values()) == set(self.defs.keys()))

        # map names to created processes
        self.process = {}

        for spec, name in self.specnames.iteritems():
            if self.defs[name] == spec and not is_function(spec):
                self.process[name] = spec

        # if no name for process then
        self.anons = set()

        for f in entrypoints:
            self.bind(f)

    def bind(self, spec):

        def apply(realspec):
            if is_function(realspec):
                process = realspec()
            else:
                process = realspec
            return process

        if spec in self.specnames:
            name = self.specnames[spec]
            if name in self.process:
                return self.process[name]
            else:
                realspec = self.defs[name]
                # realspec != spec means that a process has been redefined
                process = apply(realspec)
                self.process[name] = process
                process.bind(self)
                return process
        else:
            if spec in self.anons:
                return spec
            else:
                self.anons.add(spec)
                process = apply(spec)
                process.bind(self)
                return process

class Model(object):
    """Create a model from some modules.

    The modules contain model specifications.
    That basically means they contain a bunch of functions of the form P = lambda: Q
    where Q is a process of the form:

    NullProcess
    a + Q
    Q1 | Q2
    ParallelProcess(Q1,Q2)
    """

    def __init__(self, entrypoints, *modules, **overrides):

        defs, specnames = self.import_function_defs(*modules)
        for name, spec in overrides.iteritems():
            specnames[spec] = name
            defs[name] = spec

        binding = Binding(entrypoints, defs, specnames)

        for definition in binding.process:
            process = binding.process[definition]
            setattr(self, definition, process)

    def import_function_defs(self, *modules):
        """Import function definitions from a module or modules

        If importing from multiple modules, definitions in later modules replace defs in earlier ones."""

        from types import FunctionType

        defs, specnames = {}, {}
        for m in modules:
            for k, v in m.__dict__.iteritems():
                if is_function(v):
                    defs[k] = v
                    specnames[v] = k
        return defs, specnames

def is_iterable(s):
    try:
        iter(s)
        return True
    except TypeError:
        return False

class Arrow(Tuplet):

    def __init__(self, senders, action, receivers):

        def l(s):
            if isinstance(s, set):
                return s
            elif isinstance(s, str):
                return set([s])
            elif is_iterable(s):
                return set(s)
            assert False, s

        self.senders = l(senders)
        self.action = action
        self.receivers = l(receivers)

        if self.__class__ == Arrow:
            self.post_initialise()

class Router(object):

    def __init__(self, name, arrows):
        ins = [ a for a in arrows if name in a.receivers ]
        outs = [ a for a in arrows if name in a.senders ]


        self.name = name
        self.interior = set([name])
        self.in_default = set([name])
        self.out_default = set()

        self.target = {}

        for arrow in ins:
            self.target[-arrow.action] = arrow.senders

        for arrow in outs:
            self.target[arrow.action] = arrow.receivers

    def __call__(self, action):
        """Allow router to change in a path dependent way.

        We use this behaviour for multi-phase protocols.
        e.g. with novations, after phase1 is complete some of incoming's actions become visible to remaining instead of outgoing."""

        def targets(action):
            try:
                return self.target[action]
            except KeyError:
                if action.is_input():
                    self.target[action] = self.in_default
                elif action.is_output():
                    self.target[action] = self.out_default
                else:
                    assert False, action
                return self.target[action]


        targets = targets(action)

        if action.is_input():
            senders = targets
            return self, ((process.Action(name = action.name, sender = sender), self.interior) for sender in senders)

        elif action.is_output():
            receivers = targets
            act = process.Action(name = action.name, sender = self.name)
            return self, [(act, receivers)]

        assert False, action

class MultiRouter(object):

    def __init__(self, switch, *routers):

        assert len(routers) > 1
        self.router = routers[0]
        self.routers = routers[1:]
        self.switch = switch

    def __call__(self, action):

        r, act_targets = self.router(action)

        if self.switch(action):
            if self.routers[1:]:
                return MultiRouter(self.switch, self.routers), act_targets
            else:
                return self.routers[0], act_targets
        else:
            return self, act_targets

class Process(object):
    """Pre-process class.

    Needs a name before you can create a real process."""

    def __init__(self, P, arrows = None, router = None):
        self.P = P
        self.arrows = arrows
        self.router = router

    def to_process(self, name):

        return AlgebraicProcess(name, self.P, arrows = self.arrows, router = self.router)

class AlgebraicProcess(process.Process):

    def __init__(self, name, P, arrows = None, router = None):

        process.Process.__init__(self, name = name, initial = P, interior = set([name]))

        if router:
            self.router = router
        else:
            arrows = arrows or []
            self.router = Router(name, arrows)

    def transitions(self):

        P = self.initial
        tran = {}

        for action, Q in P.transitions().iteritems():

            router, act_targets = self.router(action)

            for act, targets in act_targets:

                alg = AlgebraicProcess(
                    name = self.name,
                    P = Q,
                    router = router)
                tran[act] = (alg, targets)

        return tran

    def terminal(self):
        t = self.initial.terminal()
        return t

def get_protocol(path):

    prefix = 'chat.protocols.'
    root_protocol = path[0]

    temp_protocol_module = __import__(prefix + root_protocol + ".protocol", globals(), locals(), [ 'protocol'], -1)
    P = temp_protocol_module.__dict__[root_protocol]

    if len(path) > 1:
        for name in path[1:]:
            P = P.history[name].original
    return P

