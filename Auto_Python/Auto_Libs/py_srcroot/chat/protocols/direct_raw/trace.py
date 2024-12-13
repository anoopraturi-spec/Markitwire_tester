from chat.process.state import Notification
from chat.process.process import Action
from chat.process.trace import Translation

# temporary bodge
def notification_name(number):
    
    nmap = {
        4 : 'AwaitingCptyAction',
        6 : 'AwaitingMyAction',
        8 : 'AffirmedDeal',
        10 : 'AwaitingAcknowledgement',
        14 : 'PendingDirectDealWithMe',
        15 : 'PendingDirectDealWithCpty',
        18 : 'IncomingTransfer',
        35 : 'DealUpdated' }
        
    return nmap[number]
    
class FakeTranslator(object):

    """This is a do-nothing translator.

    Used for viewing notifications tests directly."""

    role = dict((r,r) for r in ('A' , 'B', 'C'))

    def to_model(self, trace_action, observing_role):

        who = trace_action.who
        notifications = trace_action.notifications
        observer_notifications = notifications[observing_role]
        if who != observing_role and not observer_notifications:
            return None

        # what has to include parameters
        what = trace_action.what
        if trace_action.params:
            params = ','.join(trace_action.params)
            what = '%s(%s)' % (what,params)

        key = Action(name = what, sender = trace_action.who)
        receivers = set(who for who in notifications if notifications[who])
        
        if who in receivers:
            receivers.remove(who)

        transition_data = {}

        notifications = [ Notification(name = notification_name(n['newState'])) for n in trace_action.notifications[who] ]

        transition_data = { 'notifications' : notifications }

        return key, receivers, transition_data

    def translate(self, trace, observing_role):

        translations = []

        for action in trace.actions:

            res = self.to_model(action, observing_role)
            if res:

                transition, receivers, transition_data = res

                translations.append(Translation(trace, action, transition, receivers, transition_data))

        return translations

translator = FakeTranslator
