import os
import mw_test_set_process_sheet
import core.parameters
import argparse
from core.oracle import OracleConnection
from markitwire import mw_community
from markitwire.mw_products import Products
from markitwire.mw_process_functions import MWProcessFunctions
import core.logs

parser = argparse.ArgumentParser(description='Test Set Report.')

parser.add_argument('--path', help='Path to store the result')

parser.set_defaults(path='')

args = parser.parse_args()

result_path = args.path

log = core.logs.Logger.get_logger()

# Increase log level otherwise all the DBG messages cause the script to run very slowly indeed
log.setLevel('INFO')

log.info('result path is {r}'.format(r=result_path))

def get_qtp_tests_data():
    sql = """select distinct
 tc_user_01 as test_id,
 tc_user_03 as process,
 tc_user_04 as product,
 tc_user_05 as data,
 tc_user_06 as user_mappings,
 TC_USER_07 as mwarea,
 cy_cycle as test_set,
 cfolder_fullpath as folder,
 tc_user_08 as priority,
 TC_USER_11 as qtparea,
 tc_user_16 as mwreporting,
 ts_name,
 decode(ts_name, 'QC_UKRobot_GenericProcessDriver', 'No', 'Yes') as migrated
 from v_all_cycle_test_details
 where Cfolder_l3 = '~~Automation~~MarkitWire~~Regression'
 and substr(tc_user_03, -3) != '.py'
 order by 1"""

    with OracleConnection('QC_MW', 'markitwire_read', 'testteam') as db:
        return db.execute_query(sql)


def tidy_up_query_result(_rows):
    """ This function is used to tidy up the data from QTPTests.

        To replace null values, single quotation marks, and replace leading backslashes from file names.
    """
    for i in range(0, len(_rows)):
        for key in _rows[i]:
            # Replace None with a blank string
            if _rows[i][key] is None:
                _rows[i][key] = ''

            _rows[i][key] = _rows[i][key].replace('/', '\\')
            _rows[i][key] =_rows[i][key].lstrip('\\')
            _rows[i][key] = _rows[i][key].replace("'", '')


def add_full_paths_to_rows(_rows, _base_path):
    """ This function goes through each of the rows and adds the full path to each file specified in a new element. """

    for i in range(0, len(_rows)):
        if _rows[i]['MWREPORTING'].lower() == 'true':
            _rows[i]['USER_MAPPINGS_FULL_PATH'] = os.path.join(_base_path,
                                                               'TestUserMappings',
                                                               'Reporting',
                                                               _rows[i]['USER_MAPPINGS'])
        else:
            _rows[i]['USER_MAPPINGS_FULL_PATH'] = os.path.join(_base_path,
                                                               'TestUserMappings',
                                                               _rows[i]['USER_MAPPINGS'])
            _rows[i]['MWREPORTING'] = 'False'

        _rows[i]['PROCESS_FULL_PATH'] = os.path.join(_base_path, 'TestProcesses', _rows[i]['PROCESS'])
        _rows[i]['DATA_FULL_PATH'] = os.path.join(_base_path, 'TradeData', _rows[i]['DATA'])


def get_functions_from_process_sheet(_process_sheet):
    """ This function returns a list of all the functions used in a process sheet. """

    log.info("Get process functions for {process_sheet}".format(process_sheet=_process_sheet))

    _functions = []
    if os.path.isfile(_process_sheet):
        with open(_process_sheet, 'r') as f:
            for l in f:
                step = l.split('\t')
                if step[0].lower() == 'action' and step[2] not in _functions:
                    _functions.append(step[2])
    return _functions


def load_all_process_sheet_functions(_rows):
    """ This loads the process sheet functions for every row in the report. """

    process_sheet_functions = {}

    for i in range(0, len(_rows)):
        process = _rows[i]['PROCESS_FULL_PATH']

        if _rows[i]['PROCESS_FULL_PATH'] not in process_sheet_functions:
            process_sheet_functions[process] = get_functions_from_process_sheet(process)

    return process_sheet_functions


def load_process_sheet_users(_rows, _base_path):
    """ This function returns a list of every user used in a process sheet.

        It does this by running a special version of the process sheet which instead of calling each
        process sheet function, returns the application type of the user that would have been used.

        It uses the user mappings that are specified in test lab in ALM in order to run the process sheet.

        Additionally, if the process sheet uses an external community, it will use that in order to work
        out the mapping of the users correctly.
    """
    for i in range(0, len(_rows)):
        log.info('Test ' + str(i))

        parameters = core.parameters.Parameters()

        parameters.add_parameter('BasePath', _base_path)

        parameters.add_parameter('UserMapping', _rows[i]['USER_MAPPINGS_FULL_PATH'])

        community = mw_community.DefaultMWCommunity(parameters)

        products = Products(_base_path)

        process_functions = MWProcessFunctions(community, products, parameters, None, None)

        process_sheet = mw_test_set_process_sheet.MWTestSetProcessSheet(_rows[i]['PROCESS_FULL_PATH'],
                                                                        community,
                                                                        products,
                                                                        parameters,
                                                                        process_functions)

        try:
            process_sheet.execute()
        except Exception:
            raise

        _rows[i]['USED_USERS'] = process_sheet.get_used_users()


