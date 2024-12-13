from ddt import DATA_ATTR, UNPACK_ATTR, feed_data, is_trivial
import re
from platform_unification.trade_messages.trade_messages import get_product, get_fpml_version
import copy
import random


def mk_test_name(name, value, index=0):
    """
    Generate a new name for a test case.

    It will take the original test name and append an ordinal index and a
    string representation of the value, and convert the result into a valid
    python identifier by replacing extraneous characters with ``_``.

    We avoid doing str(value) if dealing with non-trivial values.
    The problem is possible different names with different runs, e.g.
    different order of dictionary keys (see PYTHONHASHSEED) or dealing
    with mock objects.
    Trivial scalar values are passed as is.

    A "trivial" value is a plain scalar, or a tuple or list consisting
    only of trivial values.
    """

    if not is_trivial(value):
        test_name = "{0}_{1}".format(name, index + 1)
        if 'tradeIndex' in value:
            test_name += '_tradeIndex[{}]'.format(value['tradeIndex'])
        if 'dataIndex' in value:
            test_name += '_dataIndex[{}]'.format(value['dataIndex'])
        return test_name
    try:
        value = str(value)
    except UnicodeEncodeError:
        # fallback for python2
        value = value.encode('ascii', 'backslashreplace')
    test_name = "{0}_{1}_{2}".format(name, index + 1, value)
    return re.sub('\W|^(?=\d)', '_', test_name)


def add_test(cls, test_name, func, *args, **kwargs):
    """
    Add a test case to this class.

    The test will be based on an existing function but will give it a new
    name.

    """
    t_func = feed_data(func, test_name, *args, **kwargs)
    # get product
    product = get_product(args)
    fpml_version = get_fpml_version(args)
    setattr(t_func, 'product', product)
    setattr(t_func, 'fpmlVersion', fpml_version)
    setattr(t_func, 'original_testname', func.func_name)
    setattr(cls, test_name, t_func )


def matching_data(cls):
    """
    Class decorator for subclasses of ``unittest.TestCase``.

    Apply this decorator to the test case class, and then
    decorate test methods with ``@data``.

    For each method decorated with ``@data``, this will effectively create as
    many methods as data items are passed as parameters to ``@data``.

    The names of the test methods follow the pattern
    ``original_test_name_{ordinal}_{data}``. ``ordinal`` is the position of the
    data argument, starting with 1.

    For data we use a string representation of the data value converted into a
    valid python identifier.  If ``data.__name__`` exists, we use that instead.

    For each method decorated with ``@file_data('test_data.json')``, the
    decorator will try to load the test_data.json file located relative
    to the python file containing the method that is decorated. It will,
    for each ``test_name`` key create as many methods in the list of values
    from the ``data`` key.

    """
    for name, func in list(cls.__dict__.items()):
        if hasattr(func, DATA_ATTR):
            for i, v in enumerate(getattr(func, DATA_ATTR)):
                test_name = mk_test_name(name, getattr(v, "__name__", v), i)
                if hasattr(func, UNPACK_ATTR):
                    if isinstance(v, tuple) or isinstance(v, list):
                        add_test(cls, test_name, func, *v)
                    else:
                        # unpack dictionary
                        add_test(cls, test_name, func, **v)
                else:
                    add_test(cls, test_name, func, v)
            delattr(cls, name)
    return cls


class DataCombinations(object):
    # class for combining sample trades with matching data in all combinations
    def __init__(self, trades_, data_):
        self.trades_ = copy.deepcopy(trades_)
        self.data_ = copy.deepcopy(data_)
        a = dict()
        def return_updated_copy(x, y):
            if y:
                x.update(y)
            return x.copy()

        if self.data_ and self.trades_:
            self.combinations = [return_updated_copy(a, b) for a in self.trades_ for b in self.data_]
        elif self.data_ and not self.trades_:
            self.combinations = [return_updated_copy(a, None) for a in self.data_]
        elif self.trades_ and not self.data_:
            self.combinations = [return_updated_copy(a, None) for a in self.trades_]


def generate_deal_rate(decimal_places=8):
    """
    Positive number. 8 whole numbers and 8 decimals(configurable).
    Generates value for DealRate and StrikePrice
    """
    if decimal_places == 4:
        return float("{0:.4f}".format(random.uniform(1, 99999999)))
    return float("{0:.8f}".format(random.uniform(1, 99999999)))