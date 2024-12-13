from chat.process.view import View, Order

order = Order(
    roles = [ 'broker', 'A', 'B', 'core', 'aux', 'transfer', 'Aaux', 'Baux' ],
    actions = [ 'submit', 'pickup', 'accept', 'acceptComplete', 'affirm', 'release', 'affirmDelta', 'pull', 'rejectDK', 'requestRevision', 'resubmit', 'terminate', 'reject', 'withdraw', 'close', 'transfer', 'transferPickup', 'chat', 'uniamend' ])

colors = {
    'brokered.broker': 'red',
    'brokered.broker.core': 'red',
    'brokered.broker.Aaux': 'green',
    'brokered.broker.Baux': 'blue',
    'brokered.broker.transfer': 'pink',
    'brokered.A': 'green',
    'brokered.A.core': 'green',
    'brokered.A.transfer': 'springgreen',
    'brokered.B': 'blue',
    'brokered.B.core': 'blue',
    'brokered.B.transfer': 'steelblue' }

weights = {
    'submit': 150,
    'pickup': 300,
    'accept': 300,
    'acceptComplete': 150,
    'acceptAffirm': 50,
    'rejectDK': 0,
    'requestRevision': 0,
    'resubmit': 150,
    'terminate': 0,
    'affirm': 150,
    'release': 150,
    'affirmDelta': 50,
    'pull': 0,
    'reject': 0,
    'withdraw': 0,
    'close': 150,
    'transfer': 0,
    'transferPickup': 0,
    'chat': 0,
    'uniamend': 0 }

view = View(order = order, colors = colors, weights = weights, role_weight = 50)

