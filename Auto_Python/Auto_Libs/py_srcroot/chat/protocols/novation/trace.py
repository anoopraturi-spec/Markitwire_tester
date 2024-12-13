from chat.process.trace_if import TraceAction
from chat.protocols.direct.trace import DirectTranslator
from chat.process.trace import ModelTranslationError

# the test traces do not contain an action for the initial novation
# add one to make consistent with direct trade - which includes the initial submit
novation_trace_action = TraceAction(
    'O',
    'N',
    [],
    { 'O': ['N'], 'I': [], 'R': [] },
    {'I': [{}], 'O': [{}], 'R': [{}]})

class NovationTranslator(DirectTranslator):

    action = {
        'N': 'novate',
        'F': 'amendFee',
        'A4': 'affirmDelta'
        }

    action.update(DirectTranslator.action)

    inv_action = dict((t, a) for (a,t) in action.iteritems())
    inv_action.update(DirectTranslator.inv_action)

    role = { 'O': 'outgoing', 'I': 'incoming', 'R': 'remaining' }
    inv_role = dict((translated_role, role) for (role, translated_role) in role.iteritems())
    initial_role = 'outgoing'

    def __init__(self):

        self.action = NovationTranslator.action
        self.inv_action = NovationTranslator.inv_action
        self.role = NovationTranslator.role
        self.inv_role = NovationTranslator.inv_role
        self.initial_role = NovationTranslator.initial_role

        self.init_state(self.initial_role)

    def init_state(self, role):

        DirectTranslator.init_state(self, role)

        self.assignmentFeeAgreed = False
        self.earlyAffirm = False

    def to_model(self, action, observing_role = None):

        res = DirectTranslator.to_model(self, action, observing_role)
        if not res:
            return None

        tran, receivers, transition_data = res
        if not self.assignmentFeeAgreed:
            if tran.sender == 'remaining':
                if tran.name == 'affirm':
                    # steer clear of handling early affirms
                    tran = tran(action = 'earlyAffirm')
                    self.earlyAffirm = True
                    raise ModelTranslationError(action)
                elif tran.name == 'pull':
                    tran = tran(action = 'earlyPull')
                    self.earlyAffirm = True
            elif tran.name == 'affirm':
                tran.assignmentFeeAgreed = True
            elif tran.name == 'affirmDelta':
                self.earlyAffirm = False

        return tran, receivers, transition_data

    def translate(self, trace, observing_role):

        def add_novation_action_if_missing(trace):

            if not trace.actions:
                return

            action = trace.actions[0]
            what = action.what
            if action.what != 'N':
                trace.actions = [ novation_trace_action ] + trace.actions

        add_novation_action_if_missing(trace)
        return super(NovationTranslator, self).translate(trace, observing_role)


#             # we need to create an extra edge to hold the notifications which will be sent on
#             # behalf of remaining
#             if assignmentFeeAgreed and earlyAffirm:
#                 trans.append(Transition(role = 'remainingProxy', action = 'affirm'))
#                 earlyAffirm = False

translator = NovationTranslator
