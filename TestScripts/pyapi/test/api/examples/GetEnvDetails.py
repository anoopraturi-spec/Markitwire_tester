
import os
from pyapi.swxml import Print, Parse, GetValue
def getEnvDetails():
    # Based on SW_UNIT_TEST_HOST
    env = os.environ.get('SW_UNIT_TEST_HOST', ':').split(':')[0]
    print env
        
    # Look up host in M:\MarkitWire_QTP\EnvSetup\bin\Release\config.xml
    envConfigXML = Parse(open(r'M:\MarkitWire_QTP\EnvSetup\bin\Release\config2.xml').read())
    #print Print(envConfigXML)
    envCertIni = GetValue(envConfigXML, '//config/platforms/platform[@id="%s"]/tunnelCertIni' % env)
    print envCertIni
    import shutil
    shutil.copyfile(envCertIni, r'C:\PyCOM\bin\pyapi.ini')
    
        #self.assertTrue(set(env).issubset(tmsList))
        
        
        
                
#    print Print(Parse(envConfigXML))
    # Get Certificate details

getEnvDetails()