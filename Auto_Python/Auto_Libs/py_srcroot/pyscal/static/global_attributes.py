
# Any sensible default 'Global Attributes' to get system to look like it's working
def GetDefaultGlobalAttributes():

    return {
            # attrs for 'GetGlobalAttribute' should be 'name:value'
            'AnonymousCounterparty':'NDLEXXXX',
            'MandatoryClearCompDates': '11/03/2013;10/06/2013;09/09/2013',
            'MandatoryClearCompDatesiTraxx': '26/04/2013;25/07/2013;23/10/2013',
            'MergeDFODRFReports': 'T',
            ('ESMA_GlobalSwitch', 'ESMA_GlobalSwitch Interest Rate Products'): '3',
            ('ESMA_GlobalSwitch', 'ESMA_GlobalSwitch Credit Derivatives'): '3',
            ('ESMA_GlobalSwitch', 'ESMA_GlobalSwitch Equity Derivatives'): '3',
            ('ESMA_GlobalSwitch', 'ESMA_GlobalSwitch Other'): '3',
            ('JFSA_GlobalSwitch', 'JFSA_GlobalSwitch Interest Rate Products'): '3',
            ('JFSA_GlobalSwitch', 'JFSA_GlobalSwitch Credit Derivatives'): '3',
            ('JFSA_GlobalSwitch', 'JFSA_GlobalSwitch Equity Derivatives'): '3',
            ('JFSA_GlobalSwitch', 'JFSA_GlobalSwitch Other'): '3',
            ('HKMA_GlobalSwitch', 'HKMA_GlobalSwitch Interest Rate Products'): '3',
            ('HKMA_GlobalSwitch', 'HKMA_GlobalSwitch Credit Derivatives'): '3',
            ('HKMA_GlobalSwitch', 'HKMA_GlobalSwitch Equity Derivatives'): '3',
            ('HKMA_GlobalSwitch', 'HKMA_GlobalSwitch Other'): '3',
            'SGDDeprecationDate': '01/09/2013',
            'EURIBORReutersDeprecationDate': '01/10/2013',
            'NOKDKKDeprecationDate': '18/10/2013',

            # attrs for 'GetGlobalAttributeForName' should be '(attribute,name):value'

           }

