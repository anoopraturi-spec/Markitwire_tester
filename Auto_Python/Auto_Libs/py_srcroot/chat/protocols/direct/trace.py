from chat.process.process import Action
from chat.process.state import Tuplet
from chat.process.trace import Transition
from chat.process.trace_if import TraceAction, Trace, Traces
import chat.process.factory as factory
import sys

# this is all that is needed to construct raw process
# we mainly need view information to know how to render the raw process
raw_roles = [ 'A', 'B', 'C' ]

class Translator(object):
    """Translate notification test codes (actually who/what/param triples) into model transition keys.

    Imitation requires us to translate raw actions into model actions in order to look up notification states.
    It also requires us to translate model actions back into raw actions in order to calculate notification available actions.

    Note the following areas of fiddliness:

    1) For the tests, pickup = transfer pickup. These are different in the model because they have different visibility. You can see a pickup but not a transfer pickup. In theory you could use the same name as you can never do both at the same time, but this wasn't supported by the algebraic framework and it seems like a good idea anyway to distinguish between two actions that have some different impact on the system.
    2) Affirm with and without changes. These have to be different in the model as you transition to different places depending on which you are doing. Really they are completely different things - accepting vs contesting. You can spot affirm with changes in the notifications tests, but only by looking at the parameters rather than the action name.
    3) Drafts. These further complicate affirms. If sender submits a draft and then affirms, the test code used is again A, rather than S or SA. This means that receiver can sometimes see an A as an initial action. We keep track of SD so we can spot a submit on the sender side (an A) and also release to guess that an A is really an SA on the receiver side.
"""

    initial_actions = set(['S', 'SA', 'SD', 'SPT', 'SPE'])

    class Sides(Tuplet):

        def __init__(self, A, B, C):

            self.A = A
            self.B = B
            self.C = C

            self.post_initialise()

    a_sender_role = Sides(A = 'sender', B = 'receiver', C = 'clearing')
    b_sender_role = Sides(A = 'receiver', B = 'sender', C = 'clearing')
    init_pulled = Sides(A = False, B = False, C = False)
    init_pickup_a = Sides(A = True, B = False, C = False)
    init_pickup_b = Sides(A = False, B = True, C = False)

    class State(Tuplet):

        def __init__(self, category, who, pulled = None, picked_up = None, released = False, draft = False, role = None):

            assert category in Translator.initial_actions
            self.category = category

            assert who in ('A', 'B')
            self.who = who

            if role:
                self.role = role
            else:
                if who == 'A':
                    self.role = Translator.a_sender_role
                else:
                    self.role = Translator.b_sender_role

            self.pulled = pulled or Translator.init_pulled

            if picked_up:
                self.picked_up = picked_up
            elif who == 'A':
                self.picked_up = Translator.init_pickup_a
            else:
                self.picked_up = Translator.init_pickup_b

            self.released = released

            self.draft = draft

            self.post_initialise()

    action =  {
        'P': 'pickup',
        'A': 'affirm',
        # ? '': 'affirmDelta',
        'L': 'pull',
        'W': 'withdraw',
        'J': 'reject',
        'T': 'transfer',
        'M': 'chat',
        'U': 'uniamend',
        # have to spot this case - P used for both pickup and transfer pickup
        # '?': 'transferPickup'
        'R': 'release',
        'K': 'close',
        'SD': 'submitDraft',
        'DU': 'amendDraft',
        'DD': 'deleteDraft' }

    inv_action = dict(
        (translated_action, action) for (action, translated_action) in action.iteritems())
    inv_action['affirmDelta'] = 'A'
    inv_action['transferPickup'] = 'P'

    initial_role = 'sender'

    def __init__(self):

        self.action = Translator.action
        self.inv_action = Translator.inv_action

    def __call__(self, who, what, has_params = False, state = None):

        if what in Translator.initial_actions:
            state = Translator.State(category = what, who = who)

        # cover special case where ASD_AA so first thing B sees is Affirm by A
        # this is going to mean either that AA is the first thing B sees or else
        # or else AA/BA where in released state in which case can infer that there was a draft

        # ugly and bug-prone

        if what == 'A' and (not state and who == 'A' or state and state.released):
            state = Translator.State(category = 'SD', who = who, draft = True)
            
        assert state, '%s not an initial action or no state' % what
        if who not in state.role:
            raise Exception('%s not a recognised role' % s)

        # cannot yet handle SFC submit for clearing
        if what in ('SFC', 'UO'):
            raise Exception('%s not a recognised action' % s)

        def get_model_action(what):
            if what in Translator.initial_actions:
                return 'submit'
            else:
                return self.action[what]

        def is_affirm_with_changes():
            return what == 'A' and has_params

        # observer did get a notification, but we know that in the case of a release by another
        # side it should not see this release in the model. what is happening is that
        # when you release some auto-actions can get kicked off e.g.
        # see OnReleaseComplete() for allocations.cpp
        # this makes it look as if the other side can see the release
        # although it is actually getting e.g. a pickedUp notification
        # for a new version of the trade
        #if who != observing_role and what == 'R':
        #    return None

        model_act = get_model_action(what)
        role = state.role[who]
        transition = Action(name = None, sender = role)
        if what == 'A':
            if state.draft:
                transition = transition(name = 'submit')
                state = state(draft = False)
            elif state.pulled[who]:
                transition = transition(name = 'affirmDelta')
                pulled = state.pulled()
                pulled[who] = False
                state = state(pulled = pulled)
            elif is_affirm_with_changes():
                transition = transition(name = 'affirmDelta')
            else:
                transition = transition(name = 'affirm')
        elif what == 'R':
            transition = transition(name = 'release')
            state = state(released = True)
        elif what == 'P':
            if state.picked_up[who]:
                transition = transition(name = 'transferPickup')
            else:
                transition = transition(name = 'pickup')
                picked_up = state.picked_up()
                picked_up[who] = True
                state = state(picked_up = picked_up)
        elif what == 'L':
            transition = transition(name = 'pull')
            pulled = state.pulled()
            pulled[who] = True
            state = state(pulled = pulled)
        elif what == 'SD':
            transition = transition(name = 'submitDraft')
            state = state(draft = True)
        else:
            transition = transition(name = model_act)

        return state, transition

    def inverse_action(self, state, action):

        if action == 'submit':
            if state.draft:
                return 'A'
            else:
                return state.category
        else:
            return Translator.inv_action[action]

