""" Tests for amending to PB from a direct and brokered deal, with and without withdrawing the amendment """
from pyapi.util import *
from pyapi.mwxml.mwPrivateData import *
from pyapi.ex1.deal import Deal
from pyapi.ex1.lxml_tools import *

from pyapi.ex1.mtsession import *

from lxml import builder

trade = "py_srcroot/pyapi/ex1/test/bugs/draftFromEbTC.xml"


class TestPBAmend(PyAPITestCase):

    users = {'eb': 'pbactions_eb',
             'pb': 'pbactions_pb',
             'eu': 'pbactions_eu',
             'broker': 'pbactions_broker'}

    def testMC(self):

        sender = self.eb

        sender.SetCapability("IncludeReportingInfoSWML", True)

        parties = {
            "PBROKER_CP": 'ONBBKB',
            "PBROKER_WE": "ONBBKB",
            "partyA": "ONBBKA",
            "partyB": "ONBEUA"
            }

        E = builder.E
        rxml = E.Recipients(
            E.Recipient(
                E.ParticipantId("ONBBKA"),
                E.UserId("pbactions_eb"),
                id="partyA"),
            E.Recipient(
                E.ParticipantId('ONBBKB'),
                E.UserId('pbactions_pb'),
                id="partyC"),
            E.Recipient(
                E.ParticipantId("ONBEUA"),
                E.UserId("pbactions_eu"),
                id="partyB"))

        args = (
            self.readSrcFile(trade),
            PrivateData(),
            xml2str(rxml),
            "")

        d = Deal(
            sender.SubmitDraftNewPrimeBrokerDeal,
            args)

        xml = d.DealGetSWDML("4-2")
#        print xml
        d = d.DealAffirm(xml, PrivateData(), "")

if __name__ == "__main__":
    PyAPITestProgram()
