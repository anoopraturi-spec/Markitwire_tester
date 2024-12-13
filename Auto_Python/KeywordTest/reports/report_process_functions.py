from core.logs import logged
from core.process_functions import ProcessFunctions
from core import utils
from alm_report import ALMReport
from jira_report import JIRAReport
import datetime
import time
import re
import graph
import email_report


class RPProcessFunctions(ProcessFunctions):
    """ A class containing test reporting functions which can be called from a process sheet. """

    def __init__(self, parameters):
        super(RPProcessFunctions, self).__init__(parameters)

        self.email = email_report.EmailReport()

        self.graph_colours = {'Passed': '#80E040',
                              'Failed': '#D0504D',
                              'No Run': 'thistle',
                              'Blocked': 'y',
                              'Descoped': 'lightsalmon',
                              'N/A': 'lightgrey',
                              'Not Completed': 'lightskyblue',
                              'Queued': 'yellow',
                              'Migrated' : '#3060A0',
                              'Not Migrated' : 'lightskyblue' }

    @logged()
    def GetCycleStartDate(self, Release, Rig):
        """ Get the first date a test was executed for a given release and rig. """

        with ALMReport() as alm:
            cfolder_l1 = '~~Release {release} Rig {rig}'.format(release=Release, rig=Rig)

            return alm.get_execution_start_date(cfolder_l1=cfolder_l1)

    @logged()
    def AddCurrentCycleToReport(self, Release, Rig):
        """ Add details about the current cycle to the report.

            e.g.
            Current Execution Cycle for Release 12.0 Rig 4
            ALM Folder: ~~Release 12.0 Rig 4~~06. QTP Cycle 6
            Start Date: 16 January 2015
            End Date: 24 January 2015
        """
        with ALMReport() as alm:
            cfolder_l1 = '~~Release {release} Rig {rig}'.format(release=Release, rig=Rig)

            latest_cycle = alm.get_latest_cycle_folder(cfolder_l1)

            cycle_start_date = alm.get_execution_start_date(cfolder_l2=latest_cycle)

        # calculate tentative end date by add 10 days to execution start date of latest cycle
        cycle_end_date = datetime.timedelta(days=10) + datetime.datetime.strptime(cycle_start_date, '%Y-%m-%d')

        cycle_end_date = cycle_end_date.strftime('%d %B %Y')

        cycle_start_date = self.FormatDateForDisplay(cycle_start_date)

        folder = latest_cycle.replace('~~', '\\')

        self.AddTextToReport('The current execution cycle can be found in ALM in the folder {f}.'.format(f=folder))

        self.AddTextToReport('The execution cycle started on {s}.'.format(s=cycle_start_date))

        self.AddTextToReport('It is expected to end on {e}.'.format(e=cycle_end_date))

    @logged()
    def GetCurrentCycle(self, Release, Rig):
        """ Get the current cycle. """

        with ALMReport() as alm:
            cfolder_l1 = '~~Release {release} Rig {rig}'.format(release=Release, rig=Rig)

            return alm.get_latest_cycle_folder(cfolder_l1)

    @logged()
    def GetExecutionSummary(self, Select, Report, Total):
        """ Returns execution summary to for folder. """

        with ALMReport() as alm:
            return alm.get_execution_summary(Select, Report, Total)

    @logged()
    def GetExecutionSummaryForOneFolder(self, Folder, Value):
        """ Returns execution summary to for folder. """

        with ALMReport() as alm:
            return alm.get_execution_summary_for_one_folder(Folder, Value)

    @logged()
    def AddTableToReport(self, Data, Width=100):
        with open(Data, 'r') as f:
            headers = f.readline().rstrip().split('\t')

            rows = [line.rstrip().split('\t') for line in f]

        self.email.add_table(headers, rows, width_percent=Width)

    @logged()
    def AddImageToReport(self, Filename):
        """ Add the image to the report. """

        Filename = utils.path_join(self.parameters.get_parameter('BasePath'), Filename)

        self.email.add_image(Filename)

    @logged()
    def EmailReport(self, From, To, Subject):
        """ Email the report. """

        self.email.send(From, To, Subject)

    @logged()
    def GenerateScatterChart(self, Data):
        """ Generate a scatter chart from the Data file"""

        with open(Data, 'r') as f:
            values = []
            for line in f:
                values.append(line.rstrip().split('\t'))
            value1 = values[0]
            value2 = values[1]
        return graph.generate_scatter_chart(value1, value2)

    @logged()
    def GeneratePieChart(self, Data):
        """ Generate a horizontal bar chart from the Data file. """

        with open(Data, 'r') as f:
            labels = tuple(f.readline().rstrip().split('\t'))
            values = tuple(f.readline().rstrip().split('\t'))

        colours = []
        for label in labels:
            colours.append(self.graph_colours[label])

        return graph.generate_pie_chart(labels, values, colours)

    @logged()
    def GenerateHorizontalBarChart(self, Data, Percent='False'):
        """ Generate a horizontal bar chart from the Data file.

            Example of a data file:

            Folder       Passed Failed No Run
            01. Credit   1198   84     479
            02. Rates    8045   643    1599
            03. Equities 3862   446    1135

            series_labels are the names of the data series, i.e. Passed, Failed, No Run
            category_labels are the category names i.e. 01. Credit, 02. Rates, 03. Equities
            data is the values associated with each series
        """

        with open(Data, 'r') as f:
            series_labels = tuple(f.readline().rstrip().split('\t')[1:])

            data = []
            category_labels = []
            for line in f:
                row = line.rstrip().split('\t')

                category_labels.append(row[0])

                row = [float(i) for i in row[1:]]

                if Percent == 'True':
                    row = self._list_values_to_percent(row)

                data.append(row)

        colours = []
        for series in series_labels:
            colours.append(self.graph_colours[series])

        # Transpose the values so they are plotted in order of column in the data file rather than row
        data = map(list, zip(*data))

        return graph.generate_horizontal_bar_chart(category_labels, series_labels, data, colours)

    @logged()
    def GetMigrationResultsData(self, Folder, Value, Total='False'):
        """Creates the migration data to be used by bar chart"""

        with ALMReport() as alm:
            items = alm.get_migration_summary_for_one_folder(Folder, Value)
            migrated_pass = items['Migrated']['Passed']
            migrated_fail = items['Migrated']['Failed']
            not_migrated_pass = items['Not Migrated']['Passed']
            not_migrated_fail = items['Not Migrated']['Failed']
            total_pass = items['Migrated']['Passed'] + items['Not Migrated']['Passed']
            total_fail = items['Migrated']['Failed'] + items['Not Migrated']['Failed']
            total = (items['Migrated']['Passed'] + items['Not Migrated']['Passed'] +
                     items['Migrated']['Failed'] + items['Not Migrated']['Failed'])

            if Total == 'True':
                output = 'Status\tPassed\tFailed\tTotal\n'

                output += 'Migrated\t{p}\t{f}\t{t}\n'.format(p=migrated_pass,
                                                             f=migrated_fail,
                                                             t=migrated_pass + migrated_fail)

                output += 'Not Migrated\t{p}\t{f}\t{t}\n'.format(p=not_migrated_pass,
                                                                 f=not_migrated_fail,
                                                                 t=not_migrated_pass + not_migrated_fail)

                output += 'Total\t{p}\t{f}\t{t}'.format(p=total_pass, f=total_fail, t=total)
            else:
                output = 'Status\tPassed\tFailed\n'

                output += 'Migrated\t{p}\t{f}\n'.format(p=migrated_pass, f=migrated_fail)

                output += 'Not Migrated\t{p}\t{f}'.format(p=not_migrated_pass, f=not_migrated_fail)

            filename = utils.get_temp_file()

            with open(filename, 'wt') as f:
                f.write(output)

            return filename

    @logged()
    def GetResultsForMigratedTests(self, Folder, Value, Total='False'):
        """Creates the migration data to be used by bar chart"""

        with ALMReport() as alm:
            items = alm.get_migration_summary_for_one_folder(Folder, Value)

            passed = items['Migrated']['Passed']

            failed = items['Migrated']['Failed']

            if Total == 'True':
                output = 'Passed\tFailed\tTotal\n'

                output += '{p}\t{f}\t{t}'.format(p=passed, f=failed, t=passed+failed)
            else:
                output = 'Passed\tFailed\n'

                output += '{p}\t{f}'.format(p=passed, f=failed)

            filename = utils.get_temp_file()

            with open(filename, 'wt') as f:
                f.write(output)

            return filename

    @logged()
    def GetMigrationData(self, Folder, Value, Total='False'):
        """Creates the migration data to be used by bar chart"""

        with ALMReport() as alm:
            items = alm.get_migration_summary_for_one_folder(Folder, Value)

            migrated = sum(items['Migrated'].values())

            not_migrated = sum(items['Not Migrated'].values())

            if Total == 'True':
                output = 'Migrated\tNot Migrated\tTotal\n'

                output += '{m}\t{n}\t{t}'.format(m=migrated, n=not_migrated, t=migrated + not_migrated)
            else:
                output = 'Migrated\tNot Migrated\n'

                output += '{m}\t{n}'.format(m=migrated, n=not_migrated)

            filename = utils.get_temp_file()

            with open(filename, 'wt') as f:
                f.write(output)

            return filename

    @logged()
    def GenerateLineChart(self, Data):
        """ Generate a line from the Data file.

            Example of a data file:

            Labels  1       2       3       4       5
            Data1   1.00    1.01    1.02    1.03    1.04
            Data2   2.02    2.06    2.10    2.14    2.19
            Data3   3.05    3.14    3.24    3.33    3.43

            series_labels are the names of the data series e.g. Data1, Data2, Data3
            category_labels are the category names e.g. 1, 2, 3, 4 ...
            data is the values associated with each series
        """

        with open(Data, 'r') as f:
            category_labels = tuple(f.readline().rstrip().split('\t')[1:])

            data = []
            series_labels = []
            for line in f:
                row = line.rstrip().split('\t')

                series_labels.append(row[0])

                row = [float(i) for i in row[1:]]

                data.append(row)

        return graph.generate_line_chart(series_labels, category_labels, data)

    @logged()
    def GetJiraSearchCount(self, Search):
        """ Search: Returns the number of results returned by Search in Jira. """

        with JIRAReport() as jira:
            return jira.search_issues(Search).total

    @logged()
    def AddHeading(self, Text):
        """ Add a heading to the report. """

        self.email.add_heading(Text, align='left', font_size='20', font_weight='bold')

    @logged()
    def AddHeading2(self, Text):
        """ Add a heading to the report. """

        self.email.add_heading(Text, align='left', font_size='20', font_weight='normal')

    @logged()
    def AddHeading3(self, Text):
        """ Add a heading to the report. """

        self.email.add_heading(Text, align='left', font_size='16', font_weight='bold')

    @logged()
    def AddCentredHeading(self, Text):
        """ Add a heading to the report. """

        self.email.add_heading(Text, align='center')

    @logged()
    def AddTextToReport(self, Text, Colour='#252525'):
        """ Add a line of text to the report. """

        self.email.add_text(Text, Colour)

    @logged()
    def FormatDateForDisplay(self, Date):
        """ Convert 2015-02-23 to 23 February 2015. """

        return datetime.datetime.strptime(Date, '%Y-%m-%d').strftime('%d %B %Y')

    @logged()
    def AddMWDEVIncidentsToReport(self, Release, Rig):
        """ This function generates a report on test note incidents for the latest cycle for Release and Rig. """

        with ALMReport() as alm:
            cfolder_l1 = '~~Release {release} Rig {rig}'.format(release=Release, rig=Rig)

            cycles = alm.get_distinct_cycles(cfolder_l1=cfolder_l1)

            analysis_cycle = len(cycles) - 1

            if analysis_cycle > 0:
                analysis_cycle -= 1

            incidents = alm.get_mwdev_incidents_for_release(cycles[analysis_cycle])

        self.AddHeading('Summary of incidents in the current cycle being analysed')
        self.AddTextToReport('The current cycle being analysed is {l}'
                             .format(l=cycles[analysis_cycle].replace("~", " ")))
        self.AddTextToReport('Green: Status is Resolved or closed', Colour='green')
        self.AddTextToReport('Amber: Fix Version is valid but Status is not resolved or closed', Colour='#FFA62F')
        self.AddTextToReport('Red: Fix Version is invalid and Status is not resolved or closed', Colour='red')

        for incident in incidents:
            self._add_test_note_from_jira_to_incident_row(incident)

        headers = ['Source Incident', 'Tests Failing', 'Programme', 'Date Created', 'Priority', 'Status',
                   'Resolution', 'Fix Version', 'Client', 'Comment']

        rows = []
        text_colors = []
        for incident in incidents:
            if incident['STATUS'] in ['Closed', 'Resolved', 'Done']:
                color = 'green'

                comment = ''
            else:
                comment = self._get_triage_comment(incident['FIX_VERSION'], Release)

                if comment != "":
                    color = 'red'
                else:
                    color = '#FFA62F'

            link = '<a href="https://jira.markit.com/browse/{s}">{s}</a>'.format(s=incident['TESTNOTE'])

            rows.append([link,
                         incident['COUNTOF'],
                         incident['PROGRAM'],
                         incident['CREATEDATE'],
                         incident['PRIORITY'],
                         incident['STATUS'],
                         incident['RESOLUTION'],
                         incident['FIX_VERSION'],
                         incident['CLIENTS'],
                         comment])

            text_colors.append(color)

        self.email.add_table(headers, rows, text_colors)

    @logged()
    def GetFailuresMissingTestNotes(self, Release, Rig):
        """ Returns execution summary to for folder. """

        with ALMReport() as alm:
            return alm.get_failures_missing_test_notes(Release, Rig)

    @logged()
    def GetFailureReasons(self, Folder, Value):
        """ Returns failure reasons for folder. """

        with ALMReport() as alm:
            return alm._get_failure_reasons(Folder, Value)

    @logged()
    def AddImageTextPaneRight(self, Text, Filename):
        """ Add an text image pane where the text is on the left and the image on the right. """

        Filename = utils.path_join(self.parameters.get_parameter('BasePath'), Filename)

        self.email.add_image_text_pane_right(Text, Filename)

    @logged()
    def AddImageLink(self, Link, Filename):
        """ Add an image which has a link. """

        Filename = utils.path_join(self.parameters.get_parameter('BasePath'), Filename)

        self.email.add_image_link(Link, Filename)

    @staticmethod
    def _is_automation_ticket(test_note):
        return re.match('^(FRA|ARGN|AREG|ASEF|AMTM|AFX|AWEB|ASMK|AESMK|AMW)-[0-9]+$', test_note)

    @logged()
    def _add_test_note_from_jira_to_incident_row(self, incident):
        """ Add test notes to the incident. """

        incident['STATUS'] = ''
        incident['RESOLUTION'] = ''
        incident['PROGRAM'] = ''
        incident['PRIORITY'] = ''
        incident['FIX_VERSION'] = ''
        incident['CREATEDATE'] = ''

        if incident['TESTNOTE'] and re.match('^[a-zA-Z]{2,6}-[0-9]+$', incident['TESTNOTE']):
            if incident['TESTNOTE'] == 'ASMK-79':
                incident['TESTNOTE'] = 'ASMK-79 [should be changed to FRA-653]'
                return

            search_jira = 'id = ' + incident['TESTNOTE'] + ''

            with JIRAReport() as jira:
                defect_jira_data = jira.search_issues(search_jira)

            incident['STATUS'] = defect_jira_data[0].fields.status.name
            incident['CREATEDATE'] = defect_jira_data[0].fields.created[:10]
            incident['CREATEDATE'] = datetime.datetime.strptime(incident['CREATEDATE'], '%Y-%m-%d').strftime('%d %b %Y')

            if not defect_jira_data[0].fields.resolution:
                incident['RESOLUTION'] = 'Unresolved'
            else:
                incident['RESOLUTION'] = defect_jira_data[0].fields.resolution.name

            if hasattr(defect_jira_data[0].fields, 'priority'):
                incident['PRIORITY'] = defect_jira_data[0].fields.priority.name

            if hasattr(defect_jira_data[0].fields, 'customfield_25981'):
                incident['PROGRAM'] = defect_jira_data[0].fields.customfield_25981.value
            elif self._is_automation_ticket(incident['TESTNOTE']):
                incident['PROGRAM'] = 'N/A QA Internal'
                incident['PRIORITY'] = 'N/A'
            else:
                incident['PROGRAM'] = 'N/A'

            if defect_jira_data[0].fields.fixVersions:
                incident['FIX_VERSION'] = defect_jira_data[0].fields.fixVersions[0].name
            elif self._is_automation_ticket(incident['TESTNOTE']):
                incident['FIX_VERSION'] = 'N/A'
        else:
            raise Exception('{i} is not a valid JIRA item specified in TestNotes'.format(i=incident['TESTNOTE']))

    @logged()
    def _get_triage_comment(self, fix_version, release_version):
        """ Get comment for the fix version and release version. """

        current_month = int(time.strftime("%m")) - 1
        current_year = time.strftime("%Y")

        if fix_version[:1] == 'Q':
            current_quarter = 'Q{quarter}'.format(quarter=(current_month / 3 + 1))

            fix_year = fix_version[3:]
            fix_quarter = fix_version[:2]

            if fix_year < current_year or (fix_year == current_year and fix_quarter < current_quarter):
                return "Fix version is in the past ({f})".format(f=fix_version)
        elif 'release' in fix_version and release_version > fix_version.split(' ')[0]:
            return 'Fix version ({f}) is before this release ({r})'.format(f=fix_version, r=release_version)
        elif fix_version in ['TBD', '']:
            return 'Please assign fix-version'

        return ''

    @staticmethod
    def _list_values_to_percent(values):
        """ Convert the values in list to percentages of the sum of the list. """

        list_total = sum(values)

        percent = []
        for i in range(0, len(values) - 1):
            percent.append(100.0 * (float(values[i]) / list_total))

        percent.append(100 - sum(percent))

        return percent