def write_test_set_data(_rows, _functions, _result_path):
    """ This functions writes out the data as a tab delimited text file so it can be loaded in Excel easily. """

    log.info("Write output to test_set_report.xls")

    filename = os.path.join(_result_path, 'test_set_report.xls')
    
    log.info('filename is {f}'.format(f=filename))

    with open(filename, 'wt') as fo:
        fo.write('TestId\tProcess\tProduct\tData\tUserMapping\tPlanned Host Name\tResponsible Tester\tMWArea\tMWQTPArea\tMWReporting\tFolder\tTest Set\tPriority\tProcess Full Path\tData Full Path\tUser Mappings Full Path\tFunctions\tUsers\tTool\tMigrated\n')

        for row in _rows:
            fo.write(row['TEST_ID'] + '\t')
            fo.write(row['PROCESS'] + '\t')
            fo.write(row['PRODUCT'] + '\t')
            fo.write(row['DATA'] + '\t')
            fo.write(row['USER_MAPPINGS'] + '\t')
            fo.write('ptest' + '\t')
            fo.write('peter.lockwood' + '\t')
            fo.write(row['MWAREA'] + '\t')
            fo.write(row['QTPAREA'] + '\t')
            fo.write(row['MWREPORTING'] + '\t')
            fo.write(row['FOLDER'] + '\t')
            fo.write(row['TEST_SET'] + '\t')
            fo.write(row['PRIORITY'] + '\t')
            fo.write(row['PROCESS_FULL_PATH'] + '\t')
            fo.write(row['DATA_FULL_PATH'] + '\t')
            fo.write(row['USER_MAPPINGS_FULL_PATH'] + '\t')
            fo.write(' '.join(sorted(_functions[row['PROCESS_FULL_PATH']])) + '\t')
            fo.write(' '.join(row['USED_USERS']) + '\t')
            fo.write(row['TS_NAME'] + '\t')
            fo.write(row['MIGRATED'] + '\n')


def write_html_report(_rows, _functions, _result_path):
    """ This functions writes out the data as an html report. """

    filename = os.path.join(_result_path, 'output.html')
    
    log.info('filename is {f}'.format(f=filename))

    with open(filename, 'wt') as f:
        f.write("""<html>
                    <link rel="stylesheet" type="text/css" href="jquery.dataTables.css">
                    <script type="text/javascript" src="jquery-1.11.1.min.js"></script>
                    <script type="text/javascript" src="jquery.dataTables.min.js"></script>
                    <script type="text/javascript" class="init">
                    $(document).ready(function() {
                        $('#example').dataTable( {
                            "lengthMenu": [[20, 50, 100], [20, 50, 100]],
                            "sDom":"frtlip"
                        } );
                    } );
                    </script>
                    </head>
                    <table id="example" class="display" cellspacing="0" width="100%">
                        <thead>
                            <tr>
                                <th>Test Set</th>
                                <th>Priority</th>
                                <th>Reporting</th>
                                <th>Used Users</th>
                                <th>Process</th>
                                <th>Data</th>
                                <th>User Mappings</th>
                                <th>Functions</th>
                            </tr>
                        </thead>

                        <tfoot>
                            <tr>
                                <th>Test Set</th>
                                <th>Priority</th>
                                <th>Reporting</th>
                                <th>Used Users</th>
                                <th>Process</th>
                                <th>Data</th>
                                <th>User Mappings</th>
                                <th>Functions</th>
                            </tr>
                        </tfoot>
                        <tbody>""")

        for row in _rows:
            if len(row['USED_USERS']) == 1:
                used_users = '{used_users} Only'.format(used_users=row['USED_USERS'][0])
            else:
                used_users = ' '.join(row['USED_USERS'])

            f.write("""<tr>
                 <td class="dt-nowrap">{test_set}</td>
                 <td class="dt-nowrap">{priority}</td>
                 <td class="dt-nowrap">{reporting}</td>
                 <td class="dt-nowrap">{used_users}</td>
                 <td class="dt-nowrap"><a href="{process_full}" target="_blank">{process}</a></td>
                 <td class="dt-nowrap"><a href="{data_full}" target="_blank">{data}</a></td>
                 <td class="dt-nowrap"><a href="{users_full}" target="_blank">{users}</a></td>
                 <td class="dt-nowrap">{functions}</td>
                </tr>
                """.format(test_set=row['TEST_SET'],
                           priority=row['PRIORITY'],
                           reporting=row['MWREPORTING'],
                           used_users=used_users,
                           process=row['PROCESS'],
                           process_full=row['PROCESS_FULL_PATH'],
                           data=row['DATA'],
                           data_full=row['DATA_FULL_PATH'],
                           users=row['USER_MAPPINGS'],
                           users_full=row['USER_MAPPINGS_FULL_PATH'],
                           functions=' '.join(sorted(_functions[row['PROCESS_FULL_PATH']]))))

        f.write("""    </tbody>
                     </table>
                   </html>""")

rows = get_qtp_tests_data()

base_path = r"M:\MarkitWire_QTP"

tidy_up_query_result(rows)

add_full_paths_to_rows(rows, base_path)

functions = load_all_process_sheet_functions(rows)

load_process_sheet_users(rows, base_path)

write_test_set_data(rows, functions, result_path)

write_html_report(rows, functions, result_path)

