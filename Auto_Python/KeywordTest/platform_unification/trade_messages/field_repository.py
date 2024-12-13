from core.logs import Logger, logged
from core.utils import AutoAssertionError


# common field repository

# TODO: Products/FpML Versions

# Future consider JSON


class AttrDict(dict):
    def __init__(self, *args, **kwargs):
        super(AttrDict, self).__init__(*args, **kwargs)
        self.__dict__ = self


class FieldObject(object):
    def __init__(self, field_data):
        for key in field_data:
            setattr(self, key.lower(), field_data[key])


class FieldRepository(object):
    def __init__(self, field_list=None):
        self.log = Logger().get_logger()
        self.fields = AttrDict()
        if field_list:
            self.load_fields(field_list)

    def field_factory(self, field_data):
        return FieldObject(field_data)

    def load_fields(self, field_list):
        fields = map(self.field_factory, field_list)
        for field_ in fields:
            self.fields.update({field_.field_name.lower(): field_})

    def check_field_name(self, field_name):
        if field_name.lower() in self.fields:
            return True
        return False

    def get_field_object(self, field_name):
        try:
            return getattr(self.fields, field_name.lower())
        except AttributeError as e:
            self.log.error('Field {} not found in field repository'.format(field_name))
            raise e

    def get_field_attr(self, field_name, attr):
        try:
            return getattr(self.get_field_object(field_name), attr)
        except AttributeError as e:
            self.log.error('Attribute {} not found for field {} in field repository'.format(attr, field_name))
            raise e

    def get_field_xpath(self, field_name):
        return self.get_field_attr(field_name, attr='xpath')


def integrity_checks():
    example_fields = [
        {'field_name': 'notional', 'xpath': '//xml/notional', 'json': '//data'},
        {'field_name': 'currency', 'xpath': '//xml/currency'}
    ]
    f_repo = FieldRepository()
    f_repo.load_fields(example_fields)

    # check existing field exists
    assert f_repo.check_field_name(field_name='currency') == True

    # check non-existant field doesn't exist
    assert f_repo.check_field_name(field_name='abfhdbfd') == False

    # check returned xpath value of existing field
    assert f_repo.get_field_xpath(field_name='notional') == '//xml/notional'

    # check return value of xpath of non-existent field
    assert f_repo.get_field_xpath(field_name='dsfdsfs') == False


