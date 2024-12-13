import pyscal
from pyscal.test.reporting import *

def GetBestIssuerLEI(user, parms):
    return "ISSUER_FOR_{};LEI_FOR_{}_ISSUER_FOR_{}".format(parms[1], parms[1], parms[1])

def GetLEI(user, parms):
    return "TYPE_FOR_{};LEI_FOR_{}_ISSUER_FOR_{}".format(parms[1], parms[1], parms[1])

c = fw.serverFunctionCache
c[('GetBestIssuerLEI', '*', '*', '*')] = GetBestIssuerLEI
c[('GetLEI', '*', '*')] = GetLEI

def createIRS():

    # Create an IRS
    irs = pyscal.Entity("Single Currency Interest Rate Swap", fw.factories)
    irs['Currency'] = 'USD'
    irs['Tenor'] = '1y'
    irs.nextButton()
    irs.applicationId = 12345
    attrs = [
        ('Direction A', 'Pay'),
        ('Participant A', pyscal.static_data.bka.id),
        ('Participant B', pyscal.static_data.bkb.id),
        ('Party A', pyscal.static_data.traderA.defaultLE.bic),
        ('Party B', pyscal.static_data.traderB.defaultLE.bic),
        ('Book ID', 'Book 1'),
        ('Fixed Rate' , 5.0),
        ('Notional', 1000000),
        ('USI', 'mock_usi_value'),
        ('USI Namespace', '101MARKSRV'),
        ('DF Reporting Side', irs['Originator']),
        ('Price Forming Event', True),
        ]
    for name, value in attrs:
        irs[name] = value
    assert irs.isValid()
    return irs

def CompleteDirectDeal(entity):
    entity.save()
    entity = entity.createNewMinorVersion(pyscal.static_data.traderB.userName, 'Recipient')
    entity['Process State'] = 'Done'
    entity['Private Booking State'] = 'Released'
    entity['HK Within Jurisdiction'] = True
    entity['HK Report CONF'] = 'Yes if HKMA'
    entity['HK Report PTC'] = 'Yes if HKMA'
    entity['HK Intermediary Via'] = 'Direct'
    if entity['USI To UTI Copy Enabled']:
        entity['HK UTI Namespace'] = entity['USI Namespace']
    else:
        entity['HK UTI Namespace'] = '0000452A'
    entity = entity.createNewMinorVersion(pyscal.static_data.traderA.userName, 'Originator')
    entity['Process State'] = 'Done'
    entity['Private Booking State'] = 'Released'
    if not entity.isValid():
        print entity.validate()
    assert entity.isValid()
    return entity

def position_summary(position):
    return (position['Submitted For'], position['USI Value'], position['Regulators'])

