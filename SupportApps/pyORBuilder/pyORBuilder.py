'''

Script: pyORBuilder.py
Author: Stephen Swannell
Description: generates xml required for importing by QTP in order to generate product OR's

'''

import os, sys, tarfile, csv

from xml.etree.ElementTree import Element, SubElement, tostring
from time import time

from mwtest_libs.mw_log import Unbuffered, RedirectOutput
from mwtest_libs.mw_xml import prettyprint
from mwtest_libs.mw_time import getTimestamp, getLastUpdateTime

DEFAULT_EXTRACTION_DIR = r'C:\\MSTestConfig\\pyOR'

class TemplateFiles():
    ''' Performs the extraction of the 2 template files
    '''

    def __init__(self, **kwargs):
        self.fldDef = kwargs.get('fldDef', 'FieldDef.txt')                              # FieldDef.txt
        self.extFlds = kwargs.get('extFlds', 'ExtraFields.txt')                         # ExtraFields.txt
        self.extractList = [self.fldDef, self.extFlds]                                  # File to extract

        self.bldBase = kwargs.get('bldBase', '//lon7netappdv01-cifs1/builds$/candidates/')                   # Base path to get build files
        self.bldVer = kwargs.get('bldVer', False)                                       # Build Version
        self.bldFile = kwargs.get('bldFile', self.bldVer + '_tms_linux6_64.tar.gz')    # Build file name
        self.fullBuildFile = os.path.join(self.bldBase, self.bldVer, self.bldFile)
        self.extractPath = kwargs.get('extractPath', DEFAULT_EXTRACTION_DIR)          # Extract Path

        self.extractFilePaths = [os.path.join(self.extractPath, self.bldVer, os.path.join('templates', self.extFlds)),
                                 os.path.join(self.extractPath, self.bldVer, os.path.join('templates', self.fldDef))]
        
    def getExtractFilePaths(self):
        return self.extractFilePaths
    
    def ExtractFiles(self, **kwargs):
        Unbuffered(sys.stdout).write("%s - INFO  : Getting Template files from file %s" % (getTimestamp(), self.fullBuildFile))
        
        try:
            with tarfile.open(self.fullBuildFile, 'r:gz') as tf:
                for tarinfo in tf:
                    if os.path.basename(tarinfo.name) in self.extractList:
                        Unbuffered(sys.stdout).write("%s - INFO  : Extracting... %s" % (getTimestamp(), tarinfo.name))
                        tf.extract(tarinfo.name, self.extractPath)
            Unbuffered(sys.stdout).write("%s - INFO  : Extraction complete." % (getTimestamp()))
            # Check extracted template files exist
            for file in self.extractFilePaths:
                try:
                   with open(file): pass
                except IOError:
                   Unbuffered(sys.stdout).write('%s - ERROR : Extraction failed for %s with error - %s' % (getTimestamp(), file, e))
            
        except Exception, e:
            Unbuffered(sys.stdout).write("%s - ERROR : %s" % (getTimestamp(), str(e)))
            
