from chat.process.view import View, Order

order = Order(
    roles = [ 'prime', 'A', 'B', 'core', 'aux' ],
    actions = [ 'submit', 'pickup', 'accept', 'affirm', 'release', 'affirmDelta', 'pull', 'rejectDK', 'requestRevision', 'rejectPB', 'reject', 'withdraw', 'continueNew', 'close' ])

colors = {
    'primebroker.prime': 'green',
    'primebroker.prime.core': 'green',
    'primebroker.prime.aux': 'grey',
    'primebroker.A': 'red',
    'primebroker.A.core': 'red',
    'primebroker.A.aux': 'grey',
    'primebroker.B': 'blue',
    'primebroker.B.core': 'blue',
    'primebroker.B.aux': 'grey' }

weights = {
    'submit': 150,
    'continueNew': 150,
    'pickup': 300,
    'accept': 300,
    'rejectPB': 0,
    'requestRevision': 0,
    'affirm': 150,
    'release': 150,
    'affirmDelta': 50,
    'pull': 0,
    'reject': 0,
    'withdraw': 0,
    'close': 150 }

view = View(order = order, colors = colors, weights = weights, role_weight = 50)

