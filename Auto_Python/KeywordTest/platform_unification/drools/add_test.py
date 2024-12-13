from ddt import DATA_ATTR, add_test, data

def ddt_drools(cls):
    """
    Class decorator for subclasses of ``unittest.TestCase``.

    Apply this decorator to the test case class, and then
    decorate test methods with ``@data``.

    For each method decorated with ``@data``, this will effectively create as
    many methods as data items are passed as parameters to ``@data``.
    """
    for name, func in list(cls.__dict__.items()):
        if hasattr(func, DATA_ATTR):
            for i, v in enumerate(getattr(func, DATA_ATTR)):
                test_name = my_test_name(name, getattr(v, "__name__", v))
                add_test(cls, test_name, func, v)
            delattr(cls, name)
    return cls


def my_test_name(name, value):
    """ Generate a new name for a test case. """

    test_name = "{0}_{1}".format(name, value)
    return test_name