class TemplateField():
    ''' Class detailing the data for a specific field
    '''
                        #Dev Type           QTP Class
    convertQTPClass = {'combobox':          'WinComboBox',
                       'combobox (edit)':   'WinComboBox',
                       'comboeditbox':      'WinComboBox',
                       'edit':              'WinEdit',
                       'calendar':          'WinComboBox',
                       'checkbox':          'WinCheckBox',
                       'static':            '',
                       'groupbox':          '',
                       'listview':          'WinListView',
                       'grid':              'WinListView',
                       'multicombo':        'WinComboBox',
                       'button':            'WinButton'}

                             #QTP Class       QTP NativeClass
    convertQTPNativeClass = {'WinComboBox':   'ComboBox',
                             'WinEdit'    :   'Edit',
                             'WinCheckBox':   'Button',
                             'WinListView':   'SysListView32',
                             'WinButton'  :   'Button',
                             ''           :   ''}
    
    def __init__(self, product, labelEx, label, controlName, attribute, controlType, prevLabelEx='', prevWindowId=''):
        self.product = product
        self.labelEx = labelEx
        self.label = label
        self.controlName = controlName
        self.attribute = attribute
        self.controlType = controlType
        self.prevLabelEx = prevLabelEx
        # Workaround for strange characters in EqInVar Docs Type AEJ Master
        if self.controlType.lower() == 'static':
            self.controlName = 'Default Static Text'

        self.dupPagePrefix = ''
        if len(self.labelEx) > len(self.label):
            self.dupPagePrefix = self.labelEx.replace(self.label, '')

        if self.product == 'Equity Dispersion Share Component' and self.label <> 'Defaults':
            # Workaround for EDSC which is a subwin dialog not a window like other products
            self.label = 'SubWin'

        if self.dupPagePrefix <> '':
            self.orKey = '%s|%s %s' % (self.label, self.dupPagePrefix.strip(), self.tidyControlName(self.controlName))
        else:
            self.orKey = '%s|%s' % (self.label, self.tidyControlName(self.controlName))
        self.qtpClass = self.convertQTPClass[self.controlType.lower()]
        self.qtpNativeClass = self.convertQTPNativeClass[self.qtpClass]
        
        if self.prevLabelEx == self.labelEx:
            # Labels are same so increment window id
            self.windowId = int(prevWindowId) + 1
        else:
            # Labels differ so reset variables
            self.prevLabelEx = self.labelEx
            self.windowId = 101
        
        if self.orKey in ['Create|Product', 'SubWin|Product']:
            self.windowId = 3017

        if self.orKey == 'Create|Offline Product Type':
            # Workaround for ORCS products which do not contain Defaults
            self.windowId = 101
            
        if self.product == 'Equity Dispersion Share Component' and self.orKey == 'Defaults|Product':
            # Workaround for EDSC product which has 2 Products comboboxes
            self.orKey = 'SubWin|Product'

    def tidyControlName(self, controlName):
        tidy = controlName
        for find,repl in [["&",     ""],
                          [">",     "gt;"],
                          ["<",     "lt;"],
                          ["|",     "brvbar;"],
                          [chr(34), "quot;"]]:
            tidy = tidy.replace(find, repl)
        return tidy

    def getProduct(self):
        return self.product

    def getControlName(self):
        return self.controlName

    def getORKey(self):
        return self.orKey
    
    def getQtpClass(self):
        return self.qtpClass

    def getWindowId(self):
        return self.windowId

    def getNativeClass(self):
        return self.qtpNativeClass
    
    def getTemplateFieldDetails(self):
        return '%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s' % (str(self.product), str(self.labelEx), str(self.label), str(self.controlName), str(self.attribute), str(self.controlType), str(self.qtpClass), str(self.qtpNativeClass), str(self.orKey), str(self.windowId), str(self.dupPagePrefix))

    def getTemplateFieldHeader(self):
        return 'product,labelEx,label,controlName,attribute,controlType,qtpClass,qtpNativeClass,orKey,windowId,dupPagePrefix'
    
