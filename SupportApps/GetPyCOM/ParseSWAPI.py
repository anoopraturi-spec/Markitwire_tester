'''
Python script to parse {ClientVersion}/sw_api_inc/sw_api.h
in order to generate QTP function CPF_GetAPIParameters()
'''
import os
import os.path
import re

class PyCOMUtilitiesEx(Exception):
    '''A user-defined exception class.'''
    def __init__(self, str):
        Exception.__init__(self)
        self.str = str        
        
class PyCOMUtilities():
    def _regexSearch(self, regEx, str):
        try:
            return re.search(regEx, str).group(1)
        except AttributeError:
            return ''

    def _getFuncParameter(self, fileLine, funcName):
        # First parameter
        funcParam = self._regexSearch('\((.+?),', fileLine).split(" ")[-1]
        if funcParam == '':
            # Try to get more parameters
            if fileLine.find("()") != -1:
                # No parameters:
                funcParam = ''
            elif fileLine.find(")") != -1:
                # Get Last parameter:
                funcParam = self._regexSearch('(.+?)\);', fileLine)
            else:
                # Get next parameter:
                funcParam = self._regexSearch('(.+?),', fileLine)

        if funcParam != '':
            # Format parameter
            # Strip parameter type from parameter info
            funcParam = funcParam.split(" ")[-1]
            if funcParam.find("_out") == -1 and funcParam != 'sh' and funcParam != 'lh':
                self.parsed[funcName].append(funcParam.strip())

    def _writeOutputToFile(self, outFile, dict):
        output = open(outFile, 'wb')
        try:
            output.writelines(["Select Case odParams.Item(\"APIFunction\")\n"])
            for key, values in dict.iteritems():
                output.writelines(["\tCase \"%s\"\n\t\tCPF_GetAPIParameters = \"%s\"\n" % (key, ';'.join(values) if values != [] else "")])
            output.writelines(["\tCase Else\n\t\tCPF_GetAPIParameters = \"\"\nEnd Select\n"])            
        except Exception, e:
            pass
        finally:
            output.close()
            print outFile
           
    def parseSWAPI(self, inFile, outFile):
        self.parsed = {}
        try:
            self.inFile = inFile
            if (os.path.isfile(self.inFile)):
                fileContents = open(self.inFile, "r")
                try:
                    fileLine = fileContents.readline()
                    while fileLine != '':   # Loop until EOF
                        if fileLine.find("SW_ErrCode STDAPICALLTYPE") != -1:
                            # Get function name:
                            funcName = re.search('STDAPICALLTYPE (.+?)\(', fileLine).group(1)
                            if funcName.startswith("SW_"):
                                funcName = funcName[3:]
                            self.parsed[funcName] = []
                            # Get parameter:
                            self._getFuncParameter(fileLine, funcName)
                            # Read next line until ")" found
                            while fileLine.find(")") == -1:
                                fileLine = fileContents.readline()
                                self._getFuncParameter(fileLine, funcName)
                            fileLine = fileContents.readline()
                        else:
                            # Loop to next line
                            fileLine = fileContents.readline()
                except Exception, e:
                    print "Generic Exception caught"        
                finally:
                    fileContents.close()
                    self._writeOutputToFile(outFile, self.parsed)
            else:
                raise PyCOMUtilitiesEx("%s file does not exist" % (self.inFile))
        except PyCOMUtilitiesEx, e:
            print "PyCOMUtilitiesEx exception caught: %s" % (e.str)
        except Exception, e:
            print "Generic Exception caught"

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('--version', default='', help='MarkitWire API version')
    
    args = parser.parse_args()
    if args.version != '':
        sInputFile = r"X:\\Builds\\PyCOM\\%s\\sw_api_inc\\sw_api.h" % (args.version)
        sOutputFile = r"X:\\Builds\\PyCOM\\%s\\sw_api_inc\\qtp_sw_api.h" % (args.version)
        pyUtil = PyCOMUtilities()
        pyUtil.parseSWAPI(sInputFile, sOutputFile)