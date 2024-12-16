
import subprocess
import smtplib


def BuildHostList(hosts, prefix, hostMin, HostMax):
    for i in range(hostMin,HostMax+1):
        hosts.append(prefix + str('{:0=3}'.format(i)))
    return hosts

def CheckHosts(theHosts, appName):
    appUsage = list()
    for hostname in theHosts:
        args = (r"X:\TestUtils\Pstools\pslist", r"\\" + hostname, "-u", hostname + r"\robot", "-p", "Machine1", appName)
        try:
            pslist = subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,shell=True)
        except Exception, e:
            print e
        out, err = pslist.communicate() 
        if "Pid" in out:
            for line in out.split('\n'):
                if appName in line:
                    msg = "{appName} running on {hostName} - {time}".format(appName=appName,
                                                                            hostName=hostname,
                                                                            time=line[-14:])
                    print msg
                    appUsage.append(msg)
    return appUsage

def SendWarningEmail(thisQTPUsage,extraMessage,sCount):
    sender = 'stephen.swannell@markit.com'
    receivers = ['MSERV-MarkitWireAutomatedTesting@markit.com']
    message = "From: do-not-reply <do-not-reply@markit.com>\n"
    message = message + "To: Automated Testers <MSERV-MarkitWireAutomatedTesting@markit.com>\n"
    message = message + "Subject: QTP/UFT Usage Monitor: Warning limit reached (" + sCount + ")\n"
    message = message + '\n'.join(thisQTPUsage) + "\n" + extraMessage
    try:
        smtpObj = smtplib.SMTP('uksmtp.markit.partners')
        smtpObj.sendmail(sender, receivers, message)
        print "Successfully sent email"
    except Exception, e:
        print e

def writeFileContents(filename, data):
    with open(filename, "w") as f:
        allLines = f.writelines('\n'.join(data))
        return allLines
    
def main():
    WARNINGCOUNT = 40
    hosts = list()
    hostsFile = r"M:\MarkitWire_QTP\SupportApps\QTPUsageMonitor\HostList.txt"
    logFile = r"X:\TestRigs\QTP_Usage\QTPUsageLog.txt"
    with open(hostsFile, 'r') as f:
        hosts = f.readlines()
    hosts = [item.rstrip() for item in hosts] #take off \n in each item in list
    #hosts = BuildHostList(hosts, "LON14MSTST", 1, 10)
    #hosts = BuildHostList(hosts, "LON14MSTST", 11, 90)
    #hosts = BuildHostList(hosts, "MSWIN7TST", 1, 20) #note I had to start remote registry service on these win7 VM's
    licenceUsage = CheckHosts(hosts, "QTPro") + CheckHosts(hosts, "UFT")
    totalMessage = "Count is {licenceUsage} (Warning limit is set to {warningCount}".format(licenceUsage=len(licenceUsage),
                                                                                            warningCount=WARNINGCOUNT)
    print totalMessage
    if len(licenceUsage) > WARNINGCOUNT:
        SendWarningEmail(licenceUsage, totalMessage, sCount)
    else:
        print "count is within correct usage limits"
    licenceUsage.append(totalMessage)
    lines = writeFileContents(logFile, licenceUsage)
    
main()
