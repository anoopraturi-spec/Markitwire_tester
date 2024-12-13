UT_DEALERGUI = '3001'
UT_TRACKER = '3002'
UT_BROKERGUI = '3003'
UT_DEALERAPI = '3101'
UT_DEALSINKAPI = '3102'
UT_BROKERAPI = '3103'
UT_EUTRADER = '3201'
UT_EUADMIN = '3202'
UT_EUADMINAUTHONLY = '3203'
UT_EUVIEWER = '3204'
UT_SINGLESIDED = '3301'
UT_CLEARINGUSER = '3104'
UT_MATCHERGUI = '3004'
UT_MATCHERAPI = '3005'

UT_OPS_WIRE_SUPERADMIN = '3500'
UT_OPS_WIRE_ADMIN_WRITE = '3501'
UT_OPS_WIRE_ADMIN_READONLY = '3502'

UT_MTM = '10000'
UT_MTM_NEW = '10001'
UT_DSM = '20000'
UT_NCM = '30000'

AT_TCCLIENT = '4001'
AT_WEB = '4002'
AT_RTTEST = '4003'
AT_NONE = '4004'
AT_PYCOM = '4005'
AT_OPS_WIRE = '4006'
AT_TC_WEB_API = '4007'
AT_OPS_WEB_API = '4008'
AT_MTM = '10000'
AT_MTM_NEW = '10001'
AT_DSM = '20000'
AT_NCM = '30000'


def app_type_description(app_type):
    app_type_descriptions = {AT_TCCLIENT: 'AT_TCCLIENT',
                             AT_WEB: 'AT_WEB',
                             AT_RTTEST: 'AT_RTTEST',
                             AT_NONE: 'AT_NONE',
                             AT_PYCOM: 'AT_PYCOM',
                             AT_MTM: 'AT_MTM',
                             AT_MTM_NEW: 'AT_MTM_NEW',
                             AT_DSM: 'AT_DSM',
                             AT_NCM: 'AT_NCM'}

    if app_type in app_type_descriptions:
        return app_type_descriptions[app_type]


def user_type_from_description(user_type):
    return {'UT_DEALERGUI': UT_DEALERGUI,
            'UT_BROKERAPI': UT_BROKERAPI,
            'UT_BROKERGUI': UT_BROKERGUI,
            'UT_DEALERAPI': UT_DEALERAPI,
            'UT_EUTRADER': UT_EUTRADER,
            'UT_EUADMIN': UT_EUADMIN,
            'UT_EUADMINAUTHONLY': UT_EUADMINAUTHONLY,
            'UT_EUVIEWER': UT_EUVIEWER,
            'UT_DEALSINKAPI': UT_DEALSINKAPI,
            'UT_SINGLESIDED': UT_SINGLESIDED,
            'UT_TRACKER': UT_TRACKER,
            'UT_CLEARINGUSER': UT_CLEARINGUSER,
            'UT_MATCHERGUI': UT_MATCHERGUI,
            'UT_MATCHERAPI': UT_MATCHERAPI}[user_type]


def user_description_from_type(user_type):
    return {UT_DEALERGUI : 'UT_DEALERGUI',
            UT_BROKERAPI : 'UT_BROKERAPI',
            UT_BROKERGUI : 'UT_BROKERGUI',
            UT_DEALERAPI : 'UT_DEALERAPI',
            UT_EUTRADER : 'UT_EUTRADER',
            UT_EUADMIN : 'UT_EUADMIN',
            UT_EUADMINAUTHONLY : 'UT_EUADMINAUTHONLY',
            UT_EUVIEWER : 'UT_EUVIEWER',
            UT_DEALSINKAPI : 'UT_DEALSINKAPI',
            UT_SINGLESIDED : 'UT_SINGLESIDED',
            UT_TRACKER : 'UT_TRACKER',
            UT_CLEARINGUSER : 'UT_CLEARINGUSER',
            UT_MATCHERGUI : 'UT_MATCHERGUI',
            UT_MATCHERAPI : 'UT_MATCHERAPI'}[user_type]