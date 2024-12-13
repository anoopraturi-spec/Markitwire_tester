import swig_pyapi
import mw_entity_type
from core import utils
from core.logs import logged


@logged()
def deal_accept_notification(deal_params):
    """ Generate a notification check for the DealAccept api function. """

    if deal_params['PrivateProcessState'] in ['Released', 'Done']:
        return 'newStateStr=Done'
    else:
        return 'newStateStr=Accepted'


@logged()
def deal_accept_affirm_notification(deal_params):
    """ Generate a notification check for the DealAcceptAffirm api function. """

    if 'Done' in deal_params['PrivateProcessState'] or 'Released' in deal_params['PrivateProcessState']:
        return 'newStateStr=Done'
    else:
        if 'PrimaryAgree' not in deal_params['Action'] and 'Pending' in deal_params['PrivateProcessState']:
            return 'newStateStr=Accepted'
        else:
            return 'newStateStr=PrimaryAgree'


@logged()
def deal_affirm_notification(user_type, deal_params):
    """ Generate a notification check for the DealAffirm api function. """

    if 'Released' in deal_params['PrivateProcessState']:
        return 'newStateStr=Released'
    elif 'Done' in deal_params['PrivateProcessState']:
        return 'newStateStr=Done'
    else:
        if 'PrimaryAgree' not in deal_params['Action'] and 'Pending' in deal_params['PrivateProcessState']:
            return 'newStateStr=Affirm'
        else:
            return 'newStateStr=PrimaryAgree'


@logged()
def deal_pickup_notification(pre_pickup_deal_state):
    """ Generate a notification check for the DealPickup api function. """

    if pre_pickup_deal_state == swig_pyapi.SWDS_IncomingTransfer:
        return 'newStateStr=TransferPickUp'
    else:
        return 'newStateStr=PickedUp'


@logged()
def submit_novation_notification(menu_user_type, deal_params):
    """ Generate a notification check for the SubmitNovation api function. """

    if menu_user_type.lower() in ['remaining', 'incoming']:
        return 'privateVer=1;contractState=New-Novated'
    if 'Partial' in deal_params['ContractState']:
        return 'privateVer=1;contractState=Novated-Partial'
    if 'New-Novated' in deal_params['ContractState']:
        return 'privateVer=1;contractState=New-Novated'
    else:
        return 'privateVer=1;contractState=Novated'


@logged()
def notification_support(function_name):
    return function_name in ['DealPickup',
                             'DealRelease',
                             'SubmitNewDirectDeal',
                             'SubmitNewBrokeredDealEx',
                             'SubmitNewPrimeBrokerDeal',
                             'SubmitCancellation',
                             'SubmitPostTradeEvent',
                             'SubmitNovation',
                             'DealAccept',
                             'DealWithdraw',
                             'DealAcceptAffirm',
                             'DealAffirm',
                             'DealTransfer',
                             'ReSubmitNewBrokeredDealEx',
                             'DealAcknowledge']


@logged()
def update_notification_check_names(checks):
    """ Convert historic notification check naming to current notification check naming. """

    conversions = {'bid': 'brokerId',
                   'swid': 'dealId',
                   'cv': 'majorVer',
                   'iv': 'minorVer',
                   'pv': 'privateVer',
                   'pdvh': 'prevDVH',
                   'ns': 'newState',
                   'nss': 'newStateStr',
                   'cs': 'contractState',
                   'prd': 'productType'}
    
    for key in conversions:
        checks = utils.rename_dictionary_key(checks,key,conversions[key])
    
    return checks


@logged()
def update_notification_check_types(checks):
    """ Update the types of notification check values to those required by the api. """

    for key in checks:
        if key in ['majorVer', 'minorVer', 'privateVer', 'newState']:
            checks[key] = int(checks[key])
        elif key == 'dealId':
            checks[key] = long(checks[key])
    
    return checks