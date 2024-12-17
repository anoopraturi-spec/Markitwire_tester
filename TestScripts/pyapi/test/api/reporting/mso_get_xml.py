import cx_Oracle
from mwtest_libs.mw_xml import compareXML
from mwtest_libs.db_ops import *

database = None

class mso_get_xml:
    database = False

    def __init__(self, dbname):
        try:
            if self.database:
                self.database.close()
            self.database = cx_Oracle.connect('SWROBOT/SWROBOT@'+dbname)
        except Exception as e:
            print 'An error occurred: %s\n' % e
            exit()

    def GetMSOXML(self,dealId,version,status,filename,regime,reportType):
        xmlLength = self.MSOXMLGetLength(dealId,version,status,regime,reportType)

        start  = 1
        length = 2000
        result = ''

         # Read in the MSO XML in 2000 character long blocks as it's from a CLOB in the Database
        while start < xmlLength:
            if xmlLength - start < 2000:
                length = xmlLength - start + 1

            result += self.MSOXMLGetPart(dealId,version,status,start,length,regime,reportType)

            start += 2000

        with open(filename, "w") as f:
            f.write(result)

    def MSOXMLGetLength(self,dealId,version,status,regime,reportType):
        sql = """
        SELECT LENGTH(rrld.detail_data.getclobval())
        FROM swapp_owner.report_requests rr, swapp_owner.report_request_log rrl,
        swapp_owner.report_request_log_details rrld, swref_owner.workflow_statuses ws,
        swref_owner.workflow_statuses rrl_ws,SWAPP_OWNER.message_entity_versions msgentv
        WHERE rrl.rr_id = rr.id
        AND rr.current_ws_id = ws.id
        AND rrl.ws_id = rrl_ws.id
        AND rrl.id = rrld.rrl_id
        AND application_id IN ('%s')
        AND msgentv.id=rr.mev_id
        AND msgentv.major_version_number=%s
        AND report_type='%s'
        AND report_regime='%s'
        AND rrl.ws_id IN (SELECT id FROM swref_owner.workflow_statuses WHERE rrl_ws.name IN ('%s'))
        AND rownum = 1""" % (dealId, version, reportType, regime, status)

        row = self.ReadFirstRowFromCursor(sql)

        return int(row[0])

    def MSOXMLGetPart(self,dealId,version,status,num1,num2,regime,reportType):
        sql = """
        SELECT To_Char(SUBSTR(rrld.detail_data.getclobval(),%s,%s))
        FROM swapp_owner.report_requests rr, swapp_owner.report_request_log rrl,
        swapp_owner.report_request_log_details rrld, swref_owner.workflow_statuses ws,
        swref_owner.workflow_statuses rrl_ws,SWAPP_OWNER.message_entity_versions msgentv
        WHERE rrl.rr_id = rr.id
        AND rr.current_ws_id = ws.id
        AND rrl.ws_id = rrl_ws.id
        AND rrl.id = rrld.rrl_id
        AND application_id IN ('%s')
        AND msgentv.id=rr.mev_id
        AND msgentv.major_version_number=%s
        AND report_type='%s'
        AND report_regime='%s'
        AND rrl.ws_id IN (SELECT id FROM swref_owner.workflow_statuses WHERE rrl_ws.name IN ('%s'))
        AND rownum = 1
        ORDER BY minor_version_number desc""" % (num1, num2, dealId, version, reportType, regime, status)

        row = self.ReadFirstRowFromCursor(sql)

        return row[0]

    def CompareMSOXML(self,dealId,version,status,expected,actual,exceptions,regime,reportType):
        print "Compare " + expected + " to " + actual

        self.GetMSOXML(dealId,version,status,actual,reportType,regime)

        return compareXML(expected,actual,exceptions)

    def ReadFirstRowFromCursor(self, sql):
        c = self.database.cursor()

        r = c.execute(sql)

        for row in r:
            return row

        raise Exception('Query returned no rows: ' + sql)

