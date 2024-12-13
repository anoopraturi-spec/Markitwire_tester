#!/usr/bin/python

import re
import os
import sys
import dependencies
# Parse command line
from optparse import OptionParser

class ErrorDetails(object):

    """ Simple class to encapsulate all of the details required to represent an error.  Additionally
        this has a comparison function to enable sorting of collections of this class.     """

    errorId = 0
    errorCode = ""
    errorText = ""

    def __init__ ( self, errorId,  errorCode, errorText ):

        self.errorId = int( errorId )
        self.errorCode = errorCode
        self.errorText = errorText

    def __cmp__(self, other):

        if self.errorId == other.errorId:
            return cmp( self.errorCode, other.errorCode)
        else:
            if self.errorId < other.errorId:
                return -1
            else:
                return 1

    def __str__(self):
        return str(self.errorId) + ': ' + self.errorCode + ' - ' + self.errorText


class ErrorCodeListParser(object):

    """ This class will parse the error codes template file and generate C++ files which contain
        the error code IDs for the user to access the errors efficiently within the source code"""

    # Stores the mapping of error defines to their respective IDs
    errorDefines = {}

    # Stores the mapping of error define names to the respective error info
    errorInfos = []

    # The complete error information.
    errors = []

    # The number of scope which have been opened, this should be zero at the end of parsing a file.
    openScopes = 0

    # Intermediate error info used in the parsing of the template file.
    tempErrorInfo = 0

    errorCodesHeaderFile = ""
    errorMessageFile = ""
    errorCodesTemplateFile = ""
    gSoapHeaderFile = ""

    def __init__(self, inputFile, bldRoot, gSoapRoot, diagnosticsRoot ):
        self.errorCodesHeaderFile = os.path.join( bldRoot, ("res_resourcecodes.h") )
        self.errorMessageFile = os.path.join( bldRoot, ("res_resourcemessages.cpp") )
        self.resourceCodesFile = os.path.join( diagnosticsRoot, ("resource_codes.txt") )
        self.errorCodesTemplateFile = inputFile
        self.gSoapHeaderFile = os.path.join( gSoapRoot, ("swerr_error.h") )

    class ParsingError(Exception):

        """An error occured when parsing the PDF template for error codes."""

        def __init__(self, value):
            self.value = value

    class MissingDataError(Exception):

        """ An error occured when parsing the PDF template for error codes.
            We were unable to find an attribute we were expecting to find."""

        def __init__(self, value):
            self.value = value

    class ErrorInfo(object):

        """Simple struct to group info retrieved about an error together."""

        tag  = ""
        code = ""
        msg  = ""

        def isValid(self):
            return self.tag != "" and self.code != "" and self.msg != ""

        def __str__(self):
            return str(self.tag) + ': ' + self.code + ' - ' + self.msg

    def run(self, generateDiagnosticsFile = False):

        # Only rebuild if we need to
        targets = [self.errorCodesHeaderFile, self.errorMessageFile, self.gSoapHeaderFile]
        deps = [__file__, self.errorCodesTemplateFile]
        generateFile = dependencies.IsTargetOutOfDate(targets, deps)

        if generateFile or generateDiagnosticsFile:
            try:
                # First parse the templates to get the error information
                self.parse()

            except ErrorCodeListParser.ParsingError, details:
                print 'Error parsing the templates: Line number:', details.lineNumber, ',', details.value

        if generateDiagnosticsFile:
            generateFile = False # If generating diagnostics then don't generate resource files.
            self.generateDiagnosticsFile()

        # If the error code template has been updated then regenerate the error code source files from this.
        if generateFile:
            # Now generate the C++ resource files containing the errors.
            self.generateErrorFiles()


    def generateDiagnosticsFile(self):

        diagnosticsFile = open( self.resourceCodesFile, 'w' )
        try:
            for error in self.errors:
                diagnosticsFile.write( str(error.errorId) + ":" + error.errorCode + " - " + error.errorText + "\n" )

        finally:
            diagnosticsFile.close()

    def generateErrorFiles(self):

        self.generateErrorCodesFile()
        self.generateErrorMessagesSourceFile()
        self.generateGSoapErrorCodesFile()

    def generateGSoapErrorCodesFile(self):

        gSoapHeaderFile = open( self.gSoapHeaderFile, 'w' )
        try:

            for error in self.errors:
                errorName = error.errorCode
                # If the error name starts in "Api" then strip that off for the perpose of the GSoap interface.
                if ( errorName[0:2] == "Api"):
                    errorName = errorName[3:len(errorName)]

                gSoapHeaderFile.write( '// ' + str(error.errorText) + '\n' )
                gSoapHeaderFile.write( '#define SWERR_'+ errorName + " " + str(error.errorId) + "\n\n")
        finally:
            gSoapHeaderFile.close()

    def generateErrorCodesFile(self):

        headerFile = open( self.errorCodesHeaderFile, 'w' )
        try:
            headerInfo = '''//---------------------------------------------------------------------
// Defines the messages resource provider for user
// Author: This file is auto generated, do not edit directly
//---------------------------------------------------------------------
// Copyright MarkitSERV 2002-2010. All rights reserved.
//---------------------------------------------------------------------
#ifndef SW_RES_ERROR_CODES_H
#define SW_RES_ERROR_CODES_H
#if defined (_MSC_VER) && _MSC_VER > 1000
#pragma once
#endif
#ifndef SW_COMN_PLATFORM_H
#error comn_platform.h must be included first by the CPP file
#endif

namespace SwapsWire
{
    namespace Res
    {
'''
            headerFile.write( headerInfo )

            for error in self.errors:
                headerFile.write( '        const unsigned int '+ error.errorCode + " = " + str(error.errorId) + ";\n")

            footerInfo = '''    }
}

#endif
'''
            headerFile.write( footerInfo )
        finally:
            headerFile.close()

    def generateErrorMessagesSourceFile(self):

        sourceFile = open( self.errorMessageFile, 'w' )

        try:
            headerInfo = '''//---------------------------------------------------------------------
// Defines the messages resource provider for user
// Author: This file is auto generated, do not edit directly
//---------------------------------------------------------------------
// Copyright MarkitSERV 2002-2010. All rights reserved.
//---------------------------------------------------------------------
#include <comn_lib/comn_platform.h>
#include <comn_lib/comn_exception.h>
#include "res_resourcecodes.h"
#include <algorithm>

namespace SwapsWire
{
    namespace Res
    {
        const char* ErrorList = "Resource Error Codes";

        struct Error
        {
            const unsigned int Id;
            const char* pKey;
            const char* pMessage;

            bool operator < ( const Error& rRhs ) const
            {
                return Id < rRhs.Id;
            }
        };

        static const Error ERROR_TABLE[] =
        {
'''
            sourceFile.write( headerInfo )

            for error in self.errors:
                sourceFile.write( '            { ' + error.errorCode + ', "' + error.errorCode + '", "' + error.errorText + '"},\n')

            footerInfo = '''        };

        //! Perform a binary search through the table to find the element that has been requested.
        void GetErrorInfo( const unsigned int errorId, const char** pKey, const char** ppMessage )
        {
            const int errorTableSize = sizeof(ERROR_TABLE) / sizeof( ERROR_TABLE[0] );
            const Error* pStart = ERROR_TABLE;
            const Error* pEnd   = ERROR_TABLE + errorTableSize;
            const Error searchElement = { errorId, "",  ""};

            const Error* pElement = std::lower_bound( pStart, pEnd, searchElement );

            const char* pLocalKey = 0;
            const char* pLocalMessage = 0;

            // If we have not found the item then pass null to inform the user
            if ( pElement != pEnd && pElement->Id == errorId )
            {
                // The error item has been found, assert information is valid and return the message.
                SW_ASSERT( pElement );
                SW_ASSERT( pElement->pKey );
                SW_ASSERT( pElement->pMessage );
                pLocalKey       = pElement->pKey;
                pLocalMessage   = pElement->pMessage;
            }

            if ( pKey )
            {
                *pKey = pLocalKey;
            }

            if ( ppMessage )
            {
                *ppMessage = pLocalMessage;
            }
        }

        void GetErrorInfo( const unsigned int errorId, std::string* pKey, std::string* pMessage)
        {
            const char* pLocalKey = 0;
            const char* pLocalMessage = 0;

            GetErrorInfo( errorId, &pLocalKey, &pLocalMessage );

            if ( pKey )
            {
                *pKey = pLocalKey;
            }

            if ( pMessage )
            {
                *pMessage = pLocalMessage;
            }
        }

    }
}
'''
            sourceFile.write( footerInfo )
        finally:
            sourceFile.close()

    def parse(self):

        errorFile = open( self.errorCodesTemplateFile, 'r' )

        self.tempErrorInfo = self.ErrorInfo()

        lineNumber = 0
        try:
            for line in errorFile:

                lineNumber += 1

                if self.isOpenScope( line ):
                    self.doOpenScope()
                    continue

                if self.isCloseScope( line ):
                    self.doCloseScope()
                    continue

                if self.isDefine( line ):
                    self.doParseDefine( line )
                    continue

                if self.isValue( line ):
                    self.doParseValue( line )
                    continue

                if self.isData( line ):
                    self.doParseData( line )
                    continue

                if self.isDescription( line ):
                    self.doParseDescription( line )
                    continue
        except ErrorCodeListParser.ParsingError, details:
            details.lineNumber = lineNumber
            raise

        # Flush buffer to file.
        errorFile.close()

        # Now we have all of the releveant information lets reconstruct the error data.
        self.reconstructErrorData()

    def reconstructErrorData(self):

        assert( len( self.errorDefines ) == len( self.errorInfos ) )

        for error in self.errorInfos:
            self.errors.append( ErrorDetails( self.errorDefines[ error.tag ], error.code, error.msg ) )
        # Have to keep these in error enum order so the lower_bound() search in the generated code works
        self.errors = sorted(self.errors)

    def doOpenScope(self):
        self.openScopes += 1
        assert( self.openScopes <= 2 ) # For the template file being parsed there should never be more than 2 scopes, this could potnetially change in the future.

    def doCloseScope(self):

        # If we are about to leave the a value node in the list then reset the error info
        if self.openScopes == 2:

            if self.tempErrorInfo.isValid():
                self.errorInfos.append( self.tempErrorInfo )
            else:
                # We don't know which element is missing data
                if self.tempErrorInfo.tag == "":
                    assumedMissingElement = self.errorDefines[ len(self.errorDefines): ]
                    #  If we have still failed to get a valid name then provide some useful information to the user.
                    if assumedMissingElement == "":
                        assumedMissingElement = "Uknown Element"
                # It ok, we know which element is missing date
                else:
                    missingElement = self.tempErrorInfo.tag
                raise MissingDataError("Error: There is missing data or desciption tags for element " + missingElement)

            # Reset now we are sure we collected all the required information
            self.tempErrorInfo = self.ErrorInfo()

        self.openScopes -= 1
        assert( self.openScopes >= 0 ) # Should never go below zero scopes

    def doParseDefine(self, text):
        errorDefine = self.getErrorDefine( text )
        # If we have found a line with a define matching the format we expect then search for the matching list entry
        if errorDefine is not None:
            # don't allow duplicate keys (bug 35002)
            if errorDefine[0] in self.errorDefines:
                raise ErrorCodeListParser.ParsingError('Duplicate key in \"define\": ' + errorDefine[0] )
            self.errorDefines[ errorDefine[0] ] = errorDefine[1]
        # else inform the user of an error in the define format expected
        else:
            raise ErrorCodeListParser.ParsingError('Unable to parse \"define\", unexpected format: \"' + text.strip() + '\"' )

    def doParseValue(self, text):
        errorValue = self.getErrorValue( text )
        # If we have found a line with a define matching the format we expect then seach for the matching list entry
        if errorValue is not None:
            self.tempErrorInfo.tag = errorValue
        # else inform the user of an error in the value format expected
        else:
            raise ErrorCodeListParser.ParsingError('Unable to parse "value", unexpected format: \"' + text.strip() + '\"' )

    def doParseData(self, text):
        # We should be 2 scopes deep
        assert( self.openScopes == 2 )

        # Attempt to parse the error data
        errorData = self.getErrorData( text )

        # If we have found a line with a data tag matching the format we expect then seach for the matching list entry
        if errorData is not None:
            self.tempErrorInfo.code = errorData
        # else inform the user of an error in the define format expected
        else:
            raise ErrorCodeListParser.ParsingError('Unable to parse \"data\", unexpected format: \"' + text.strip() + '\"' )

    def doParseDescription(self, text):
        # We should be 2 scopes deep
        assert( self.openScopes == 2 )

        # Attempt to parse the error data
        errorDescription = self.getErrorDescription( text )

        # If we have found a line with a desciption tag matching the format we expect then seach for the matching list entry
        if errorDescription is not None:
            self.tempErrorInfo.msg = errorDescription
        # else inform the user of an error in the define format expected
        else:
            raise ErrorCodeListParser.ParsingError('Unable to parse \'desciption\', unexpected format: \"' + text.strip() + '\"' )

    def getErrorDefine(self, text):
        p = re.match('\s*#define:\s*(ec_[A-Za-z0-9_]*)\s*=\s*([0-9]*)', text)
        if p is not None:
            return [p.group(1), p.group(2)]

    def getErrorValue(self, text):
        p = re.match('\s*value:\s*(ec_[A-Za-z0-9_]*)\s*\n', text)
        if p is not None:
            return p.group(1)

    def getErrorData(self, text):
        p = re.match('\s*data:\s*([A-Za-z0-9_]*)\s*\n', text)
        if p is not None:
            return p.group(1)

    def getErrorDescription(self, text):
        p = re.match('\s*description:\s*(.*)', text)
        if p is not None:
            return p.group(1)

    def isOpenScope(self, text):
        return re.match('\s*\{\s*', text) is not None

    def isCloseScope(self, text):
        return re.match('\s*\}\s*', text) is not None

    def isDefine(self, text):
        return re.match('.*#define:.*', text) is not None

    def isValue(self, text):
        return re.match('.*value:.*', text) is not None

    def isData(self, text):
        return re.match('.*data:.*', text) is not None

    def isDescription(self, text):
        return re.match('.*description:.*', text) is not None