translate = Translator()

import os
dir = os.path.dirname(__file__)
direct_xml = os.path.join(dir, 'direct.xml')

P, path, source, view_name = factory.create('xml:' + direct_xml)
P.project()
PGs = dict((role, P[role]) for role in P)

class Imitator(object):
    """Imitate API actions, but constructing notifications and available actions using the model.

    Stateless (state passed as a parameter) so we can operate on trace trees."""

    class State(object):

        def __init__(self, S, translation_state):

            self.S = S
            self.translation_state = translation_state

    def get_available(self):

        def get_avail(role):

            G = PGs[role].G
            S = self.sources[role]

            avail = [
                action.name for S,T,action in G.edges_iter([S], keys=True) if action.sender == role ]
            
            api_avail = set()
            for a in avail:
                if a not in ('uniamend', 'transfer'):
                    api_avail.add(self.translate.inverse_action(self.state, a))
            
            return api_avail
           
        available = {}

        for who in self.state.role:
            role = self.state.role[who]
            available[who] = get_avail(role)

        return available

    def __call__(self, observing_role, transition, state):
        """Give us a raw transition and we will give it back to you but with notifications and available actions supplied by the model."""

        translation_state = state and state.translation_state

        what_params = transition.name.split('(')
        what, has_params = what_params[0], len(what_params) > 1

        new_translation_state, action = translate(transition.sender, what, has_params, translation_state)

        # who is looking at this in terms of the model
        model_role = new_translation_state.role[observing_role]

        # where are we in the model
        # state reset by transition to new workflow
        # this is a hack we should pick a new workflow at this point
        # but at the moment we are relying on the fact that only one
        PG = PGs[model_role]
        G = PG.G
        if not translation_state or what in Translator.initial_actions or translation_state.released and what == 'A':
            # covers 2 cases at the moment
            # what is an initial action OR
            # a draft (which is seen as an affirm)
            S = PG.initial
        else:
            S = state.S

        # if we perform the translated action, what transition do we follow in the model
        def get_transition(G, S, action):

            for S, T, key, data in G.edges_iter([S], keys=True, data=True):
                if action == key:
                    return S, T, key, data
            raise KeyError(action)

        S, T, _, data = get_transition(G, S, action)

        new_state = Imitator.State(T, new_translation_state)

        tr = new_translation_state.role
        receivers = set([ r for r in tr if tr[r] in data['receivers'] ])
        return Transition(
            action.name,
            action.sender,
            receivers = receivers,
            notifications = data.get('notifications', [])), new_state

imitate = Imitator()
