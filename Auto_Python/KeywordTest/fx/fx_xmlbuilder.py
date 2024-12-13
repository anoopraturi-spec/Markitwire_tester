__author__ = 'apurv.gupta'

from core.logs import Logger, logged
from fx_xml_message import FXXMLMessage



@logged()
class FXOEXMLBuilder(object):
    """
    Class for building XML messages and operations on them.
    Methods are defined as _makemsg_{type}_{status} - allows us to control what gets done in each msg type
    """
    def __init__(self):
        """
        Initialisation method
        """
        self.log = Logger().get_logger()

    def _makemsg_deal_unconfirmed(self, starting_from_=None, msg_updates_=None, **kwargs):
        """
        constructs XML message for Deal Unconfirmed
        """
        self.log.debug('starting from msg: {s}'.format(s=starting_from_))
        if kwargs:
            # kwargs allow the _makemsg_... methods to accept different arguments.
            self.log.debug('extra args = {}'.format(kwargs))

        currency_details = kwargs['CurrencyDetails'] if 'CurrencyDetails' in kwargs else None
        exercise_style = kwargs['ExerciseStyle'] if 'ExerciseStyle' in kwargs else None
        cut_details = kwargs['CutDetails'] if 'CutDetails' in kwargs else None

        message = FXXMLMessage(starting_from_)
        message.set_status('Unconfirmed')

        if currency_details:
            put_currency, call_currency, premium_currency = message.get_currency_details(currency_details)
            message.set_putcall_details('putamount', message.generate_unique_notional(), put_currency)
            message.set_putcall_details('callamount', message.generate_unique_notional(), call_currency)
            if message.has_node('//fpml:fxOption/fpml:premium'):
                message.set_premium_details(currency=premium_currency)
            if exercise_style:
                message.set_exercise_details(exercise_style, cut_details)

        return message.print_xml()

    def make_xml_message(self, type_=None, status_=None, starting_from_=None, msg_updates_=None, **kwargs):
        # Make sure type, status and starting_from is not None.
        type_ = type_.lower()
        status_ = status_.lower()
        try:
            self.__init__()
            return getattr(self, '_makemsg_{t}_{s}'.format(t=type_, s=status_))(starting_from_=starting_from_,
                                                                                msg_updates_=msg_updates_,
                                                                                **kwargs)

        except AttributeError as e:
            self.log.error('ERROR: _makemsg_{t}_{s}() not found in FXOEXMLBuilder class'.format(t=type_, s=status_))
            raise Exception('ERROR: _makemsg_{t}_{s}() not found in FXOEXMLBuilder class'.format(t=type_, s=status_))


if __name__ == '__main__':
    fxoe = FXOEXMLBuilder()
    #  One function call to get the xml we want.
    deal_unconfirmed_xml = fxoe.make_xml_message(type_='Deal',
                                status_='Unconfirmed',
                                starting_from_=r'n:\Perforce\testing\MarkitWire_QTP\TradeData\FXOE\FX Option\FXOption_Unconfirmed.xml',
                                CurrencyDetails=None,
                                ExerciseStyle='European',
                                CutDetails=None)