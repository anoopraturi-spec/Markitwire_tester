"""
Script to check the VStudio api_files project includes all the api_files.
"""
import argparse
import os
import sys
import collections
from xml.etree.ElementTree import ElementTree 

# These files are in the api/files dir, but ignore them as the makefile doesn't include them.
IGNORE_FILES = [
    "ClearingXML 2.0.dtd",
    "ClearingXML_2.0.dtd",
    "SWML 3.1 DTD.dtd",
    "SWML_3.1_DTD.dtd",
    "fpml-dtd-2-1-2003-05-05.dtd"
]

def isApiFile(name):
    return os.path.splitext(name)[1] in [".xsd", ".xsl", ".dtd", ".xml"] and not os.path.basename(name) in IGNORE_FILES

def getVC10Files(projectDir):
    ns = "http://schemas.microsoft.com/developer/msbuild/2003"
    projectFile = os.path.join(projectDir, "api_files.vcxproj")
    doc = ElementTree()
    doc.parse( projectFile )
    files = [os.path.join(projectDir, element.get("Include")) for element in doc.findall(".//{%s}Strip" % ns)]
    files.extend(os.path.join(projectDir, element.get("Include")) for element in doc.findall(".//{%s}StripAndAddVersion" % ns))
    files = [os.path.abspath(file) for file in files if isApiFile(file)]
    return files

parser = argparse.ArgumentParser(description='Checks API Files Visual Studio Project')
parser.add_argument('-s', "--sourceRoot", help="Source Root")
args = parser.parse_args()

projectDir = os.path.join(os.path.abspath(args.sourceRoot), "api", "files")
print "Checking " + projectDir
missingFiles = [os.path.join(projectDir, name) for name in os.listdir(projectDir) if isApiFile(name)]
missingFiles = set(os.path.abspath(file) for file in missingFiles)
missingFiles = sorted(list(missingFiles - set(getVC10Files(projectDir))))
if missingFiles:
    sys.stderr.write("ERROR\n")
    sys.stderr.write("The following files are not included in the api/files Visual Studio project\n")
    sys.stderr.write("They should be added to the project or the VStudioCheckApiFiles.py script updated.\n\n")
    sys.stderr.write("\n".join(missingFiles) + "\n\n")
    sys.exit(1)
sys.exit(0)
