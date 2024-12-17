__author__ = 'rachel.beth'

import cx_Oracle
from mwtest_libs.db_ops import *

MSOERRORS = []
MSOWARNINGS = []


database = None

class MSO_CheckErrors:
    database = False

    def __init__(self, dbname):
        try:
            if self.database:
                self.database.close()
            self.database = cx_Oracle.connect('SWROBOT/SWROBOT@'+dbname)
        except Exception as e:
           print 'An error occurred: %s\n' % e
           exit()

    def MSOQueryForError(self, dealId):

        sql = """
        SELECT rownum,  rr.application_id ,rr.report_type,To_Char(SUBSTR(xmltype.getClobVal(rrld.detail_data),
        instr(xmltype.getClobVal(rrld.detail_data),'Error'), 800)) XML ,rr.report_to,rr.asset_class,rrl_ws.name
        ,rr.transaction_type FROM swapp_owner.report_requests rr, swapp_owner.report_request_log rrl,
        swapp_owner.report_request_log_details rrld, swref_owner.workflow_statuses ws,
        swref_owner.workflow_statuses rrl_ws WHERE rrl.rr_id = rr.id AND rr.current_ws_id = ws.id
         AND rrl.ws_id = rrl_ws.id
         AND rrl.id = rrld.rrl_id
         AND application_id IN ('%s')
         AND rrl.ws_id IN (SELECT id FROM swref_owner.workflow_statuses WHERE name IN ('Error') OR name IN ('Warning'))
         ORDER BY rrl.created_date_time
        """ % (dealId)


        self.ErrorCheckResult(sql, dealId)


    def ErrorCheckResult(self,sql,dealId):
        global MSOERRORS
        global MSOWARNINGS

        c = self.database.cursor()

        r = c.execute(sql)

        for row in r:
            if 'Error' in str(row):
                msg = "Error reported for " + str(dealId) + " MSO returned:" + str(row)
                print msg
                MSOERRORS.append(msg)
            elif 'Warning' in str(row):
                msg =  "Warning reported for " + str(dealId) + " MSO returned:" + str(row)
                print msg
                MSOWARNINGS.append(msg)
            else:
                 print "Query returned no error for " + str(dealId)




