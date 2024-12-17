__author__ = 'rachel.beth'

from pyapi.swxml import *
from pyapi.util import *


USIUTIPATH = '//swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction='
PRIORBLOCKPATH = '//swml:swPartyReportingRegimeInformation[swml:swJurisdiction='
NOVFEEPATH = '//swml:swNovationFeeTradeReportingDetails/swml:swReportingRegimeInformation'

SW_USIDF = USIUTIPATH + '"DoddFrank"]/swml:swUniqueTransactionId/'
SW_USIESMA = USIUTIPATH +'"ESMA"]/swml:swUniqueTransactionId/'
SW_PRIORUSI = PRIORBLOCKPATH +'"DoddFrank"]/swml:swRelatedTradeId[swml:swRelationshipType="PriorUSI"]/'
SW_BLOCKUSI = PRIORBLOCKPATH +'"DoddFrank"]/swml:swRelatedTradeId[swml:swRelationshipType="BlockUSI"]/'
SW_PRIORUTI_ES = PRIORBLOCKPATH +'"ESMA"]/swml:swRelatedTradeId[swml:swRelationshipType="PriorUTI"]/'
SW_BLOCKUTI_ES = PRIORBLOCKPATH +'"ESMA"]/swml:swRelatedTradeId[swml:swRelationshipType="BlockUTI"]/'
SW_USINOVFEE_DF = NOVFEEPATH +'[swml:swJurisdiction="DoddFrank"]/swml:swUniqueTransactionId/'
SW_PRIORUSINOVFEE_ESMA = NOVFEEPATH + PRIORBLOCKPATH + '"DoddFrank"]/swml:swRelatedTradeId[swml:swRelationshipType="PriorUSI"]/'
SW_BLOCKUSINOVFEE = NOVFEEPATH + PRIORBLOCKPATH + '"DoddFrank"]/swml:swRelatedTradeId[swml:swRelationshipType="BlockUSI"]/'

USIVALUE = 'swTradeId'
USINAMESPACE = 'swIssuer'

def FindOrAddPartiesToSwdml(swdml, partyLE, partyName=None, hash=''):
        existing = EvalXPath(swdml, "//fpml:party[fpml:partyId='%s']/@id" % partyLE)
        if existing:
            return hash + existing[0]

        if partyName is None:
            partyName = partyLE
        parties = EvalXPath(swdml, "//fpml:party/@id")
        print parties

        assert len(parties) < 26 # Can't be bothered to write the code for more than 26 for now, partyAA, partyAB
        newPartyId = 'party' + chr(65 + len(parties))
        print newPartyId
        assert not newPartyId in parties

        newPartyXML = '<party id="%s">' % newPartyId + \
            "<partyId>%s</partyId>" % partyLE+ \
            "<partyName>%s</partyName>" % partyName + \
            "</party>"

        print newPartyXML
        swdml = ImportFragmentUnder(swdml, "FpML", newPartyXML, namespace='fpml')
        return hash + newPartyId


class AddNovationFee():

    swdmlVersion = swig_pyapi.SWDML_4_2

    def addNovFee(self, swdml, addFee, feeXml, feeLEs):
            if not addFee:
                return swdml
            swdml = Parse(swdml)
            if feeLEs is not None:
                # Allow the LE used for the Fee to be overridden
                # FeeLEs must be [bicA, bicB] for payer and receiver of the fee
                FindOrAddPartiesToSwdml(swdml, feeLEs[0])
                FindOrAddPartiesToSwdml(swdml, feeLEs[1])
            if feeXml is None:
                feeXml = GetPaymentXml("Novation", payer="partyB", receiver="partyA", useHash=False)
                self.assertEqual(feeLEs is None, True)
            return SetNovationFee(swdml, feeXml)


    def fnArgsNovation(self, outgoing, submitOnly=False, addFee=False, feeXml=None, feeLEs=None, earlyAffirm=False, remainingAffirmWithChanges=False):
        # forcing remaining to affirm with changes means incoming has to re-affirm to take to Done
        self.remainingAffirmWithChanges = remainingAffirmWithChanges

        def overrideFn(swdml):
            swdml = self.addNovFee(swdml, addFee=addFee, feeXml=feeXml, feeLEs=feeLEs)
            return swdml

        # We use hackConfSWDML to poke in the correct df info for incoming & remaining when affirming
        return {'override': overrideFn,
                'swdmlVersion': self.swdmlVersion,
                'submitOnly': submitOnly,
                'earlyAffirm': earlyAffirm,}











