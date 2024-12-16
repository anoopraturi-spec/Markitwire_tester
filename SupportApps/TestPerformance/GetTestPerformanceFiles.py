import shutil
import glob
import os
import subprocess
import errno
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import Encoders
import smtplib
import xlwt
from win32com.client import DispatchEx
import ntpath


def make_sure_path_exists(path):
    try:
        os.makedirs(path)
    except OSError as exc:
        if exc.errno == errno.EEXIST and os.path.isdir(path):
            pass
        else:
            raise

headers = ['Key', 'TestProcess', 'Platform', 'OS', 'ServerBuild', 'GUIClientVersion', 'APIClientVersion',
           'Index', 'Action', 'Params', 'ActionIndex', 'Duration', 'ComputerName', 'User']

rigs = ['T&H Rig 1', 'T&H Rig 2', 'T&H Rig 3', 'T&H Rig 4', 'T&H Rig 5',
        'T&H Rig 6', 'T&H Rig 7', 'T&H Rig 8', 'T&H Rig 9', 'T&H Rig 10',
        'T&H Rig 11']

output = {}
for rig in rigs:
    output[rig] = []
    parent = os.path.join(rig, 'master')
    make_sure_path_exists(os.path.join(parent, 'all'))
    make_sure_path_exists(os.path.join(parent, 'merged'))
    make_sure_path_exists(os.path.join(parent, 'txt'))
    make_sure_path_exists(os.path.join(parent, 'zip'))

    for directory in [os.path.join(parent, 'merged'),
                      os.path.join(parent, 'txt'),
                      os.path.join(parent, 'zip'),
                      os.path.join(parent, 'all')]:
        filelist = glob.glob(directory + '\\*.*')
        for f in filelist:
            os.remove(f)

    filelist = glob.glob(r'W:\Logs\TestPerformance\*' + rig + '.txt')

    for f in filelist:
        shutil.copyfile(f, os.path.join(parent, 'txt', os.path.split(f)[1]))

    filelist = glob.glob(r'W:\Logs\TestPerformance\*' + rig + '.txt.zip')

    os.chdir((os.path.join(parent, 'zip')))

    for f in filelist:
        shutil.copyfile(f, "" + os.path.split(f)[1])
        subprocess.call("unzip \"" + os.path.split(f)[1] + "\"")
        os.remove(os.path.split(f)[1])

    os.chdir("..\\..\\..")

    tests = ["3WayFullNovation_B2A2A",
             "4WayFullNov_API2SS",
             "5WayParNov_D2A2A",
             "A2D_Terminate",
             "API_Credit_Automatch",
             "CeqC_DetailTrade_API",
             "CeqC_SummaryTrade_API",
             "D2C_MtoNMCB",
             "D2D_MtoM",
             "D2D_Transfer",
             "D2E_Cancellation_EUCancel",
             "EUT_EUUniandBiAmend",
             "PB_A2E_PullRevise",
             "SMK_Allocate_DAPI2DGUI",
             "SMK_BAPIAlloc_DAPI2DAPI",
             "UniAmend_API2SS"
            ]

    for test in tests:
        filename = test + "_" + rig + ".txt"
        txtExists = False
        zipExists = False
        try:
            with open(os.path.join(parent, 'txt', filename)):
                txtExists = True
        except IOError:
            pass

        try:
            with open(os.path.join(parent, 'zip', filename)):
                zipExists = True
        except IOError:
            pass

        # If both the text file and text file extracted from the zip file exist then merge them into one file
        if txtExists and zipExists:
            shutil.copyfile(os.path.join(parent, 'txt', filename), os.path.join(parent, 'merged', filename))
            with open(os.path.join(parent, 'merged', filename), "a") as fo:
                with open(os.path.join(parent, 'zip', filename)) as fi:
                    fi.readline()
                    for line in fi:
                        fo.write(line)
        # Otherwise copy the text file to the merged directory
        elif txtExists:
            shutil.copyfile(os.path.join(parent, 'txt', filename), os.path.join(parent, 'merged', filename))
        # Otherwise copy the text file extracted from the zip file to the merged directory
        elif zipExists:
            shutil.copyfile(os.path.join(parent, 'zip', filename), os.path.join(parent, 'merged', filename))

    for f in glob.glob(os.path.join(parent, 'merged', '*')):
        with open(f) as fi:
            fi.readline()
            for line in fi:
                output[rig].append(line.split('\t'))


def is_float(s):
    try:
        float(s)
        return True
    except ValueError:
        return False

workbook = xlwt.Workbook()
for rig in rigs:
    if len(output[rig]) > 0:
        sheet = workbook.add_sheet(rig, cell_overwrite_ok=True)
        for i in range(0, len(headers)):
                sheet.write(0, i, headers[i])
        for i in range(0, len(output[rig])):
            for j in range(0, len(output[rig][i])):
                if is_float(output[rig][i][j]):
                    sheet.write(i + 1, j, float(output[rig][i][j]))
                else:
                    sheet.write(i + 1, j, output[rig][i][j])

output_file = r'N:\Perforce\testing\MarkitWire_QTP\SupportApps\TestPerformance\SmokeTestPerformance.xls'
output_file_b = r'N:\Perforce\testing\MarkitWire_QTP\SupportApps\TestPerformance\SmokeTestPerformance.xlsb'

workbook.save(output_file)
workbook_com = DispatchEx('Excel.Application')
workbook_com.Workbooks.Open(output_file)
workbook_com.DisplayAlerts = False
workbook_com.ActiveWorkbook.SaveAs(output_file_b, FileFormat=50)
workbook_com.ActiveWorkbook.Close()
workbook_com.Quit()

body = """Please find attached the Smoke Test Performance Results.

This is an automated email. Please contact MSERV-MarkitWireAutomatedTesting@markit.com for further information."""

recipients = ['ron.middleton@markit.com', 'laurence.hill@markit.com', 'dave.allen@markit.com', 'MSERV-MarkitWireAutomatedTesting@markit.com']
#recipients = ['peter.lockwood@markit.com']
from_address = 'MSERV-MarkitWireAutomatedTesting@markit.com'
 
msg = MIMEMultipart('alternative')
msg['Subject'] = 'Smoke Test Performance Results'
msg['From'] = from_address
msg['To'] = ', '.join(recipients)

# Record the MIME types
message = MIMEText(body, 'html')
msg.attach(message)

part = MIMEBase('application', "octet-stream")
part.set_payload(open(output_file_b, "rb").read())
Encoders.encode_base64(part)
part.add_header('Content-Disposition', 'attachment; filename="{f}"'.format(f=ntpath.basename(output_file_b)))
msg.attach(part)

s = smtplib.SMTP('uksmtp.markit.partners')
s.sendmail(from_address, recipients, msg.as_string())