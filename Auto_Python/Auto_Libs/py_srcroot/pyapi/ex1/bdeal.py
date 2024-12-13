from pyapi.ex1.deal import Deal

import logging
import pyapi.ex1.logger

logger = logging.getLogger(__name__)
log = logger.debug


class BDeal(Deal):
    """Wrapper for brokered deal giving access to API calls using
    SW_BrokerDealID."""

    def _getId(self):
        return (self.brokerDealID(), )

    def brokerIdMethod(fun):
        """Decorator for to make methods taking a BrokerDealID as the
        deal identifier."""
        def impl(self, *args):
            return self._wrapAPICall(
                getattr(self.sess, fun.func_name),
                self.__class__._getId,
                *args)

        return impl

    def _getMinorMajorId(self):
        return (self.brokerDealID(), self.pv, self.mv)

    def brokerIdMinorMajorMethod(fun):
        """Decorator to make broker methods taking an SW_BrokerDealID,
        SW_DealMinorVersion and SW_DealMajorVersion as the deal
        identifier."""
        def impl(self, *args):
            return self._wrapAPICall(
                getattr(self.sess, fun.func_name),
                self.__class__._getMinorMajorId,
                *args)

        return impl

    def brokerDealID(self):
        return self.sess.GetBrokerIDfromSwapsWireID(self.tradeId)

    def __str__(self):
        return "%s/%s<%s>" % (self.brokerDealID(), self.pv, self.mv)

    @brokerIdMethod
    def BrokeredDealGetInfo():
        pass

    @brokerIdMethod
    def DealTerminate():
        pass

    @brokerIdMethod
    def GetSwapsWireIDfromBrokerID():
        pass

    @brokerIdMethod
    def DealGetBrokerRevisionNumber():
        pass

    @brokerIdMethod
    def DealGetBrokerContractVersionNumber():
        pass

    @brokerIdMethod
    def BrokeredDealGetRecipientIDs():
        pass

    @brokerIdMethod
    def DealWithdraw():
        pass

    @brokerIdMinorMajorMethod
    def BrokeredDealGetState():
        pass

    @brokerIdMinorMajorMethod
    def BrokeredDealGetXML():
        pass

    @brokerIdMinorMajorMethod
    def BrokeredDealGetRecipientXML():
        pass

    @brokerIdMinorMajorMethod
    def BrokeredDealGetStatusByRecipient():
        pass

    @brokerIdMinorMajorMethod
    def BrokeredDealGetPickupIdentityByRecipient():
        pass

    @brokerIdMinorMajorMethod
    def BrokeredDealGetRejectReasonByRecipient():
        pass

    def makeCriteria(self):
        """For some inexplicable brain dead reason notifications for
        the broker side of deals have side == -1. So, use brokerId instead."""

        result = {
            'brokerId': self.sess.GetBrokerIDfromSwapsWireID(self.tradeId)
            }

        log("makeCriteria: output criteria: %s", result)

        return result

    def info(self, msg=''):
        print msg, self.BrokeredDealGetInfo()
        return self
