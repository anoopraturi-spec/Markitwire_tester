import uuid
import datetime
import calendar
from dateutil.relativedelta import relativedelta


def get_trade_data_json(tc_trade):
    for row in tc_trade.trade_data:
        trade = {
            'product': row.product(),
            'columns': ['viewname', 'page', 'field', 'value'],
            'Template Selection': [

            ],
            'LFDT': [

            ]
        }
        for r in row.create_data():
            field = r['Field']
            value = r['Value']

            if r['Tab'] == 'SubWin':
                if row.product() in ['Equity Index Option',
                                     'Equity Index Swap',
                                     'Equity Share Option',
                                     'Equity Share Swap',
                                     'Index Dividend Swap',
                                     'Index Variance Swap',
                                     'Share Variance Swap',
                                     'Share Dividend Swap']:
                    viewname = 'Find Equity'

                    if field not in ['Results', 'Search', 'OK', 'Search Sources']:
                        field = 'Equity Panel:Main|' + field
                elif row.product() in ['CDS Index',
                                       'CDS Index Swaption']:
                    viewname = 'Find CDS Index'

                    if field not in ['Results', 'Search', 'OK', 'Search Sources']:
                        field = 'Index Panel:Main|' + field
                elif row.product() in ['CDS Matrix', 'CDS Master']:
                    viewname = 'Find Reference Obligation'

                    if field not in ['Results', 'Search', 'OK', 'Search Sources', '_yes_']:
                        field = 'Ref Ent Panel:Main|' + field
                else:
                    raise NotImplementedError
            else:
                viewname = 'Template Selection'

            if r['Type'] == 'button':
                if value == 'TRUE':
                    value = '_button_clicked_'
                else:
                    raise NotImplementedError

            if value in ['TRUE', 'FALSE']:
                value = value.lower()
            if field == '$SubWin':
                continue
            if value.startswith('SelectRow(SubWin'):
                value = 'select:0'
            if field == 'Search...':
                field = 'Search'
            if field == '_yes_':
                trade['Template Selection'].append([viewname, '_message_box_', field, value])
            else:
                trade['Template Selection'].append([viewname, 'Main', field, value])
        trade['LFDT'].append(['LFDT', 'Main', 'My Entity A', 'bankA'])
        trade['LFDT'].append(['LFDT', 'Main', 'Counterparty A', 'bankA'])
        for r in row.main_data():
            value = r['Value']
            page = r['Tab']
            if page == 'Regulatory Reporting':
                page = 'DF Reporting'
            if value.startswith('$CheckProp'):
                continue
            if value in ['TRUE', 'FALSE']:
                value = value.lower()

            if value == 'NEXT_DAY':
                value = add_calender_date("d", 1)
            if value.startswith('ADD_MONTH'):
                value = add_calender_date("m", value.split("=")[1])
            if value.startswith('ADD_DAY'):
                value = add_calender_date("d", value.split("=")[1])

            if r['Field'] == 'Extended Opt Early Term Applicability':
                r['Field'] = "Opt Early Term Applicability"
                page = "Add'l Details Extended"
                #if value == 'As Specified In Master Confirmation':
                 #   value = "AsSpecifiedInMasterConfirmation"
            # remove quotes from the value
            value = value.lstrip('"').rstrip('"')

            if r['Field'] == '+' and row.product() == 'Generic Product':
                r['Field'] = 'Add Row'

            if r['Type'].lower() == 'winlistview' and '~' in value:
                values = value.split(',')
                if row.product() in ['Index Dividend Swap', 'Share Dividend Swap']:
                    # 'Handle for data value like Period Fixed Strike(0)~2'
                    i = 0
                    for val in values:
                        trade['LFDT'].append(
                            ['LFDT', page, r['Field'], '3:{i}:{d}'.format(i=i, d=val.split('~')[1])])
                        i += 1
                elif row.product() == 'Generic Product':
                    # Handle for data value of Generic Product for tab like Unserlier tab etc
                    i = 2
                    for val in values:
                        trade['LFDT'].append(
                            ['LFDT', page, r['Field'], '{i}:0:{d}'.format(i=i, d=val.split('~')[1])])
                        i += 1
                else:
                    # 'Handle for data value like Weighting %(0)~40,Weighting %(1)~50'
                    i = 0
                    for val in values:
                        trade['LFDT'].append(
                            ['LFDT', page, r['Field'], '1:{i}:{d}'.format(i=i, d=val.split('~')[1])])
                        i += 1
            elif r['Field'] == 'List Date Entry Selector' and value == 'true' and row.product() in ['Equity Index Swap',
                                                                                                    'Equity Share Swap']:
                trade['LFDT'].append(['LFDT', page, r['Field'], value])
                trade['LFDT'].append(['LFDT', '_message_box_', '_ok_', '_button_clicked_'])
            else:
                trade['LFDT'].append(['LFDT', page, r['Field'], value])

    return trade


def add_calender_date(interval, value):
    now = datetime.datetime.now()
    if interval == "d":
        result = now + datetime.timedelta(days=int(value))
    elif interval == "m":
        result = now + relativedelta(months=+int(value))
    return result.strftime("%Y/%m/%d")


def update_trade_data_json_for_broker(trade, UnifiedClearingDeal=None):
    tabs = {
        'Internal Data': 'Broker Internal Data'
    }
    fields = {
        'Broker Additional Field 1': 'Additional Field 1',
        'Broker Additional Field 2': 'Additional Field 2',
        'Broker Additional Field 3': 'Additional Field 3',
        'Broker Additional Field 4': 'Additional Field 4',
        'Broker Additional Field 5': 'Additional Field 5',
        'Broker Brokerage Amount': 'Brokerage Amount',
        'Broker Brokerage Amount Currency': 'Brokerage Amount Currency',
        'Broker Broker': 'Broker',
        'Broker Brokerage Amount 2': 'Brokerage Amount 2',
        'Broker Broker Trader': 'Broker Trader',
        'Broker Broker Trader 2': 'Broker Trader 2',
        'Broker Private Internal Trade ID': 'Private Internal Trade ID',
        'Broker Brokerage Amount Currency 2': 'Brokerage Amount Currency 2'
    }

    i = 0
    for trade_data in trade['LFDT']:
        if trade_data[1] in tabs:
            trade['LFDT'][i] = [t.replace(trade_data[1], tabs[trade_data[1]]) for t in trade['LFDT'][i]]
        if trade_data[2] in fields:
            trade['LFDT'][i] = [t.replace(trade_data[2], fields[trade_data[2]]) for t in trade['LFDT'][i]]
        i += 1

    if trade['LFDT'][00][2] == 'My Entity A' and trade['LFDT'][01][2] == 'Counterparty A':
        trade['LFDT'][00][2] = 'LE A' if UnifiedClearingDeal else 'My Entity B'
        trade['LFDT'][01][2] = 'LE B' if UnifiedClearingDeal else 'Counterparty B'


    broker_deal_id = '{u}'.format(u=uuid.uuid1())
    trade['LFDT'].append(['LFDT', 'Broker Internal Data', 'Private Internal Trade ID', broker_deal_id])

    return trade
