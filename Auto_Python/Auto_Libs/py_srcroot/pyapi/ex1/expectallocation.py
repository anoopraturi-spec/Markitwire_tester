from expectation import Expectation
from notifications import AllocPattern


class ExpectAllocation(Expectation):
    def __ini__(self, deal, *criteria, **kwargs):
        super(ExpectAllocation, self).__init__(deal, *criteria, **kwargs)

    def _get(self, ntf, **kwargs):
        """Take a notifcation off the queue."""

        result = self.deal.dealFromNotification(
            self.deal.sess, AllocPattern().dealCriteria(self.deal), **kwargs)
        #
        # We only use this form of get for the very first
        # notification. After this we're just a normal expectation.
        #
        self.__class__ = Expectation
        return result