def main():

    parser = OptionParser()
    parser.add_option('-t', '--text-file', dest='text_file', default=None, help='Generate a text file in human readable from which contians as the resource codes, useful for testing')
    parser.add_option('-i', '--input-file', dest='input_file', default=None, help='Specify an input file')
    parser.add_option('-o', '--output-directory', dest='output_directory', default=None, help='Specify an output directory')
    parser.add_option('-g', '--gsoap-output-directory', dest='gsoap_output_directory', default=None, help='Specify an output directory for the G Soap Headers')
    (options, args) = parser.parse_args()

    diagnosticsRoot = ""
    runDiagnostics  = options.text_file is not None
    if ( runDiagnostics ):
        diagnosticsRoot = options.text_file
        options.output_directory = ""

    if ( options.input_file is None ):
        sys.exit( 1 , "Input file not specified, you must specify the template file to parse")

    if ( options.output_directory is None and not runDiagnostics):
        sys.exit( 1 , "Output path not specified, you must specify the build output root")

    gSoapOutputDirectory = options.output_directory
    if ( options.gsoap_output_directory is not None):
        gSoapOutputDirectory = options.gsoap_output_directory
        if (not os.access( options.gsoap_output_directory, os.F_OK) ):
            os.mkdir( options.gsoap_output_directory )

    ecp = ErrorCodeListParser(options.input_file, options.output_directory, gSoapOutputDirectory, diagnosticsRoot)
    ecp.run(runDiagnostics)

if __name__ == "__main__":

    main()


