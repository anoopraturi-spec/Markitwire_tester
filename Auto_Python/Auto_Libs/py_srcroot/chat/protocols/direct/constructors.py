"""A bunch of transformations on process graphs.

These transformations are butt-ugly and much more verbose than the process algebra descriptions.

Also, the order in which the transformations is applied is significant. This is not an issue with the process algebra where behaviours are composed with a commutative operation (parallel operation).

However, I have found it difficult to make the process algebras match the real system for the more complex protocls, and find that every time I have to tweak the behaviour it takes ages to reconcile the amended algebra.

The problems are that:
- small changes to the algebra make a large change to the system (that's part of their expressive nature of course and not a stopper in itself)
- I've never come up with a really satisfactory way of binding visibility (the receiver set) to the transitions in the algebra. In multi-phase protocols where visibility changes, this can become very fiddly to manage. Again, getting it wrong leads to very different protocols.
- Changing the structure of the hierarchy requires the visibility to be changed. Again, this takes a while to do and getting it wrong leads to completely different protocols.

My feeling is that, if I as author can take a long time to get things working then this is only going to be more of an issue for anyone else. The last thing I want is another Mark Pascal where people spend all their time reasoning about something that they would rather not have to deal with. Therefore, I am working with something which is at the heart of the whole idea - namely concrete process graphs. These are easy to explain because they are easy to visualise.

There is only ever one possible action from the initial state (trade submission) so it is never affected by the transformations below.

Committed / Uncommitted state - we partition states into the following three types:
- initial
- committed
- uncommitted

A state is uncommitted iff there is more than one reachable terminal state and it isn't the initial state.
A state is committed iff it isn't committed and it isn't initial. In practice, committed states are terminal states or else states just before terminal states where a close or a release happens.
"""

from chat.process.process import Action, Process, generate

def is_terminal(P, s):

    return 'terminal' in P.G.node[s]

def is_initial(P, s):

    return s == P.initial

def is_committed(P, s):

    if is_initial(P, s):
        return False

    if is_terminal(P, s):
        return True

    return any (action.name in ('close', 'release') for _,_,action in P.G.edges_iter(s, keys=True))

def is_uncommitted(P, s):

    return not is_initial(P, s) and not is_committed(P, s)

def nodes_where(P, pred):

    return (s for s in P.G.nodes_iter() if pred(P,s))

def uncommitteds(P):

    return nodes_where(P, is_uncommitted)

def Chat(Ps):

    names = set(Ps)

    for name in names:
        P = Ps[name]
        others = names - set([name])
        initial = P.initial
        terms = list(P.terminals())
        external = set([initial] + terms)
        internal = [ u for u in P.G.nodes_iter() if u not in external ]
        outgoing_action = Action(name = 'chat', sender = P.name)
        incoming_actions = [Action(name = 'chat', sender = s) for s in others]

        # in the middle of a protocol everyone can chat
        for s in internal:
            P.add_transition(s, s, action = outgoing_action, receivers = others)

            for incoming_action in incoming_actions:
                P.add_transition(s, s, action = incoming_action, receivers = P.interior)

        # at 'good' terminals, others could potentially be chatting
        for s in terms:
            if P.G.node[s]['terminal'] == 'good':

                for incoming_action in incoming_actions:
                    P.add_transition(s, s, action = incoming_action, receivers = P.interior)

    return Ps

def new_node(P):

    return max(int(x) for x in P.G.nodes_iter()) + 1

def Reject(Ps):
    """Someone can reject iff they can pickup."""
    names = set(Ps)

    def reject(P):

        rejects = []
        rejecteds = []
        reject_node, rejected_node = 0, 0

        me = P.name

        for s in P.G.nodes_iter():

            for u,v,action, data in P.G.edges_iter(s, keys=True, data=True):
                if action.name == 'pickup':
                    store = s, action, data['receivers']
                    if action.sender == me:
                        rejects.append(store)
                    else:
                        rejecteds.append(store)

        if not rejecteds and not rejects:
            return

        if rejecteds:
            rejected_node = new_node(P)
            reject_node = rejected_node + 1

            P.add_state(rejected_node)
            P.add_state(reject_node, terminal = 'bad')

            P.add_transition(
                rejected_node,
                reject_node,
                action = Action(name = 'close', sender = me),
                receivers = set())
        elif rejects:
            reject_node = new_node(P)
            P.add_state(reject_node, terminal = 'bad')

        def join_to(target, rejs):

            for s, pickup, receivers in rejs:
                P.add_transition(
                    s,
                    target,
                    Action(name = 'reject', sender = pickup.sender),
                    receivers = receivers)

        join_to(rejected_node, rejecteds)
        join_to(reject_node, rejects)

    for name in names:
        reject(Ps[name])

    return Ps

def Withdraw(Ps):
    """You can withdraw provided that:
    - you can't pick up (then you would be rejecting)
    - you aren't committed

    - another role can potentially withdraw provided that:
    - they aren't committed.

    Notice that another role might have both withdraw and reject transitions available from the same state because there is not enough information in my graph to know if the other side HAS already picked up (pickups by other sides will be shown as reflexive edges).
    """

    names = set(Ps)

    def withdraw(P):

        withdraws = []
        withdraw_closes = []
        withdraw_node, withdrawn_node = 0, 0

        me = P.name
        moi = set([me])
        others = names - moi

        for s in uncommitteds(P):

            pickupers = set(
                action.sender for _,_,action in P.G.edges_iter(s,keys=True) if action.name == 'pickup')

            i_can_pickup = me in pickupers

            if not i_can_pickup:
                withdraws.append((s, me, others))

            for name in others:
                if name in pickupers:
                    withdraws.append((s, name, moi))
                else:
                    withdraw_closes.append((s, name, moi))

        if not withdraws and not withdraw_closes:
            return

        if withdraw_closes:
            withdrawn_node = new_node(P)
            withdraw_node = withdrawn_node + 1

            P.add_state(withdrawn_node)
            P.add_state(withdraw_node, terminal = 'bad')

            P.add_transition(
                withdrawn_node,
                withdraw_node,
                action = Action(name = 'close', sender = me),
                receivers = set())

        elif withdraws:
            withdraw_node = new_node(P)
            P.add_state(withdraw_node, terminal = 'bad')

        def join_to(target, wds):

            for s, sender, receivers in wds:
                P.add_transition(
                    s,
                    target,
                    action = Action(name = 'withdraw', sender = sender),
                    receivers = receivers)

        join_to(withdrawn_node, withdraw_closes)
        join_to(withdraw_node, withdraws)

    for name in names:
        withdraw(Ps[name])

    return Ps
