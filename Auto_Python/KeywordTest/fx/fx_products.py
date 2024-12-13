__author__ = 'Stephen.Swannell'


fx_products = {
    'fxdigitaloption': {
        'product_name': 'fxdigitaloption',
        'product_code': 'fxdo',
        'trade_tag':    'fxDigitalOption'
    },
    'fxbarrieroption': {
        'product_name': 'fxbarrieroption',
        'product_code': 'fxbo',
        'trade_tag':    'fxOption'
    },
    'fxvanillaoption': {
        'product_name': 'fxvanillaoption',
        'product_code': 'fxvo',
        'trade_tag':    'fxOption'
    },
    'fxforward': {
        'product_name': 'fxforward',
        'product_code': 'fxf',
        'trade_tag':    'fxSingleLeg'
    },
    'fxndbarrieroption': {
        'product_name': 'fxndbarrieroption',
        'product_code': 'fxndbo',
        'trade_tag':    'fxOption'
    },
    'fxndf': {
        'product_name': 'fxndforward',
        'product_code': 'fxndf',
        'trade_tag':    'fxSingleLeg'
    },
    'fxndforward': {
        'product_name': 'fxndforward',
        'product_code': 'fxndf',
        'trade_tag':    'fxSingleLeg'
    },
    'fxoption': {
        'product_name': 'fxoption',
        'product_code': 'fxo',
        'trade_tag':    'fxOption'
    },
    'fxnondeliverableoption': {
        'product_name': 'fxnondeliverableoption',
        'product_code': 'fxndo',
        'trade_tag':    'fxOption'
    },
    'fxndvanillaoption': {
        'product_name': 'fxndvanillaoption',
        'product_code': 'fxndvo',
        'trade_tag':    'fxOption'
    },
    'fxnds': {
        'product_name': 'fxndswap',
        'product_code': 'fxnds',
        'trade_tag':    'fxSingleLeg'
    },
    'fxswap': {
        'product_name': 'fxswap',
        'product_code': 'fxs',
        'trade_tag': 'fxSingleLeg'
    },
    'fxspot': {
        'product_name': 'fxspot',
        'product_code': 'fxspot',
        'trade_tag': 'fxSingleLeg'
    },
    'fxndswap': {
        'product_name': 'fxndswap',
        'product_code': 'fxnds',
        'trade_tag':    'fxSingleLeg'
    },
}
fx_product_types = {
    'straddle': 'straddle',
    'ndswap': 'ndswap',
    'fxnds':'fxnds',
    'fxswap':'fxswap',
    'fxspot':'fxspot',
    'fxndswap':'fxndswap'
}


def get_standard_product_name(product):
    """
    Returns the standardised format of the supplied product name
    """
    return fx_products[product.lower()]['product_name']


def get_standard_product_type(type_):
    """
    Returns the standardised format of the supplied product type
    """
    return fx_product_types[type_.lower()]


def get_standard_product_code(product):
    """
    Returns the product code of the supplied product in a standardised format
    """
    return fx_products[product.lower()]['product_code']


def get_standard_trade_tag(product):
    """
    Returns the trade tag of the supplied product in a standardised format
    """
    return fx_products[product.lower()]['trade_tag']