class AllTemplateFields():
    ''' Class detailing all the data fields for all products
    '''
    def __init__(self, **kwargs):
        self.extractFilePaths = kwargs.get('extractFilePaths', False)               # Extracted template files
        self.extractPath = kwargs.get('extractPath', DEFAULT_EXTRACTION_DIR)        # Extract Path
        self.bldVer = kwargs.get('bldVer', False)                                   # Build Version
        self.majorBldVer = self.bldVer.split('_')[1]                                # Major build version
        self.minorBldVer = self.bldVer.split('_')[2]                                # Minor build version
        self.convertMinorBldVer()
        self.templateKeys = ['product', 'labelEx', 'label', 'controlName', 'attribute', 'controlType']  # Columns in template files
        self.templateFields = {}                                                    # Dictionary to contain all fields
        self.prevTab = ''                                                           # Used to determine when fields change to a different Tab
        self.prevWindowId = ''                                                      # Used to increment previous window id
        self.skipProducts = ['Broker Query', 'CDS Index Data', 'Common', 'Equity Data', 'RERO', 'Tracker Query']    # Products to skip generation

    def convertMinorBldVer(self):
        self.minorBldVer = self.minorBldVer.replace("A", "_1")
        self.minorBldVer = self.minorBldVer.replace("B", "_2")
        self.minorBldVer = self.minorBldVer.replace("C", "_3")
        self.minorBldVer = self.minorBldVer.replace("D", "_4")
        self.minorBldVer = self.minorBldVer.replace("E", "_5")
    def populateFields(self):
        #loop through files
        for file in self.extractFilePaths:
            with open(file) as file_object:
                Unbuffered(sys.stdout).write("%s - INFO  : Parsing file %s" % (getTimestamp(), file))
                for line in csv.DictReader(file_object, fieldnames=self.templateKeys, delimiter='\t'):
                    # each line is stored in a dictionary - we convert it to class then store it in templateFields class
                    product = line['product']
                    if product not in self.skipProducts:
                        if not self.templateFields.has_key(product):
                            # create the product dictionary key
                            self.templateFields[product] = {}
                            self.templateFields[product]['fldCount'] = 0

                        self.templateFields[product]['fldCount'] += 1
                        self.templateFields[product][self.templateFields[product]['fldCount']] = TemplateField(line['product'], line['labelEx'], line['label'], line['controlName'], line['attribute'], line['controlType'], self.prevTab, self.prevWindowId)
                        self.prevTab = line['labelEx']
                        self.prevWindowId = self.templateFields[product][self.templateFields[product]['fldCount']].getWindowId()
        #debug: output all fields details
        for product in self.templateFields.keys():
            fldFile = os.path.join(self.extractPath, self.bldVer, 'templates', 'FieldDetails_%s_%s_%s.csv' % (product, self.majorBldVer, self.minorBldVer))
            with open(fldFile, 'w+') as f:
                fldCount = self.templateFields[product]['fldCount']
                for loop in range(1, fldCount+1):
                    field = self.templateFields[product][loop]
                    # Output to file
                    if loop == 1: f.write(field.getTemplateFieldHeader())
                    f.write('\n%s' % (field.getTemplateFieldDetails()))
                
    def generateORXML(self):
        xmlTempPath = os.path.join(self.extractPath, self.bldVer, 'xml')
        if not os.path.exists(xmlTempPath):
            os.makedirs(xmlTempPath)
        for product in self.templateFields.keys():
            Unbuffered(sys.stdout).write("%s - INFO  : generating OR XML file for %s" % (getTimestamp(), product))
            fldCount = self.templateFields[product]['fldCount']
            xmlFile = os.path.join(xmlTempPath, 'TraderClient_%s_%s_%s.xml' % (product, self.majorBldVer, self.minorBldVer))
                
            if product == 'Equity Dispersion Share Component':
                # Start building XML
                root = Element('qtpRep:ObjectRepository', {'xmlns:qtpRep': "http://www.mercury.com/qtp/ObjectRepository"})
                objs = SubElement(root, 'qtpRep:Objects')
                obj = SubElement(objs, 'qtpRep:Object', {'Class': "Dialog", 'Name': "MarkitWireTC_Equity Dispersion Share Component"})
                props = SubElement(obj, 'qtpRep:Properties')
                prop = SubElement(props, 'qtpRep:Property', {'Name': "text", 'Hidden': "0", 'ReadOnly': "0", 'Type': "STRING"})
                value = SubElement(prop, 'qtpRep:Value', {'RegularExpression': "0"})
                value.text = 'Find Share'
                prop = SubElement(props, 'qtpRep:Property', {'Name': "nativeclass", 'Hidden': "0", 'ReadOnly': "0", 'Type': "STRING"})
                value = SubElement(prop, 'qtpRep:Value', {'RegularExpression': "0"})
                value.text = '#32770'
                basicId = SubElement(obj, 'qtpRep:BasicIdentification')
                propRef = SubElement(basicId, 'qtpRep:PropertyRef')
                propRef.text = 'text'
                propRef = SubElement(basicId, 'qtpRep:PropertyRef')
                propRef.text = 'nativeclass'
                customRepl = SubElement(obj, 'qtpRep:CustomReplay')
                behav = SubElement(customRepl, 'qtpRep:Behavior', {'Name': "simclass", 'Type': "STRING"})
                behav.text = 'Afx:00400000:0:00000000:00000000:03090E2B'
                comments = SubElement(obj, 'qtpRep:Comments')
                comment = SubElement(comments, 'qtpRep:Comment', {'Name': 'miccommentproperty'})
                lastUpdate = SubElement(obj, 'qtpRep:LastUpdateTime')
                lastUpdate.text = getLastUpdateTime()
                chdObjects = SubElement(obj, 'qtpRep:ChildObjects')
                for loop in range(1, fldCount+1):
                    field = self.templateFields[product][loop]
                    if field.getQtpClass() <> '':
                        # Skip static and groupbox objects
                        chdObjects.append(self.generateFieldXML(field.getQtpClass(), field.getORKey(), field.getWindowId(), field.getNativeClass()))
                # write xml footer tags
                metadata = SubElement(root, 'qtpRep:Metadata')
            else:
                # Start building XML
                root = Element('qtpRep:ObjectRepository', {'xmlns:qtpRep': "http://www.mercury.com/qtp/ObjectRepository"})
                objs = SubElement(root, 'qtpRep:Objects')
                obj = SubElement(objs, 'qtpRep:Object', {'Class': "Window", 'Name': "MarkitWireTC_ProductSpecific"})
                props = SubElement(obj, 'qtpRep:Properties')
                prop = SubElement(props, 'qtpRep:Property', {'Name': "text", 'Hidden': "0", 'ReadOnly': "0", 'Type': "STRING"})
                param = SubElement(prop, 'qtpRep:Parameter', {'Type': "Repository"})
                param.text = '\"TC_Product_WinTitle\"'
                basicId = SubElement(obj, 'qtpRep:BasicIdentification')
                propRef = SubElement(basicId, 'qtpRep:PropertyRef')
                propRef.text = 'text'
                customRepl = SubElement(obj, 'qtpRep:CustomReplay')
                behav = SubElement(customRepl, 'qtpRep:Behavior', {'Name': "simclass", 'Type': "STRING"})
                behav.text = 'Afx:00400000:0:00000000:00000000:03090E2B'
                comments = SubElement(obj, 'qtpRep:Comments')
                comment = SubElement(comments, 'qtpRep:Comment', {'Name': 'miccommentproperty'})
                lastUpdate = SubElement(obj, 'qtpRep:LastUpdateTime')
                lastUpdate.text = getLastUpdateTime()
                chdObjects = SubElement(obj, 'qtpRep:ChildObjects')
                for loop in range(1, fldCount+1):
                    field = self.templateFields[product][loop]
                    if field.getQtpClass() <> '':
                        # Skip static and groupbox objects
                        chdObjects.append(self.generateFieldXML(field.getQtpClass(), field.getORKey(), field.getWindowId(), field.getNativeClass()))
                            
                # Write common xml footer
                params = SubElement(root, 'qtpRep:Parameters')
                param = SubElement(params, 'qtpRep:Parameter', {'Name': "TC_Product_WinTitle"})
                desc = SubElement(param, 'qtpRep:Description')
                metadata = SubElement(root, 'qtpRep:Metadata')
                
            # Output to file
            with open(xmlFile, 'w+') as f:
                f.write(prettyprint(tostring(root), False))
            
    def generateFieldXML(self, fldClass, fldName, propWinId, propNatCls):
        obj = Element('qtpRep:Object', {'Class': fldClass, 'Name': fldName})
        props = SubElement(obj, 'qtpRep:Properties')
        prop = SubElement(props, 'qtpRep:Property', {'Name': 'window id', 'Hidden': '0', 'ReadOnly': '0', 'Type': 'NUMBER'})
        value = SubElement(prop, 'qtpRep:Value', {'RegularExpression': '0'})
        value.text = str(propWinId)
        prop = SubElement(props, 'qtpRep:Property', {'Name': 'nativeclass', 'Hidden': '0', 'ReadOnly': '0', 'Type': 'STRING'})
        value = SubElement(prop, 'qtpRep:Value', {'RegularExpression': '0'})
        value.text = propNatCls
        basicId = SubElement(obj, 'qtpRep:BasicIdentification')
        propRef = SubElement(basicId, 'qtpRep:PropertyRef')
        propRef.text = 'window id'
        propRef = SubElement(basicId, 'qtpRep:PropertyRef')
        propRef.text = 'nativeclass'
        customRepl = SubElement(obj, 'qtpRep:CustomReplay')
        behav = SubElement(customRepl, 'qtpRep:Behavior', {'Name': 'simclass', 'Type': 'STRING'})
        behav.text = propNatCls
        comments = SubElement(obj, 'qtpRep:Comments')
        comment = SubElement(comments, 'qtpRep:Comment', {'Name': 'miccommentproperty'})
        lastUpdate = SubElement(obj, 'qtpRep:LastUpdateTime')
        lastUpdate.text = getLastUpdateTime()
        return obj

    def generateOR(self):
        # Create dir if needed
        xmlPath = os.path.join(self.extractPath, self.bldVer, 'xml')
        orPath = os.path.join(self.extractPath, self.bldVer, 'or')
        if not os.path.exists(orPath):
            os.makedirs(orPath)
        for product in self.templateFields.keys():
            self.generate_OR_from_XML(product, xmlPath, orPath)

    def generate_OR_from_XML(self, product, xmlPath, orPath):
        import win32com.client
        # create OR Util object
        orUtil = win32com.client.Dispatch("Mercury.ObjectRepositoryUtil")
        Unbuffered(sys.stdout).write("%s - INFO  : generating OR file for %s" % (getTimestamp(), product))
        xmlFile = os.path.join(xmlPath, 'TraderClient_%s_%s_%s.xml' % (product, self.majorBldVer, self.minorBldVer))
        orFile = os.path.join(orPath, 'TraderClient_%s_%s_%s.tsr' % (product, self.majorBldVer, self.minorBldVer))  # orUtil errors if orFile already exists, so delete it
        try:
            if os.path.isfile(orFile):
                Unbuffered(sys.stdout).write("%s - INFO : Deleting file %s" % (getTimestamp(), orFile))
                os.unlink(orFile)
        except Exception, e:
            Unbuffered(sys.stdout).write("%s - ERROR : %s" % (getTimestamp(), e))

        orUtil.ImportFromXML(xmlFile, orFile)

