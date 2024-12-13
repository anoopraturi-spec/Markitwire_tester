from nose.tools import istest
from platform_unification.common.base import FunctionalLevelBase
from platform_unification.common.env_config import env_config


@istest
class ReadAllMQMessages(FunctionalLevelBase):
    def __init__(self):
        super(ReadAllMQMessages, self).__init__()

    @istest
    def store_all_mq_messages(self):
        """
        """
        try:
            env_config.message_store_base_path = r'\\filerc-wyn\robots\Unification\MQMessages'
            self.wmq.store_all_messages(initial_delay=0, retry=7)
        except Exception as exc:
            print exc
            raise exc
