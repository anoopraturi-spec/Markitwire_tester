__author__ = 'rohan.mehta'

import time
from core.logs import logged
from core.oracle import OracleConnection
from fx.fx_xml_message import FXXMLMessage
from core import utils
import csv


class FXDatabaseConnection(OracleConnection):

    @logged()
    def __init__(self, database, parameters, username='fxrobot', password='fxrobot'):
        super(FXDatabaseConnection, self).__init__(database, username, password)
        self.parameters = parameters

    @logged()
    def get_response_message(self, deal_id, message_type):
        """
        fetch the response message from FXOE DB
        """

        #original SQL Query provided by DEV, returns multiple columns
        '''
        sql = SELECT XMLTYPE.getClobVal(evtm.message_content),
         trd.id,
         tle.id,
         evtm.id,
         tlet.tlet_name,
         tles.tles_name,
         tlem.fxoe_generated_ind,
         tlem.message_sequence,
         tlem.message_comments
         FROM fxoe_owner.trades trd,
         fxoe_owner.trade_lifecycle_events tle,
         fxoe_owner.trade_lifecycle_event_types tlet,
         fxoe_owner.trade_lifecycle_event_statuses tles,
         fxoe_owner.tle_messages tlem,
         fxoe_owner.event_messages evtm,
         fxoe_owner.event_message_types evmt
         WHERE tle.trd_id = trd.id
         and tlet.id = tle.tlet_id
         and tles.id = tle.tles_id
         and tlem.tle_id = tle.id
         and evtm.id(+) = tlem.evtm_id
         and evmt.id = tlem.evmt_id
         and trd.trade_reference ='06b6e800b7c0406eaafb13c15ffdbc'
         ORDER BY tle.aud_timestamp,
         tlem.message_sequence
        '''
        order_by = 'DESC' if message_type != 'xrequestConfirmationRetracted' else ''
        sql = """SELECT XMLTYPE.getClobVal(evtm.message_content)
                    FROM fxoe_owner.trades trd,
                    fxoe_owner.trade_lifecycle_events tle,
                    fxoe_owner.trade_lifecycle_event_types tlet,
                    fxoe_owner.trade_lifecycle_event_statuses tles,
                    fxoe_owner.tle_messages tlem,
                    fxoe_owner.event_messages evtm,
                    fxoe_owner.event_message_types evmt
                    WHERE tle.trd_id = trd.id
                    and tlet.id = tle.tlet_id
                    and tles.id = tle.tles_id
                    and tlem.tle_id = tle.id
                    and evtm.id(+) = tlem.evtm_id
                    and evmt.id = tlem.evmt_id
                    and trd.trade_reference ='{}'
                    and tlem.fxoe_generated_ind='T'
                    ORDER BY tle.aud_timestamp Desc,
                    tlem.message_sequence {order_by}""".format(deal_id, order_by=order_by)


        self.log.info(sql)
        self.execute_query(sql)
        xml = self.get_single_value_from_db(sql)
        return str(xml)