if __name__ == '__main__':
    start = time()
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('--bldVer', default='SW_15_0_347317', help='MarkitWire API version')
    parser.add_argument('--extractPath', default='C:\\pyORBuilder')
    parser.add_argument('--logFile', default='C:\MSTestConfig\createQTPOR.log', help='full path of output log file')

    args = parser.parse_args()

    print 'Using Build Version: %s' % (args.bldVer)
    print 'Logging to: %s' % (args.logFile)
    print 'Extracting to: %s' % (os.path.join(args.extractPath, args.bldVer))
    out = RedirectOutput(args.logFile)

    try:
        kwargs = {'bldVer': args.bldVer,
                  'extractPath': args.extractPath}
        templateFiles = TemplateFiles(**kwargs)
        templateFiles.ExtractFiles()

        kwargs['extractFilePaths'] = templateFiles.getExtractFilePaths()
        allFields = AllTemplateFields(**kwargs)
        allFields.populateFields()
        allFields.generateORXML()
        allFields.generateOR()
        finish = time()
        Unbuffered(sys.stdout).write("%s - INFO  : Time taken %.4f" % (getTimestamp(), finish-start))
        out.restore()
        print "Time taken %.4f" % (finish-start)
    except Exception, e:
        Unbuffered(sys.stdout).write("%s - ERROR : %s" % (getTimestamp(), e))
        out.restore()
        print "Error occurred. Please check the log file."

