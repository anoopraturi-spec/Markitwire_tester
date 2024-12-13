
import re

from core.logs import Logger


class EGUSBaseParty(object):
    def __init__(self, username, role):
        self.log = Logger().get_logger()
        self.username = username
        self.role = role

    def _show_class_details(self):
        self.log.debug(self.__class__.__dict__)


class EGUSBAParty(EGUSBaseParty):
    pass


def get_data_from_party(party, data):
    """

    """
    try:
        return getattr(party, data.lower())
    except AttributeError as e:
        party._show_class_details()
        raise e


def set_data_for_party(party, data, value):
    """
    """
    setattr(party, data.lower(), str(value))


def update_check_with_party_data(check, parameters):
    """

    """
    param_pattern = re.compile('\$party\((.*?)\)#data\((.*?)\)#', re.IGNORECASE)

    while param_pattern.search(check):
        _party = param_pattern.search(check).group(1)
        _data = param_pattern.search(check).group(2)

        # Construct a regex match for the parameter which ignores case
        replace_pattern = re.compile('\$party\({p}\)#data\({d}\)#'.format(p=_party, d=_data), re.IGNORECASE)

        # Replace all occurrences of the parameter in the string
        _value = get_data_from_party(parameters.get_parameter('__{}'.format(_party)), _data)

        check = replace_pattern.sub(_value, check)

    return check
