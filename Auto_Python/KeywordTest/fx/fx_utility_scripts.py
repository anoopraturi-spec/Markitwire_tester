__author__ = 'Stephen.Swannell'

from core.parameters import Parameters
from core.utils import path_join
from fx_mq_user import FXMQInterface
from fx_community import FXCommunity

def read_all_messages_from_queue():
    """
    """

    user = 'DSMatch'
    parameters = Parameters()
    parameters.add_parameter('BasePath', r'N:\Perforce\Testing\MarkitWire_QTP')
    user_mapping = path_join(parameters.get_parameter('BasePath'), 'TestUserMappings', 'FXOE', 'FXOE_UserMap1.txt')
    parameters.add_parameter('UserMapping', user_mapping)
    parameters.add_parameter('mqsetup', r'N:\Perforce\testing\MarkitWire_QTP\SupportFiles\FX\MQSetup\QA2_MQSetup.ini')

    parameters.add_parameter('FXService', 'OptionsExercise')
    parameters.add_parameter('platform', 'FX-QA2')

    community = FXCommunity(filename=None, parameters=parameters)

    vendor_out = FXMQInterface(user, community, '', parameters, '')
    vendor_out.Login(user, ResponseSection='FXOE-VendorOutput')
    vendor_out.CheckResponse(user, DealId='12345')


if __name__ == '__main__':
    read_all_messages_from_queue()