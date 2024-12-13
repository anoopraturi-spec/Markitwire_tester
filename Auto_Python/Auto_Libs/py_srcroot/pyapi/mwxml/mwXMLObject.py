""" Base class for MarkitWire objects """
from datetime import datetime

class XMLObject(object):
    """Base class for defining classes convertable to XML.
    Provides the following:
    - Construction from keyword arguments directly to members.
    - Conversion to XML string in the correct element order.

    Derived class should provide a class variable "elements" listing
    the content model in the correct order. Only elements present in
    this list will be allowed in the class. If a tuple of (name, class)
    is provided instead of just the name, then objects of that class can be
    passed as non keyword arguments in any order.

    Optionally class variable "root" can be used to define the root
    element name. If root is not defined a document fragment is
    generated rather than well formed XML. This behaviour allows
    XMLObjects to be nested recursively within one another."""

    def __init__(self, *args, **kwargs):
        """Construct from keyword args. Args become elements of the same name."""
        obj_args = [x for x in args if isinstance(x, XMLObject)]
        non_obj_args = [x for x in args if not isinstance(x, XMLObject)]
        for arg in obj_args:
            for e in self.elements:
                if type(e) is tuple and type(arg) == type(e[1]):
                    if e[0] in kwargs:
                        if type(kwargs[e[0]]) is not list:
                            kwargs[e[0]] = [kwargs[e[0]]]
                        kwargs[e[0]].append(arg)
                    else:
                        kwargs[e[0]] = arg
                    continue
        if non_obj_args and not kwargs:
            # Assign args in order of our elements - shortcut for small fragments
            elems = [x for x in self.elements if type(x) is not tuple]
            for v, k in zip(non_obj_args, elems):
                if v is not None:
                    kwargs[k] = v
        for name, value in kwargs.items():
            setattr(self, name, value)
        self.setDefaults()

    def set(self, child):
        for e in self.elements:
            if type(e) is tuple and type(child) == type(e[1]):
                setattr(self, e[0], child)

    def setDefaults(self):
        """ Set any default values in our items, if they have not been set already """
        if hasattr(self, 'defaults'):
            for name, value in self.defaults.items():
                if not hasattr(self, name):
                    setattr(self, name, value)
                if isinstance(getattr(self, name), XMLObject):
                    getattr(self, name).setDefaults()

    def getelements(self):
        def get1st(x):
            return x[0] if type(x) is tuple else x
        return [get1st(x) for x in self.elements]

    def __repr__(self, includeRoot=True):
        return "'%s'" % self.__str__(includeRoot)

    def __str__(self, includeRoot=True):
        """Convert to XML string."""
        return self.toxml()

    def toxml(self, coding='', includeRoot=True):
        """Be compatible with code that uses toxml()"""
        result = ''
        if includeRoot and hasattr(self, 'root'):
            root_attrs = ''
            if hasattr(self, 'root_attributes'):
                root_attrs = ' ' + self.root_attributes
            result += '<%s%s>' % (self.root, root_attrs)
        for i in self.getelements():
            if hasattr(self, i):
                value = getattr(self, i)
                if type(value) not in [list,tuple]:
                    value = [value]
                for val in value:
                    # FIXME: Ideally, if type(val) == dict then any attrs in val should override those
                    # in self.attributes[i]
                    attrs = ''
                    if hasattr(self, 'attributes') and i in self.attributes:
                        attrs = ' ' + ' '.join(map(lambda v: '%s="%s"' % (v[0], v[1]), self.attributes[i].items()))
                    if type(val) == dict:
                        attrs += ' ' + ' '.join(map(lambda v: '%s="%s"' % (v[0], v[1]), [v for v in val.items() if v[0] != 'text']))
                        val = val.get('text', '')
                    if isinstance(val, XMLObject):
                        val = val.toxml('', False) # Nested XMLObject
                    elif type(val) == bool:
                        val = str(val).lower() # Allow True/False -> 'true'/'false'
                    elif isinstance(val, datetime):
                        val = val.strftime('%Y%m%d%H%M%S')
                    result += '<%s%s>%s</%s>' % (i, attrs, str(val), i)
        if includeRoot and hasattr(self, 'root'):
            result += '</%s>' % self.root
        return result

    class BadElement(Exception):
        def __init__(self, name, elements):
            self.name = name
            self.elements = elements

        def __str__(self):
            return 'Element "%s" is not valid in content "%s".' % (self.name, ', '.join(self.elements))

    def __setattr__(self, name, value):
        if (name in self.getelements() or name == 'root'):
            object.__setattr__(self, name, value)
        else:
            raise self.BadElement(name, self.getelements())

    def __eq__(self, other):
        """ Allow comparing fragments """
        try:
            # Compare dicts, if they don't match compare as string since the
            # members may be different types with the same string representation.
            return self.__dict__ == other.__dict__ or self.toxml() == other.toxml()
        except AttributeError:
            return False
