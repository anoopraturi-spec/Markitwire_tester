import time
import os
from selenium.webdriver.common.by import By
from core import parameters
from core.test_web_user import TestWebUser
from core.logs import Logger, logged
import egus_trade_data
from selenium.webdriver.support.ui import Select
from core.utils import assertTrue
from selenium.webdriver.support import expected_conditions as EC
import datetime
from dateutil.relativedelta import relativedelta
from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.common.exceptions import NoSuchElementException


class EGUSWEBUser(TestWebUser):
    def __init__(self, user, community, parameters):
        """
        Initialise Logger
        """
        self.log = Logger().get_logger()

        super(EGUSWEBUser, self).__init__(user, community, parameters)

        self.host = self.parameters.get_parameter('WEBUIAddress')

        self.ui_controls = self._initialise_control_lookup()

        self.window_titles = self._initialise_window_titles()

        self.window_handles = dict()

        self.username = ''

        self.password = ''

        self.browser.implicitly_wait(30)


    @logged()
    def _initialise_control_lookup(self):
        """
        Returns the control lookup dictionary
        """
        lookup = {
            'Login.Username.TextBox': '//input[contains(@name, "username")]',
            'Login.Password.TextBox': '//input[contains(@name, "password")]',
            'Login.Login.Button': '//input[contains(@src, "/egus-static/images/login.gif")]',
            'SelectPartyType.ValidateText': '//span[contains(@class, "pageTitle")]',
            'SelectPartyType.Broker.RadioButton': '//input[contains(@type, "radio") and contains(@value, "B")]',
            'SelectPartyType.CustomerRadioButton': '//input[contains(@type, "radio") and contains(@value, "CT")]',
            'SelectPartyType.Continue.Button': '//input[contains(@name, "continue")]',
            'HomePage.Logout.Button': '//a[@href="/egus/auth/logout.jsp"] ',
            'HomePage.ValidateText': '//html/body/form/p[@class = "pageTitle"]',
            'HomePage.Agreements.Tab': '//td/a[contains(text(), "Agreements")]',
            'Agreement.InitiateGiveUpAgreement.Link': '//td/a[contains(text(), "Initiate Give-Up Agreement")]',
            'Agreement1.SelectAgreement.DropDown': '//select[contains(@name, "agreementName")]',
            'Agreement1.CopyAgreement.Button': '//input[contains(@value, "Copy")]',
            'Agreement1.VersionAgreement.Button': '//input[contains(@value, "Version")]',
            'Agreement1.ExeBroker.TextBox': '//input[contains(@name, "executing_broker")]',
            'Agreement1.ViaSearchExeBroker.Button': '//input[contains(@name, "search_executing_broker")]',
            'Agreement1.CLRBroker.TextBox': '//input[contains(@name, "clearing_broker")]',
            'Agreement1.ViaSearchCLRBroker.Button': '//input[contains(@name, "search_clearing_broker")]',
            'Agreement1.Trader.TextBox': '//input[contains(@name, "trader")]',
            'Agreement1.SearchTrader.Button': '//input[contains(@name, "search_trader_broker")]',
            'Agreement1.Customer.TextBox': '//div/input[contains(@name, "customer")]',
            'Agreement1.ViaSearchCustomer.Button': '//input[contains(@name, "search_customer_broker")]',
            'Agreement1.PartyRole1.DropDown': '//select[contains(@name, "additional_party_type_1")]',
            'Agreement1.PartyRole2.DropDown': '//select[contains(@name, "additional_party_type_2")]',
            'Agreement1.PartyRole3.DropDown': '//select[contains(@name, "additional_party_type_3")]',
            'Agreement1.PartyRole4.DropDown': '//select[contains(@name, "additional_party_type_4")]',
            'Agreement1.PartyName1.TextBox': '//input[contains(@name, "additional_party_name_1")]',
            'Agreement1.ViaSearchParty1.Button': '//input[contains(@name, "search_add_party1")]',
            'Agreement1.PartyName2.TextBox': '//input[contains(@name, "additional_party_name_2")]',
            'Agreement1.ViaSearchParty2.Button': '//input[contains(@name, "search_add_party2")]',
            'Agreement1.PartyName3.TextBox': '//input[contains(@name, "additional_party_name_3")]',
            'Agreement1.ViaSearchParty3.Button': '//input[contains(@name, "search_add_party3")]',
            'Agreement1.PartyName4.TextBox': '//input[contains(@name, "additional_party_name_4")]',
            'Agreement1.ViaSearchParty4.Button': '//input[contains(@name, "search_add_party4")]',
            'SearchParty.Name.TextBox': '//input[contains(@name,"instPartyName")]',
            'SearchParty.Party.RadioButton': '//input[contains(@value, "P") and contains(@type, "radio")]',
            'SearchParty.Search.Button': '//input[contains(@name, "search")]',
            'SearchParty.AddPartyToAgrmt.Button': '//input[contains(@name, "selectPartyBtn1")]',
            'Agreement1.EffectiveDate.TextBox': '//input[contains(@name, "effectiveDate")]',
            'Agreement1.TerminationDate.TextBox': '//input[contains(@name, "terminationDate")]',
            'Agreement1.Jurisdiction.TextBox': '//input[contains(@name, "jurisdiction")]',
            'Agreement1.SwitchToCustomer.Button': '//input[contains(@name, "switchPartyBtn")]',
            'Agreement1.Cancel.Button': '//input[contains(@name, "cancelBtn")]',
            'Agreement1.Save.Button': '//input[contains(@name, "save1")]',
            'Agreement1.SaveNext.Button': '//input[contains(@name, "saveNext1")]',
            'Agreement2.BillToParty.Button': '//select[contains(@name,"paymentResposibilityFlag")]',
            'Agreement2.ClearingAccID.TextBox': '//input[contains(@name, "clearingBrokerAccountId")]',
            'Agreement2.ClearingAccID2.TextBox': '//input[@value="Account ID"]',
            'Agreement2.ClearingAccDes.TextBox': '//input[contains(@name, "clearingBrokerAccountDesc_0")]',
            'Agreement2.ClearingAccEffDate.TextBox': '//input[contains(@name, "clrBrkrEffectiveDate_0")]',
            'Agreement2.ClearingTermDate.TextBox': '//input[contains(@name, "clrBrkrTerminationDate_0")]',
            'Agreement2.AddClearingAcc.Button': '//input[@name="addClearingAccountsBtn"]',
            'Agreement2.RSSelectAgreement.Button': '//input[@name="searchAgreement"]',
            'Search.SelectAgreement.RadioButton': '//input[contains(@id, "0") and contains(@name, "agreeRadio")]',
            'Search.SelectAgreement.Button': '//input[contains(@name, "selectAgreeBtn1")]',
            'Agreement2.RSSelectLib.DropDown': '//select[contains(@name,"rateScheduleLibId")]',
            'Agreement2.RSSelectLibView.Button': '//input[contains(@name,"viewBtn")]',
            'Agreement2.RSSelectLibAttach.Button': '//input[contains(@name,"attachBtn")]',
            'Agreement2.RSeModChooseFile.Button': '//input[contains(@name,"eModFile")]',
            'Agreement2.RSPDFChooseFile.Button': '//input[contains(@name,"uploadRate")]',
            'Agreement2.AttachPDFRate.Button': '//input[contains(@name,"addRates")]',
            'Agreement2.RSeModuleAttach.Button': '//input[contains(@name,"addEModule")]',
            'Agreement2.Waiver.Button': '//input[@name = "waiverBtn"]',
            'Agreement2.WaiverPending.Link': '//a[@class="tabLink" and @href="#"]',
            'Agreement2.AddExecutingAcc.Button': '//input[@name="addExecutingAccounts_0"]',
            'Waiver.Reason1.CheckBox': '//input[@name = "reason1"]',
            'Waiver.Reason2.CheckBox': '//input[@name = "reason2"]',
            'Waiver.Reason3.CheckBox': '//input[@name = "reason3"]',
            'Waiver.Reason4.CheckBox': '//input[@name = "reason4"]',
            'Waiver.Reason5.CheckBox': '//input[@name = "reason5"]',
            'Waiver.ReasonDescription.TextBox': '//textarea[@name="reasonDescription"]',
            'Waiver.ChooseFile.Button': '//input[@name="attachedPdfFile"]',
            'Waiver.Attach.Button': '//input[@name="attachedPdf"]',
            'Waiver.Save.Button': '//input[@name="save"]',
            'WaiverRequest.ID.VerifyText': '//*[@id="scrollabletable"]/thead/tr[2]/td/table/tbody/tr[1]/td[3]',
            'WaiverRequest.AgreementID.VerifyText': '//*[@id="scrollabletable"]/thead/tr[2]/td/table/tbody/tr[3]/td[3]',
            'Agreement2.SupplementChooseFile.Button': '//input[contains(@name, "uploadSupplementalRate")]',
            'Agreement2.SupplementAttach.Button': '//input[contains(@name, "addSupplementalRates")]',
            'Agreement2.SupplSelectAgreement.Button': '//input[@name="searchAgreementforSupplemental"]',
            'Agreement2.Save.Button': '//input[contains(@name, "save")]',
            'Agreement2.SaveNext.Button': '//input[contains(@value, "Save & Next")]',
            'Agreement2.EffectiveDate.TextBox': '//input[contains(@name, "effectiveDate")]',
            'Agreement3.AgreementID.VerifyText': '/html/body/form/table[3]/tbody/tr[1]/td[1]/table[1]/tbody/\
                                                          tr[2]/td/table/tbody/tr[1]/td[3]',
            'Agreement3.SendToReview.Button': '//input[@name="SendToReviewBtn2"]',
            'Agreement3.SendToApprove.Button': '//input[@name="SendToApproverBtn"]',
            'Agreement3.AmendRates.Button': '//input[@name="AmendRatesBtn"]',
            'Agreement3.SendAmendToApprover.Button': '//input[@name="SendToAmendmentApproverBtn"]',
            'Agreement3.ViewPDF.Button': '//input[@name="ViewPdf"]',
            'Agreement3.ViewRS.Link': '//a[contains(@onclick, "viewRateSchLib")]',
            'Agreement3.AttachSign.Button': '//input[@name="attahSign"]',
            'SearchAgreement.NonConfParty.Verify': '//a[@title="EGUS Automation Non 1"]',
            'AttachSign.BrowseFile.Button': '//input[@name="attachSignFile"]',
            'AttachSign.Upload.Button': '//input[@name="viewBtn"]',
            'AttachSign.Attach.Button': '//input[@name="attach"]',
            'ViewRS.RSName.TextBox': '//input[@name="rateScheduleLibName"]',
            'Agreement.SearchGiveUpAgreement.Link': '//td/a[contains(text(), "Search Give-Up Agreements")]',
            'SearchAgreement.FilterAgrID.TextBox': '//input[contains(@name, "agreement_id")]',
            'SearchAgreement.FilterRS.TextBox': '//input[contains(@name, "rate_schedule_name")]',
            'SearchAgreement.Search.Button': '//input[contains(@name, "Search") and \
                                                           contains(@type, "submit")]',
            'SearchAgreement.InProgress.Link': '//a[@id="In Progress"]',
            'SearchAgreement.Executed.Link': '//a[@id="Executed"]',
            'SearchAgreement.AddCAs.Button': '//input[@name="addCAs"]',
            'AddCAs.AddAccount.Button': '//input[@name="addClearingAccountsBtn"]',
            'AddCAs.AccountID.TextBox': '//input[@value="Account ID"]',
            'AddCAs.Save.Button': '//input[@name="save"]',
            'SearchAgreement.AttachRS.Button': '//input[@name="attachRS"]',
            'AttachRS.RSLibrary.DropDown': '//select[@name="rateScheduleLibId"]',
            'AttachRS.AgreementAction.DropDown': '//select[@name="agreementAction"]',
            'AttachRS.Apply.Button': '//input[@name="apply"]',
            'AttachRS.AccountID.Text': '//input[@value="Account ID"]',
            'SearchAgreement.Comments.Button': '//input[@name="comments"]',
            'Comments.CommentsText.TextBox': '//textarea[@name="addComments"]',
            'Comments.Save.Button': '//input[@name="save"]',
            'Agreement3.Approve.Button': '//input[@name="ApproveBtn"]',
            'Agreement3.EditAccouts&Rate.Button': '//input[@name="rateEditBtn"]',
            'Agreement2.RS.WaiverApp': '//input[contains(@value,"Waiver Application")]',
            'Agreement2.RtSch&ExeAcc.Customize': '//input[contains(@name,"customizeRateLib")]',
            'Agreement2.RtSch&ExeAcc.Remove': '//input[contains(@name,"removeRateFiles")]',
            'Agreement2.RtSch&ExeAcc.Replace': '//input[contains(@name,"replaceRateFiles")]',
            'Agreement2.RtSch&ExeAcc.EffDate': '//input[contains(@name,"effectiveDate_0")]',
            'Agreement2.RtSch&ExeAcc.ExpDate': '//input[contains(@name,"terminationDate_0")]',
            'Agreement2.RSExeAccID.TextBox': '//input[contains(@name, "executingAccountId_0")]',
            'Agreement2.RSExeAccID_1.TextBox': '//input[@value="Account ID"]',
            'Agreement2.RSExeAccID_2.TextBox': '//input[contains(@name, "executingAccountId_2")]',
            'Agreement2.RtSch&ExeAcc.AccDes': '//input[contains(@name,"executingBrokerAccountDesc_0")]',
            'Agreement2.Billing.ProfitCenter': '//input[contains(@name,"profitCenter")]',
            'Agreement2.Cancel.Button': '//input[contains(@name, "cancel")]',
            'Agreement3.CurrentState': '//span[contains(@class, "bodyBold")]',
            'HomePage.Tools.Tab': '//td/a[text()="Tools"]',
            'Tools.MaintainRS.Link': '//td/a[contains(text(), "Maintain Rate Schedule Library")]',
            'MaintainRS.PartyName.DropDown': '//select[@name="entityId"]',
            'MaintainRS.RSName.TextBox': '//input[@name="rateScheduleLibName"]',
            'MaintainRS.ExchangePlus.Img': '//img[@name="exchangeimg"]',
            'MaintainRS.Region.Img': '//img[@name="Asiaimg"]',
            'MaintainRS.Exchange.Img': '//input[@name="regionList[2].exchangeList[0].exchangeCheckBox"]',
            'MaintainRS.VolDisc.Button': '//input[@name="Vol Disc"]',
            'MaintainRS.Banding.Button': '//input[@name="Banding"]',
            'MaintainRS.Save.Button': '//input[@name="saveBtn"]',
            'VolDisc.ExecutionType1.DropDown': '//select[@name="selectedExchangeList[0].execRateList[0].'
                                               'executionTypeList[0].executionTypeValue"]',
            'VolDisc.Default1.RadioButton': '//input[@name="defaultTypeTest"]',
            'VolDisc.BasedOn1.DropDown': '//select[@name="selectedExchangeList[0].execRateList[0].'
                                         'executionTypeList[0].period"]',
            'VolDisc.ApplyTo1.DropDown': '//select[@name="selectedExchangeList[0].execRateList[0].'
                                         'executionTypeList[0].applyTierRate"]',
            'VolDisc.ValueType1.DropDown': '//select[@name="selectedExchangeList[0].execRateList[0].'
                                           'executionTypeList[0].tierList[0].startNumberType"]',
            'VolDisc.StartValue11.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                            'executionTypeList[0].tierList[0].startNumberOrAmt"]',
            'VolDisc.Rate11.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                      'executionTypeList[0].tierList[0].amount"]',
            'VolDisc.StartValue12.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                            'executionTypeList[0].tierList[1].startNumberOrAmt"]',
            'VolDisc.Rate12.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                      'executionTypeList[0].tierList[1].amount"]',
            'VolDisc.ExecutionType2.DropDown': '//select[@name="selectedExchangeList[0].execRateList[0].'
                                               'executionTypeList[1].executionTypeValue"]',
            'VolDisc.Default2.RadioButton': '//input[@name="defaultTypeTest"]',
            'VolDisc.BasedOn2.DropDown': '//select[@name="selectedExchangeList[0].execRateList[0].'
                                         'executionTypeList[1].period"]',
            'VolDisc.ApplyTo2.DropDown': '//select[@name="selectedExchangeList[0].execRateList[0].'
                                         'executionTypeList[1].applyTierRate"]',
            'VolDisc.ValueType2.DropDown': '//select[@name="selectedExchangeList[0].execRateList[0].'
                                           'executionTypeList[1].tierList[0].startNumberType"]',
            'VolDisc.StartValue21.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                            'executionTypeList[1].tierList[0].startNumberOrAmt"]',
            'VolDisc.Rate21.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                      'executionTypeList[1].tierList[0].amount"]',
            'VolDisc.StartValue22.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                            'executionTypeList[1].tierList[1].startNumberOrAmt"]',
            'VolDisc.Rate22.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                      'executionTypeList[1].tierList[1].amount"]',
            'VolDisc.OK.Button': '//input[@name="saveBtn1"]',
            'MaintainRS.Banding.Button': '//input[@name="Banding"]',
            'Banding.ExecutionType1.DropDown': '//select[@name="selectedExchangeList[0].execRateList[0].'
                                               'executionTypeList[0].executionTypeValue"]',
            'Banding.Default.RadioButton': '//input[@name="defaultTypeTest"]',
            'Banding.Apply1.DropDown': '//select[@name="selectedExchangeList[0].execRateList[0].'
                                       'executionTypeList[0].bandList[0].applyTo"]',
            'Banding.BandValue1.DropDown': '//select[@name="selectedExchangeList[0].execRateList[0].'
                                           'executionTypeList[0].bandList[0].bandValueType"]',
            'Banding.End11.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                     'executionTypeList[0].bandList[0].bandEnd"]',
            'Banding.Start11.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                       'executionTypeList[0].bandList[0].bandStart"]',
            'Banding.Start12.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                       'executionTypeList[0].bandList[1].bandStart"]',
            'Banding.Start13.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                       'executionTypeList[0].bandList[2].bandStart"]',
            'Banding.End12.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                     'executionTypeList[0].bandList[1].bandEnd"]',
            'Banding.RateType1.DropDown': '//select[@name="selectedExchangeList[0].execRateList[0].'
                                          'executionTypeList[0].bandList[0].bandRateType"]',
            'Banding.Rate11.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                      'executionTypeList[0].bandList[0].bandRate"]',
            'Banding.Rate12.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                      'executionTypeList[0].bandList[1].bandRate"]',
            'Banding.Rate13.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                      'executionTypeList[0].bandList[2].bandRate"]',
            'Banding.ExecutionType2.DropDown': '//select[@name="selectedExchangeList[0].execRateList[0].'
                                               'executionTypeList[1].executionTypeValue"]',
            'Banding.Apply2.DropDown': '//select[@name="selectedExchangeList[0].execRateList[0].'
                                       'executionTypeList[1].bandList[0].applyTo"]',
            'Banding.BandValue2.DropDown': '//select[@name="selectedExchangeList[0].execRateList[0].'
                                           'executionTypeList[1].bandList[0].bandValueType"]',
            'Banding.Start21.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                       'executionTypeList[1].bandList[0].bandStart"]',
            'Banding.Start22.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                       'executionTypeList[1].bandList[1].bandStart"]',
            'Banding.Start23.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                       'executionTypeList[1].bandList[2].bandStart"]',
            'Banding.End21.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                     'executionTypeList[1].bandList[0].bandEnd"]',
            'Banding.End22.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                     'executionTypeList[1].bandList[1].bandEnd"]',
            'Banding.RateType2.DropDown': '//select[@name="selectedExchangeList[0].execRateList[0].'
                                          'executionTypeList[1].bandList[0].bandRateType"]',
            'Banding.Rate21.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                      'executionTypeList[1].bandList[0].bandRate"]',
            'Banding.Rate22.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                      'executionTypeList[1].bandList[1].bandRate"]',
            'Banding.Rate23.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                      'executionTypeList[1].bandList[2].bandRate"]',
            'Banding.OK.Button': '//input[@name="saveBtn1"]',
            'MaintainRS.SelectProductGrp.DropDown': '//select[@name="selectedExchangeList[0].execRateList[0].productGroupCode"]',
            'MaintainRS.Product.DropDown': '//select[@name="selectedExchangeList[0].execRateList[0].productCode"]',
            'MaintainRS.BrokerageCcy.DropDown': '//select[@name="selectedExchangeList[0].execRateList[0].rateCurrency"]',
            'MaintainRS.Rank.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].rank"]',
            'MaintainRS.TradeType.DropDown': '//select[@name="selectedExchangeList[0].execRateList[0].tradeType"]',
            'MaintainRS.Spread.DropDown': '//select[@name="selectedExchangeList[0].execRateList[0].spread"]',
            'MaintainRS.RateType.DropDown': '//select[@name="selectedExchangeList[0].execRateList[0].rateType"]',
            'MaintainRS.Rate.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                       'executionTypeListMain[0].amount"]',
            'MaintainRS.ExeType.DropDown': '//select[@name="selectedExchangeList[0].execRateList[0].'
                                           'executionTypeListMain[0].executionTypeValue"]',
            'MaintainRS.Default.RadioButton': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                              'executionTypeListMain[0].defaultType"]',
            'MaintainRS.MoreDetail.Button': '//input[@name="ModAmtDet"]',
            'DefineRate.DefaultRate.RadioButton': '//input[@name="defaultType" and @value="Y"]',
            'DefineRate.Amount.TextBox': '//input[@name="selectedExchangeList[0].execRateList[0].'
                                         'executionTypeList[0].amount"]',
            'DefineRate.Ok.Button': '//input[@name="saveBtn1"]',
            'HomePage.MyQueue.Tab': '//td/a[contains(text(), "My Queue")]',
            'HomePage.Admin.Tab': '//td/a[contains(text(), "Admin")]',
            'MyQueue.MyGiveUpQueue.Link': '//td/a[contains(@id, "a1")]',
            'MyQueue.SearchMultiAgreementIds.Button': '//div/input[contains(@name, "uploadAgreementId")]',
            'SearchMultiAgrt.SearchTextbox.TextBox': '//textarea[contains(@name, "clearingAccounts")]',
            'SearchMultiAgrt.Search.Button': '//div/input[contains(@name, "uploadBtn")]',
            'SearchMultiAgrt.Cancel.Button': '//div/input[contains(@name, "cancelBtn"]',
            'HomePage.WaiverAppliQueue.Link': '//a[text()="eRates Waiver Application Queue"]',
            'WaiverApplication.Description.TextArea': '//textarea[@name = "reasonDescription"]',
            'WaiverApplication.Approve.Button': '//input[@name = "Approve"]',
            'Admin.SearchI&P.Link':                     '//td/a[contains(text(), "Search Institutions & Parties")]',
            'SearchInstitute.Institute.RadioButton':    '//input[contains(@value, "I") and contains(@type, "radio")]',
            'SearchInstitute.Name.TextBox':             '//input[contains(@name,"instPartyName")]',
            'SearchInstitute.Search.Button':            '//input[contains(@name, "search")]',
            'SearchInstitute.Institute.Link':           '//a[text()="EGUS System Monitor 1"]',
            'MaintainInstitute.Institute.Name':         '//input[contains(@name, "instName")]',
            'SearchAgreement.AgreementId.ID':           '//input[contains(@name, "agreement_id")',
            'SearchAgreement.SearchInProgress':         '//*[@id="In Progress"]',
            'SearchAgreement.SearchReview':             '//*[@id="Review"]',
            'SearchAgreement.SearchApproval':           '//*[@id="Approval"]',
            'SearchAgreement.SearchAmended':            '//*[@id="Amended"]',
            'SearchAgreement.SearchExecuted':           '//*[@id="Executed"]',
            'SearchAgreement.SearchStale':              '//*[@id="Stale"]',
            'SearchAgreement.SearchTerminated':           '//*[@id="Terminated"]',
            'SearchAgreement.RSType.DropDown':          '//select[contains(@name, "rsType")]',
            'AttachRS.SelectLibraryDropdown':           '//select[contains(@name, "rateScheduleLibId")]',
            'AttachRS.SelectAgreementAction':           '//select[contains(@name, "agreementAction")]',
            'SearchAgreement.AgreementId.Link':         '//*[@id="I/P"]/td[3]/a',
            'SearchAgreement.AgreementId.CheckBox':     '//input[contains(@name, "agreeRadio") and contains(@type, "checkbox") and contains(@id, "0")]',
            'SearchAgreement.AttachRS.AgID':            '//input[contains(@value, "Attach RS") and contains(@type, "button")]',
            'AttachRS.ApplyButton':                     '//input[contains(@value, "Apply") and contains(@type, "button")]',
            'MyQueue.RSType.SelectErate':               '//*[@id="expanded1"]/td/table/tbody/tr[6]/td[4]/span/select/option[3]',
            'AttachRs.Action.Dropdown':                 '/html/body/form/table[1]/tbody/tr[3]/td/table/tbody/tr/td[1]/select/option[5]',
            'AttachRs.Action.Dropdown2':                '/html/body/form/table[1]/tbody/tr[3]/td/table/tbody/tr/td[1]/select/option[3]',
            'AttachRs.Action.Dropdown3':                '/html/body/form/table[1]/tbody/tr[3]/td/table/tbody/tr/td[1]/select/option[4]',
            'AttachRs.Action.Dropdown4':                '/html/body/form/table[1]/tbody/tr[3]/td/table/tbody/tr/td[1]/select/option[6]',
            'AttachRs.Lib.SelectErate':                 '/html/body/form/table[1]/tbody/tr[1]/td/table/tbody/tr[2]/td/table/tbody/tr[6]/td/select/option[2]',
            'AttachRs.Exct.ID':                         '//input[contains(@value, "Account ID")]',
            'AttachRs.Executing.Role':                  '//input[contains(@name, "originatorEntityId0") and contains(@type, "radio")]',
            'AttachRs.Executing.Message':               '//*[@id="scrollabletable"]/tbody/tr/td[7]/span'
        }
        return lookup


    @logged()
    def _initialise_window_titles(self):
        """
        Returns the window titles
        """
        titles = {
            'EGUSLogin': 'FIA Electronic Give-Up System Login',
            'EGUSelectPartyType': 'Select Party Type',
            'EGUSHome': 'EGUS - Electronic Give-Up Agreement System',
            'SearchMultipleAgreementIDs': 'Search Multiple Agreement IDs',
            'EGUSQueue': 'Egus Queue',
            'SearchInstitutions&Parties': 'Institutions & Parties Search',
            'WaiverRequest': 'Egus ERate Waiver Application',
            'AgreementComments': 'Agreement Comments',
            'AgreementClearingAccounts': 'Agreement Clearing Accounts',
            'AttachRS': 'Attach RS',
            'ViewPDF': 'https://fiaegus.qa.mserv.local/egus/agreeemnt/ViewManageAgreement.do? \
                                            target=ViewPdf&calledFrom= - Window Internet Explorer',
            'ViewRateSchedule': 'View Rate Schedule',
            'VolDisc': 'Define Volume Discount',
            'Banding': 'Define Rate Bands',
            'DefineRate': 'Define Rate',
            'AttachSign': 'Attach Signature'
        }
        return titles


    # Process Sheet Functions
    @logged()
    def Login(self, User):
        """
        Login the user as per the parameter pass in community file
        """
        self.username = self.community.get_property_of_user(User, 'UserName')

        self.password = self.community.get_property_of_user(User, 'Password')

        self.log.info('Logging in user {username} to {server}'.format(username=self.username, server=self.host))

        self.browser.get(self.host)

        self._handle_certificate_error()

        self._login_user(username=self.username, password=self.password)

        return True


    @logged()
    def Logout(self, User):
        """
        To Perform Logout action by User
        """
        self.log.info('Logging out user {}'.format(User))

        self._switch_to_frame('menu')

        try:
            self._wait_for_page('HomePage.Logout.Button')
            self._click_element_by_xpath(self._control_xpath_lookup('HomePage.Logout.Button'))
            self.browser.quit()

        except:
            for handle in self.browser.window_handles:
                self.browser.switch_to.window(handle)
                self.log.error('Logout button is not found due to {other_window}\
                               is open'.format(other_window=self.browser.title))
                self.browser.quit()

    @logged()
    def SelectPartyType(self, User, PartyType):
        """
        Select party type after login to EGUS application
        Broker or Customer/Trader
        """
        if "Select Party Type" in self.browser.title:

            if PartyType == 'Broker':
                self._click_element_by_xpath(self._control_xpath_lookup('SelectPartyType.Broker.RadioButton'))

            elif PartyType == 'Customer' or PartyType == 'Trader':
                self._click_element_by_xpath(self._control_xpath_lookup('SelectPartyType.Customer.RadioButton'))

            self._click_element_by_xpath(self._control_xpath_lookup('SelectPartyType.Continue.Button'))


    @logged()
    def CreateAgreement(self,
                        User,
                        AgreementFrom=None,
                        SearchCriteriaForAgreement=None,
                        AttachRSExisting=None,
                        SearchCriteriaForRS=None,
                        AttachRSModule=None,
                        EmoduleFileName=None,
                        AttachRSLibrary=None,
                        RateScheduleName=None,
                        AttachSupplement=None,
                        UploadSupplement=None,
                        SupplementFileName=None):
        """
        Create Agreement as per Agreement Type pass in test Data
        Select action as per select rate schedule action type pass in process sheet
        """

        # navigate to InitiateGiveUpAgreement page
        self._navigate_to('Agreements', 'InitiateGiveUpAgreement')

        # switch to body frame
        self._switch_to_frame('body')

        # if create Agreement from existing or version Agreement
        if AgreementFrom == 'Existing':

            self._wait_for_page('Agreement1.CopyAgreement.Button')

            self._click_element_by_xpath(self._control_xpath_lookup('Agreement1.CopyAgreement.Button'))

            # switch to Egus Queue window
            self._switch_window(self._window_title_lookup('EGUSQueue'))

            self._search_agreement_via_search_criteria(SearchCriteriaForAgreement)

            self._click_element_by_xpath(self._control_xpath_lookup('Search.SelectAgreement.RadioButton'))

            self._click_element_by_xpath(self._control_xpath_lookup('Search.SelectAgreement.Button'))

            self._handle_alert()

            self._switch_window(self._window_title_lookup('EGUSHome'))

            self._switch_to_frame('body')

        elif AgreementFrom == 'Version':

            self._click_element_by_xpath(self._control_xpath_lookup('Agreement1.VersionAgreement.Button'))

            # switch to Egus Queue window
            self._switch_window(self._window_title_lookup('EGUSQueue'))

            self._search_agreement_via_search_criteria(SearchCriteriaForAgreement)

            self._click_element_by_xpath(self._control_xpath_lookup('Search.SelectAgreement.RadioButton'))

            self._click_element_by_xpath(self._control_xpath_lookup('Search.SelectAgreement.Button'))

            self._handle_alert()

            self._switch_window(self._window_title_lookup('EGUSHome'))

            self._switch_to_frame('body')

        # get data need to fill on InitiateGiveUpAgreement from trade data file
        page1_data = self.parameters.get_parameter('TestSuiteInstance').trade_data.agreement_page1_data()

        # fill data on InitiateGiveUpAgreement page
        self._fill_data(page1_data)

        # select SaveNext button
        self._click_element_by_xpath(self._control_xpath_lookup('Agreement1.SaveNext.Button'))

        # handle warning popup - Agreement already exit between parties
        self._handle_alert()

        # generate unique Account ID -  combination of day, month, year, hour, minute and second
        account_id = time.strftime("%d%m%y%H%M%S")

        # attach Rate Schedule on Account & Rate page
        self._attach_rs(AttachRSExisting,
                        AttachRSLibrary,
                        AttachRSModule,
                        RateScheduleName,
                        EmoduleFileName,
                        SearchCriteriaForRS,
                        account_id)

        # attach supplement to agreement
        self._attach_supplement(AttachSupplement, UploadSupplement, SupplementFileName, SearchCriteriaForRS)

        # fill Clearing Account ID
        self._fill_clearing_accounts()

        # get data need to fill on Account & Rate from trade data file
        page2_data = self.parameters.get_parameter('TestSuiteInstance').trade_data.agreement_page2_data()

        # fill data on InitiateGiveUpAgreement page
        self._fill_data(page2_data)

        # select SaveNext button
        self._click_element_by_xpath(self._control_xpath_lookup('Agreement2.SaveNext.Button'))

        self._wait_for_page('Agreement3.AgreementID.VerifyText')

        # return Agreement ID
        agreement_id_text = self.browser.find_element_by_xpath(self._control_xpath_lookup \
                                                                   ('Agreement3.AgreementID.VerifyText')).text
        agreement_id = agreement_id_text.split(' ')

        return agreement_id[0]


    def CreateAgreementWithWaiver(self,
                                  User,
                                  AgreementFrom=None,
                                  SearchCriteriaForAgreement=None,
                                  AttachRSExisting=None,
                                  SearchCriteriaForRS=None,
                                  AttachRSModule=None,
                                  EmoduleFileName=None,
                                  AttachRSLibrary=None,
                                  RateScheduleName=None,
                                  AttachSupplement=None,
                                  UploadSupplement=None,
                                  SupplementFileName=None,
                                  WaiverReason=None,
                                  WaiverReasonDes=None,
                                  PDFFile=None):

        # navigate to InitiateGiveUpAgreement page
        self._navigate_to('Agreements', 'InitiateGiveUpAgreement')

        # switch to body frame
        self._switch_to_frame('body')

        # if create Agreement from existing or version Agreement
        if AgreementFrom == 'Existing':

            self._click_element_by_xpath(self._control_xpath_lookup('Agreement1.CopyAgreement.Button'))

            # switch to Egus Queue window
            self._switch_window(self._window_title_lookup('EGUSQueue'))

            self._search_agreement_via_search_criteria(SearchCriteriaForAgreement)

            self._click_element_by_xpath(self._control_xpath_lookup('Search.SelectAgreement.RadioButton'))

            self._click_element_by_xpath(self._control_xpath_lookup('Search.SelectAgreement.Button'))

            self._handle_alert()

            self._switch_window(self._window_title_lookup('EGUSHome'))

            self._switch_to_frame('body')

        elif AgreementFrom == 'Version':

            self._click_element_by_xpath(self._control_xpath_lookup('Agreement1.VersionAgreement.Button'))

            # switch to Egus Queue window
            self._switch_window(self._window_title_lookup('EGUSQueue'))

            self._search_agreement_via_search_criteria(SearchCriteriaForAgreement)

            self._click_element_by_xpath(self._control_xpath_lookup('Search.SelectAgreement.RadioButton'))

            self._click_element_by_xpath(self._control_xpath_lookup('Search.SelectAgreement.Button'))

            self._handle_alert()

            self._switch_window(self._window_title_lookup('EGUSHome'))

            self._switch_to_frame('body')

        # get data need to fill on InitiateGiveUpAgreement from trade data file
        page1_data = self.parameters.get_parameter('TestSuiteInstance').trade_data.agreement_page1_data()

        # fill data on InitiateGiveUpAgreement page
        self._fill_data(page1_data)

        # select SaveNext button
        self._click_element_by_xpath(self._control_xpath_lookup('Agreement1.SaveNext.Button'))

        # handle warning popup - Agreement already exit between parties
        self._handle_alert()

        # generate unique Account ID -  combination of day, month, year, hour, minute and second
        account_id = time.strftime("%d%m%y%H%M%S")

        # waiver
        waiver_detail = self._waiver_agreement(WaiverReason, WaiverReasonDes, PDFFile)

        self._switch_window(self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

        # generate unique Account ID -  combination of day, month, year, hour, minute and second
        account_id = time.strftime("%d%m%y%H%M%S")

        # attach Rate Schedule on Account & Rate page
        self._attach_rs(AttachRSExisting,
                        AttachRSLibrary,
                        AttachRSModule,
                        RateScheduleName,
                        EmoduleFileName,
                        SearchCriteriaForRS,
                        account_id)

        # attach supplement to agreement
        self._attach_supplement(AttachSupplement, UploadSupplement, SupplementFileName, SearchCriteriaForRS)

        # fill Clearing Account ID
        self._fill_clearing_accounts()

        # get data need to fill on Account & Rate from trade data file
        page2_data = self.parameters.get_parameter('TestSuiteInstance').trade_data.agreement_page2_data()

        # fill data on InitiateGiveUpAgreement page
        self._fill_data(page2_data)

        self._click_element_by_xpath(self._control_xpath_lookup('Agreement2.SaveNext.Button'))

        self._handle_alert()

        return waiver_detail


    def AttachPDFFileForRS(self, User, AgreementID, PDFFileName):
        """
        Attact PDF file for Rate Schedule post the approval of waiver
        """

        # Navigate to Agreement->SearchGiveUpAgreement
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')

        # Call search agreement with Agreement ID
        self._search_agreement(AgreementID)

        #  select link button corresponding to Agreement ID
        agreement = '//a[contains(text(), "{agreementid}")]'.format(agreementid=AgreementID)
        self._click_element_by_xpath(agreement)

        # Select edit under Account and Rates
        self._wait_for_page('Agreement3.EditAccouts&Rate.Button')
        self._click_element_by_xpath(self._control_xpath_lookup('Agreement3.EditAccouts&Rate.Button'))

        # generate unique Account ID -  combination of day, month, year, hour, minute and second
        exeaccountid = time.strftime("%d%m%y%H%M%S")

        self._upload_rs_pdf(PDFFileName, exeaccountid)

        self._wait_for_page('Agreement2.SaveNext.Button')
        self._click_element_by_xpath(self._control_xpath_lookup('Agreement2.SaveNext.Button'))


    def ApproveWaiverRequest(self, User, WaiverDetail, ApprovalText):
        """
        Super user approve waiver request
        Navigate to Admin->WaiverApplication Queue
        Search and Select particular request link
        Enter 'Approval Description' and click 'Approve' button
        """

        self._navigate_to('Admin', 'WaiverApplicationQueue')

        self._switch_to_frame('body')

        request_xpath = '//a[text() = "{request_id}"]'.format(request_id=WaiverDetail.split(';')[1])

        self._wait_for_page(request_xpath)
        self._click_element_by_xpath(request_xpath)

        self._wait_for_page('WaiverApplication.Description.TextArea')

        ele_reason_approval = self.browser.find_element_by_xpath(
            self._control_xpath_lookup('WaiverApplication.Description.TextArea'))

        ele_reason_approval.click()

        ele_reason_approval.send_keys(ApprovalText)

        self._wait_for_page('WaiverApplication.Approve.Button')

        self._click_element_by_xpath(self._control_xpath_lookup('WaiverApplication.Approve.Button'))

        return WaiverDetail.split(';')[0]


    @logged()
    def SendToReview(self, User, AgreementID):
        """
        To perform Send To Review action on an Agreement
        """

        # Navigate to Agreement->SearchGiveUpAgreement
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')

        # Call search agreement with Agreement ID
        self._search_agreement(AgreementID)

        # select link button corresponding to Agreement ID
        agreement = '//td/a[contains(text(), "{agreementid}")]'.format(agreementid=AgreementID)
        self._wait_for_page(agreement)
        self._click_element_by_xpath(agreement)

        # Select 'SentToReview' button
        self._wait_for_page('Agreement3.SendToReview.Button')

        self._click_element_by_xpath(self._control_xpath_lookup('Agreement3.SendToReview.Button'))

        # handle alert - 'all processors have been notified this Agreement is ready for Review'
        self._handle_alert()

        self._check_agreement_status(AgreementID, 'Rev')


    @logged()
    def SendToApprove(self, User, AgreementID):
        """
        To perform Send To Approve action on an Agreement
        """

        # Navigate to Agreement->SearchGiveUpAgreement
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')

        # Call search agreement with Agreement ID
        self._search_agreement(AgreementID)

        # select link button corresponding to Agreement ID
        agreement = '//a[contains(text(), "{agreementid}")]'.format(agreementid=AgreementID)

        self._wait_for_page(agreement)
        self._click_element_by_xpath(agreement)

        # Select 'SentToApprove' button
        self._wait_for_page('Agreement3.SendToApprove.Button')
        self._click_element_by_xpath(self._control_xpath_lookup('Agreement3.SendToApprove.Button'))

        # handle alert - 'all processors have been notified this Agreement is ready for Approve'
        self._handle_alert()

        if User == 'Broker1':
            if self._check_exists_by_xpath(self._control_xpath_lookup('SearchAgreement.NonConfParty.Verify')):
                self._check_agreement_status(AgreementID, 'Apr')
            else:
                self._check_agreement_status(AgreementID, 'Rev')
        if User == 'Broker2':
            self._check_agreement_status(AgreementID, 'Apr')


    @logged()
    def Approve(self, User, AgreementID):
        """
        To perform Approve action on an Agreement
        """

        # Navigate to Agreement->SearchGiveUpAgreement
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')

        # Call search agreement with Agreement ID
        self._search_agreement(AgreementID)

        # select link button corresponding to Agreement ID
        agreement = '//a[contains(text(), "{agreementid}")]'.format(agreementid=AgreementID)

        self._wait_for_page(agreement)
        self._click_element_by_xpath(agreement)

        # Select 'Approve' button
        self._wait_for_page('Agreement3.Approve.Button')
        self._click_element_by_xpath(self._control_xpath_lookup('Agreement3.Approve.Button'))

        # handle alert - 'all processors have been notified this Agreement is Approve'
        self._handle_alert()

        if User == 'Broker1':
            self._check_agreement_status(AgreementID, 'Exe')
        if User == 'Broker2':
            self._check_agreement_status(AgreementID, 'Apr')

    def AttachSignature(self, User, WaiverDetail, PDFFileName):
        """
        Attach signature by non confirmed party to approve an agreement
        """

        # Navigate to Agreement->SearchGiveUpAgreement
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')

        self._search_agreement(WaiverDetail.split(';')[0])

        # select link button corresponding to Agreement ID
        agreement = '//a[contains(text(), "{agreementid}")]'.format(agreementid=WaiverDetail.split(';')[0])
        self._click_element_by_xpath(agreement)

        self._wait_for_page('Agreement3.AttachSign.Button')
        self._click_element_by_xpath(self._control_xpath_lookup('Agreement3.AttachSign.Button'))

        self._switch_window(self._window_title_lookup('AttachSign'))

        self.browser.switch_to_default_content()

        self._wait_for_page('AttachSign.BrowseFile.Button')
        element = self.browser.find_element_by_xpath(self._control_xpath_lookup('AttachSign.BrowseFile.Button'))

        path_pdf_file = os.path.join(self.base_path, 'SupportFiles', 'EGUS', PDFFileName)

        element.send_keys(path_pdf_file)

        self._wait_for_page('AttachSign.Upload.Button')
        self._click_element_by_xpath(self._control_xpath_lookup('AttachSign.Upload.Button'))

        self._wait_for_page('AttachSign.Attach.Button')
        self._click_element_by_xpath(self._control_xpath_lookup('AttachSign.Attach.Button'))

        self._switch_to_frame('body')


    def MirrorAttachRS(self, User, AgreementID, Via, AttachRS, RSName=None, SearchCriteriaForRS=None,
                       AgreementAction=None):

        # Navigate to Agreement->SearchGiveUpAgreement
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')

        self._search_agreement(AgreementID)

        # generate unique Account ID -  combination of day, month, year, hour, minute and second
        account_id = time.strftime("%d%m%y%H%M%S")

        if Via == 'Account&Rates':
            # select link button corresponding to Agreement ID
            agreement = '//a[contains(text(), "{agreementid}")]'.format(agreementid=AgreementID)
            self._click_element_by_xpath(agreement)
            self._mirror_account_rate(AttachRS, RSName, SearchCriteriaForRS, account_id)
        if Via == 'MyQueue':
            self._mirror_my_queue(AttachRS, RSName, SearchCriteriaForRS, account_id, AgreementAction)


    @logged()
    def _mirror_account_rate(self, AttachRS, RSName, SearchCriteriaForRS, account_id):

        self._wait_for_page('Agreement3.EditAccouts&Rate.Button')
        self._click_element_by_xpath(self._control_xpath_lookup('Agreement3.EditAccouts&Rate.Button'))

        if AttachRS == 'Existing':
            self._select_existing_agreement(account_id, SearchCriteriaForRS)

        if AttachRS == 'Library':
            self._select_agreement_library(RSName, account_id)

        self._wait_for_page('Agreement2.SaveNext.Button')
        self._click_element_by_xpath(self._control_xpath_lookup('Agreement2.SaveNext.Button'))

        self._wait_for_page('Agreement3.AgreementID.VerifyText')

        self._check_exists_by_xpath(self._control_xpath_lookup('Agreement3.AgreementID.VerifyText'))


    @logged()
    def _mirror_my_queue(self, AttachRS, RSName, SearchCriteriaForRS, account_id, agreement_action):
        """
        Add rate Scehdule to an Agreement via EGUS Queue-> Attach RS button
        """
        self._switch_to_frame('body')

        self._wait_for_page('Search.SelectAgreement.RadioButton')

        self._click_element_by_xpath(self._control_xpath_lookup('Search.SelectAgreement.RadioButton'))

        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.AttachRS.Button'))

        self._switch_window(self._window_title_lookup('AttachRS'))

        if AttachRS == 'Existing':
            # click 'Select Agreement' button on Account and Rates page
            self._wait_for_page('Agreement2.RSSelectAgreement.Button')
            self._click_element_by_xpath(self._control_xpath_lookup('Agreement2.RSSelectAgreement.Button'))

            # handle alert - Did you save all your changes? All not saved changes will be lost
            self._handle_alert()

            self._switch_window(self._window_title_lookup('EGUSQueue'))

            self._login_again('EGUSHome', 'EGUSQueue', 'Agreement2.RSSelectAgreement.Button')

            self._search_agreement_via_search_criteria(SearchCriteriaForRS)

            self._wait_for_page('Search.SelectAgreement.RadioButton')
            self._click_element_by_xpath(self._control_xpath_lookup('Search.SelectAgreement.RadioButton'))

            self._click_element_by_xpath(self._control_xpath_lookup('Search.SelectAgreement.Button'))

            self._switch_window(self._window_title_lookup('AttachRS'))

        if AttachRS == 'Library':
            self._wait_for_page('Agreement2.RSSelectLib.DropDown')
            self._select_drop_down(self._control_xpath_lookup('Agreement2.RSSelectLib.DropDown'), RSName)

        self._select_drop_down(self._control_xpath_lookup('AttachRS.AgreementAction.DropDown'), agreement_action)

        self._set_text_box_by_xpath(self._control_xpath_lookup('AttachRS.AccountID.Text'), account_id)

        self._click_element_by_xpath(self._control_xpath_lookup('AttachRS.Apply.Button'))

        self._handle_alert()

        self._switch_window(self._window_title_lookup('AttachRS'))

        self.browser.close()


    def AddClearingAccount(self, User, SearchCriteriaForAgreement):
        """
        Add clearing account to Agreement
        """
        # Navigate to Agreement->SearchGiveUpAgreement
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')

        self._search_agreement_via_search_criteria(SearchCriteriaForAgreement)

        self._wait_for_page('SearchAgreement.InProgress.Link')

        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.InProgress.Link'))

        # select link button corresponding to Agreement ID
        agreement = '//a[contains(@onclick, "ViewAgreement")]'

        self._wait_for_page(agreement)

        ele_agreement_link = self.browser.find_elements_by_xpath(agreement)

        ele_agreement_link[0].click()

        # Select edit under Account and Rates
        self._wait_for_page('Agreement3.EditAccouts&Rate.Button')
        self._click_element_by_xpath(self._control_xpath_lookup('Agreement3.EditAccouts&Rate.Button'))

        self._wait_for_page('Agreement2.AddClearingAcc.Button')
        self._click_element_by_xpath(self._control_xpath_lookup('Agreement2.AddClearingAcc.Button'))

        # generate unique Account ID -  combination of day, month, year, hour, minute and second
        account_id = time.strftime("%d%m%y%H%M%S")

        # fill Clearing Account ID
        self._fill_clearing_accounts()

        # select SaveNext button
        self._wait_for_page('Agreement2.SaveNext.Button')
        self._click_element_by_xpath(self._control_xpath_lookup('Agreement2.SaveNext.Button'))


    def AmendAgreement(self, User, AgreementID, CA=None, EA=None, RS=None, RSName=None):
        """
        Amend an Agreement: with one or all three 
        Add Clearing Account
        Add Rate Schedule
        Add Rate Schedule
        """

        # Navigate to Agreement->SearchGiveUpAgreement
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')

        self._search_agreement(AgreementID)

        agreement = '//a[contains(text(), "{agreementid}")]'.format(agreementid=AgreementID)

        self._wait_for_page(agreement)
        self._click_element_by_xpath(agreement)

        self._wait_for_page('Agreement3.AmendRates.Button')
        self._click_element_by_xpath(self._control_xpath_lookup('Agreement3.AmendRates.Button'))

        # generate unique Account ID -  combination of day, month, year, hour, minute and second
        account_id = time.strftime("%d%m%y%H%M%S")

        # fix for adding amendment effective date
        #amendment_date = time.strftime("%d-%b-%Y")

        #self._wait_for_page('Agreement2.EffectiveDate.TextBox')

        #self._set_text_box_by_xpath(self._control_xpath_lookup('Agreement2.EffectiveDate.TextBox'), amendment_date)

        #self._click_element_by_xpath(self._control_xpath_lookup('Agreement2.SaveNext.Button'))

        if RS == 'True':
            self._amend_rs(RSName, account_id)

        # generate unique Account ID -  combination of day, month, year, hour, minute and second
        account_id = time.strftime("%d%m%y%H%M%S")

        if EA == 'True':
            self._amend_ea(account_id)

        # generate unique Account ID -  combination of day, month, year, hour, minute and second
        account_id = time.strftime("%d%m%y%H%M%S")

        if CA == 'True':
            self._amend_ca(account_id)

        self._wait_for_page('Agreement2.SaveNext.Button')

        self._click_element_by_xpath(self._control_xpath_lookup('Agreement2.SaveNext.Button'))

        # return Agreement ID
        self._wait_for_page('Agreement3.AgreementID.VerifyText')
        amend_agreement_id_text = self.browser.find_element_by_xpath(self._control_xpath_lookup \
                                                                         ('Agreement3.AgreementID.VerifyText')).text
        amend_agreement_id = amend_agreement_id_text.split(' ')

        return amend_agreement_id[0]


    def SendAmendToApprover(self, User, AgreementID):
        # Navigate to Agreement->SearchGiveUpAgreement
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')

        # Call search agreement with Agreement ID
        self._search_agreement(AgreementID)

        # select link button corresponding to Agreement ID
        agreement = '//a[contains(text(), "{agreement_id}")]'.format(agreement_id=AgreementID)

        self._wait_for_page(agreement)

        self._click_element_by_xpath(agreement)

        self._wait_for_page('Agreement3.SendAmendToApprover.Button')

        self._click_element_by_xpath(self._control_xpath_lookup('Agreement3.SendAmendToApprover.Button'))

        self._check_agreement_status(AgreementID, 'Amd Apr')


    def DeleteCA(self, User, AgreementID):

        # Navigate to Agreement->SearchGiveUpAgreement
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')

        # Call search agreement with Agreement ID
        self._search_agreement(AgreementID)

        # select link button corresponding to Agreement ID
        agreement = '//a[contains(text(), "{agreementid}")]'.format(agreementid=AgreementID)

        self._wait_for_page(agreement)

        self._click_element_by_xpath(agreement)

        # Select edit under Account and Rates
        self._wait_for_page('Agreement3.EditAccouts&Rate.Button')

        self._click_element_by_xpath(self._control_xpath_lookup('Agreement3.EditAccouts&Rate.Button'))

        self._wait_for_page('Agreement2.ClearingAccID.TextBox')

        self._set_text_box_by_xpath(self._control_xpath_lookup('Agreement2.ClearingAccID.TextBox'), '')

        # select SaveNext button
        self._wait_for_page('Agreement2.SaveNext.Button')

        self._click_element_by_xpath(self._control_xpath_lookup('Agreement2.SaveNext.Button'))


    @logged()
    def ValidateViewPDF(self, User, AgreementID):

        # Navigate to Agreement->SearchGiveUpAgreement
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')

        # Call search agreement with Agreement ID
        self._search_agreement(AgreementID)

        # select link button corresponding to Agreement ID
        agreement = '//a[contains(text(), "{agreement_id}")]'.format(agreement_id=AgreementID)

        self._wait_for_page(agreement)

        self._click_element_by_xpath(agreement)

        self._wait_for_page('Agreement3.ViewPDF.Button')

        self._click_element_by_xpath(self._control_xpath_lookup('Agreement3.ViewPDF.Button'))

        time.sleep(2)

        try:
            self._switch_window(self._window_title_lookup('ViewPDF'))
            self.browser.close()
        except:
            self.log.error('{wrong_window} has opened'.format(wrong_window=self.browser.title))


    @logged()
    def ValidatRSAttached(self, User, AgreementID):

        # Navigate to Agreement->SearchGiveUpAgreement
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')

        # Call search agreement with Agreement ID
        self._search_agreement(AgreementID)

        # select link button corresponding to Agreement ID
        agreement = '//a[contains(text(), "{agreement_id}")]'.format(agreement_id=AgreementID)

        self._wait_for_page(agreement)

        self._click_element_by_xpath(agreement)

        self._validate_rs()

        self._switch_to_frame('body')

        self._wait_for_page('Agreement3.EditAccouts&Rate.Button')

        time.sleep(2)

        self._click_element_by_xpath(self._control_xpath_lookup('Agreement3.EditAccouts&Rate.Button'))

        self._validate_rs()


    def CreateRS(self, User, Region, Exchange, ViaVolDisc=None, ViaBanding=None, ViaNormal=None):

        self._navigate_to('Tools', 'MaintainRS')

        self._switch_to_frame('body')

        self._wait_for_page('MaintainRS.PartyName.DropDown')

        self._select_drop_down(self._control_xpath_lookup('MaintainRS.PartyName.DropDown'), 'EGUS Automation 001 party')

        rs_name = time.strftime("%d%m%y%H%M%S")

        self._set_text_box_by_xpath(self._control_xpath_lookup('MaintainRS.RSName.TextBox'), rs_name)

        self._click_element_by_xpath(self._control_xpath_lookup('MaintainRS.ExchangePlus.Img'))

        # self._wait_for_page('MaintainRS.Region.Img')

        #self._click_element_by_xpath(self._control_xpath_lookup('MaintainRS.Region.Img'))

        #xpath for region
        xpath_region = '//td[contains(@onclick, "{region}")]'.format(region=Region)

        self._wait_for_page(xpath_region)

        self._click_element_by_xpath(xpath_region)

        #xpath for exchange
        xpath_exchange = '//a[text()="{exchange}"]'.format(exchange=Exchange)

        self._wait_for_page(xpath_exchange)

        self._click_element_by_xpath(xpath_exchange)

        #self._wait_for_page('MaintainRS.Exchange.Img')

        #self._click_element_by_xpath(self._control_xpath_lookup('MaintainRS.Exchange.Img'))                                                        

        if ViaVolDisc == 'True':
            self._create_rs_voldisc()
        if ViaBanding == 'True':
            self._create_rs_banding()
        if ViaNormal == 'True':
            self._create_rs_normal()

        time.sleep(5)
        self._switch_window(self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

        self._wait_for_page('MaintainRS.Save.Button')

        self.log.info('Click Save button')
        self._click_element_by_xpath(self._control_xpath_lookup('MaintainRS.Save.Button'))

        self._check_alert_message('has been added to the selected party')

        self._switch_window('EGUSHome')


    # helper Function
    def _create_rs_normal(self):
        """
        Create rate schedule Normally i.e. without Banding or Vol Disc
        """
        normal_data = self.parameters.get_parameter('TestSuiteInstance').trade_data.rs_normal_data()

        self._fill_data(normal_data)

        self._click_element_by_xpath(self._control_xpath_lookup('MaintainRS.Default.RadioButton'))

        self._click_element_by_xpath(self._control_xpath_lookup('MaintainRS.MoreDetail.Button'))

        self._switch_window('DefineRate')

        self._wait_for_page('DefineRate.DefaultRate.RadioButton')
        self._check_exists_by_xpath('DefineRate.DefaultRate.RadioButton')

        self._verify_value(self._control_xpath_lookup('DefineRate.Amount.TextBox'), 'value', '123.00000')

        time.sleep(5)
        self.log.info('Click Ok button')
        self._click_element_by_xpath(self._control_xpath_lookup('DefineRate.Ok.Button'))

    def _create_rs_banding(self):
        """
        Create rate schedule via Banding
        """
        self._wait_for_page('MaintainRS.Banding.Button')

        self._click_element_by_xpath(self._control_xpath_lookup('MaintainRS.Banding.Button'))

        self._handle_alert()

        self._switch_window(self._window_title_lookup('Banding'))

        self._login_again('EGUSHome', 'Banding', 'MaintainRS.Banding.Button')

        # get data need to fill on Account & Rate from trade data file
        banding_data = self.parameters.get_parameter('TestSuiteInstance').trade_data.rs_banding_data()

        # fill data on InitiateGiveUpAgreement page
        self._fill_data(banding_data)

        self._verify_value(self._control_xpath_lookup('Banding.Start11.TextBox'), 'value', '1')

        self._verify_value(self._control_xpath_lookup('Banding.Start12.TextBox'), 'value', '4')

        self._verify_value(self._control_xpath_lookup('Banding.Start13.TextBox'), 'value', '7')

        self._verify_value(self._control_xpath_lookup('Banding.Start21.TextBox'), 'value', '1')

        self._verify_value(self._control_xpath_lookup('Banding.Start22.TextBox'), 'value', '2')

        self._verify_value(self._control_xpath_lookup('Banding.Start23.TextBox'), 'value', '3')

        self._click_element_by_xpath(self._control_xpath_lookup('Banding.OK.Button'))


    @logged()
    def _check_alert_message(self, message):
        """
        validate alert message
        """
        time.sleep(5)
        alert = self.browser.switch_to_alert()
        alert_message = alert.text
        if message in alert_message:
            return True
        else:
            return False
        alert.accept()


    @logged()
    def _create_rs_voldisc(self):
        """
        Create rate schedule via Vol Disc
        """
        self._wait_for_page('MaintainRS.VolDisc.Button')

        self._click_element_by_xpath(self._control_xpath_lookup('MaintainRS.VolDisc.Button'))

        self._handle_alert()

        self._switch_window(self._window_title_lookup('VolDisc'))

        self._login_again('EGUSHome', 'VolDisc', 'MaintainRS.VolDisc.Button')

        # get data need to fill on Account & Rate from trade data file
        voldisc_data = self.parameters.get_parameter('TestSuiteInstance').trade_data.rs_voldisc_data()

        # fill data on InitiateGiveUpAgreement page
        self._fill_data(voldisc_data)

        self._click_element_by_xpath(self._control_xpath_lookup('VolDisc.OK.Button'))


    @logged()
    def _validate_rs(self):
        self._wait_for_page('Agreement3.ViewRS.Link')

        self._click_element_by_xpath(self._control_xpath_lookup('Agreement3.ViewRS.Link'))

        try:
            self._switch_window(self._window_title_lookup('ViewRateSchedule'))
            self._login_again('EGUSHome', 'ViewRateSchedule', 'Agreement3.ViewRS.Link')
            self._check_exists_by_xpath(self._control_xpath_lookup('ViewRS.RSName.TextBox'))
            self.browser.close()
            self._switch_window(self._window_title_lookup('EGUSHome'))
        except:
            self.log.error('{wrong_window} has opened'.format(wrong_window=self.browser.title))


    @logged()
    def _amend_ca(self, account_id):
        """
        Amend an Agrement - add Clearing Account on Accounts and Rates
        """
        self._wait_for_page('AddCAs.AddAccount.Button')
        self._click_element_by_xpath(self._control_xpath_lookup('AddCAs.AddAccount.Button'))

        self._wait_for_page('AddCAs.AccountID.TextBox')
        self._set_text_box_by_xpath(self._control_xpath_lookup('AddCAs.AccountID.TextBox'), account_id)

        self._click_element_by_xpath(self._control_xpath_lookup('Agreement2.Save.Button'))


    @logged()
    def _amend_rs(self, rate_schedule, account_id):
        """
        Amend an Agrement - add Rate Schedule on Accounts and Rates
        """
        self._wait_for_page('Agreement2.RSSelectLib.DropDown')

        self._select_drop_down(self._control_xpath_lookup('Agreement2.RSSelectLib.DropDown'), rate_schedule)

        self._click_element_by_xpath(self._control_xpath_lookup('Agreement2.RSSelectLibAttach.Button'))

        self._wait_for_page('Agreement2.RSExeAccID_1.TextBox')
        self._set_text_box_by_xpath(self._control_xpath_lookup('Agreement2.RSExeAccID_1.TextBox'), account_id)

        self._click_element_by_xpath(self._control_xpath_lookup('Agreement2.Save.Button'))


    @logged()
    def _amend_ea(self, account_id):
        """
        Amend an Agrement - add Execution Account on Accounts and Rates
        """
        self._wait_for_page('Agreement2.AddExecutingAcc.Button')
        self._click_element_by_xpath(self._control_xpath_lookup('Agreement2.AddExecutingAcc.Button'))

        self._wait_for_page('AddCAs.AccountID.TextBox')
        self._set_text_box_by_xpath(self._control_xpath_lookup('AddCAs.AccountID.TextBox'), account_id)

        self._click_element_by_xpath(self._control_xpath_lookup('Agreement2.Save.Button'))


    @logged()
    def _amend_ca_search_agreement(self, account_id):
        """
        Add clearing account to an Agreement via EGUS Queue-> Add CAs button
        """
        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.AddCAs.Button'))

        self._wait_for_page('AgreementClearingAccounts')
        self._switch_window(self._window_title_lookup('AgreementClearingAccounts'))

        self._click_element_by_xpath(self._control_xpath_lookup('AddCAs.AddAccount.Button'))

        self._set_text_box(self._control_xpath_lookup('AddCAs.AccountID.TextBox'), account_id)

        self._click_element_by_xpath(self._control_xpath_lookup('AddCAs.Save.Button'))


    @logged()
    def _amend_comment_search_agreement(self, comment_text):
        """
        Add comment to an Agreement via EGUS Queue-> Comments button
        """
        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.Comments.Button'))

        self._switch_window(self._window_title_lookup('AgreementComments'))

        ele_comment = self.browser.find_element_by_xpath(self._control_xpath_lookup('Comments.CommentsText.TextBox'))

        self._wait_for_page(ele_comment)
        ele_comment.click()

        ele_comment.send_keys(comment_text)

        self._click_element_by_xpath(self._control_xpath_lookup('Comments.Save.Button'))


    @logged()
    def _login_user(self, username, password):
        """
        fetch the username and password of the users and logs in the application
        """

        #check if login page title
        self.log.info('Login Page Load')
        title = self._window_title_lookup('EGUSLogin')
        assertTrue(title in self._get_browser_title())

        self.log.info('Enter the username')

        self._wait_for_page('Login.Username.TextBox')

        self._set_text_box_by_xpath(self._control_xpath_lookup('Login.Username.TextBox'), username)

        self.log.info('Enter the password')
        self._set_text_box_by_xpath(self._control_xpath_lookup('Login.Password.TextBox'), password)

        self.log.info('Click to login')
        self._click_element_by_xpath(self._control_xpath_lookup('Login.Login.Button'))


    @logged()
    def _control_xpath_lookup(self, key):
        """
        Returns the xpath for the required key from the ui control dictionary
        """
        return self.ui_controls.get(key)

    @logged()
    def _add_window_handle(self, window_title, window_handle):
        """
        Inserts the window handle for the specified window title
        """
        self.window_handles[window_title] = window_handle


    @logged()
    def _window_title_lookup(self, key):
        """
        Returns the window title for the supplied key
        """
        return self.window_titles.get(key)


    @logged()
    def _get_multiple_agreement_ids(self, SearchValue):
        """
        return Agreement Ids as string with new line
        """
        agreement_ids = SearchValue.split(';')

        return "\n".join(item for item in agreement_ids)


    @logged()
    def _switch_to_frame(self, name):
        """
        select the frame in which element resides
        """
        try:
            time.sleep(2)
            self.browser.switch_to_default_content()
            self.browser.switch_to.frame(name)

        except:
            print 'No frame found'


    @logged()
    def _fill_data(self, values):
        """
        fill data in application by performing action as per control (Button-Click, TextBox-Set etc)
        """

        for value in values:
            time.sleep(2)

            date_value = ''
            number_of_days = ''
            number_of_years = ''

            if 'ViaSearch' in value['Control']:
                self._select_by_search(value)

            elif 'Date' in value['Control']:

                if 'day' in value['Value']:

                    number_of_days = int(value['Value'].split('+')[1])

                    if '+' in value['Value']:

                        date_value = (datetime.date.today() + datetime.timedelta(days=number_of_days)).strftime(
                            "%d-%b-%Y")

                    elif '-' in value['Value']:

                        date_value = (datetime.date.today() - datetime.timedelta(days=number_of_days)).strftime(
                            "%d-%b-%Y")

                elif 'year' in value['Value']:

                    number_of_years = int(value['Value'].split('+')[1])

                    if '+' in value['Value']:

                        date_value = (datetime.date.today() + relativedelta(years=number_of_years)).strftime("%d-%b-%Y")

                    elif '-' in value['Control']:
                        date_value = (datetime.date.today() - relativedelta(years=number_of_years)).strftime("%d-%b-%Y")

                else:

                    date_value = value['Value']

                self._set_text_box_by_xpath(self._control_xpath_lookup(value['Control']), date_value)

            else:
                if value['Control'].split('.')[2] == 'TextBox':
                    self._set_text_box_by_xpath(self._control_xpath_lookup(value['Control']), value['Value'])

                elif value['Control'].split('.')[2] == 'DropDown':
                    self._select_drop_down(self._control_xpath_lookup(value['Control']), value['Value'])

                elif value['Control'].split('.')[2] == 'Link':
                    self._click_element_by_xpath(self._control_xpath_lookup(value['Control']))

                elif value['Control'].split('.')[2] == 'Tab':
                    self._click_element_by_xpath(self._control_xpath_lookup(value['Control']))

                elif value['Control'].split('.')[2] == 'RadioButton' and value['Value'] == '1':
                    self._click_element_by_xpath(self._control_xpath_lookup(value['Control']))


    @logged()
    def _select_drop_down(self, drop_down, select_item):
        """
        Select item from drop down
        """
        self._click_element_by_xpath(drop_down)

        select = Select(self.browser.find_element_by_xpath(drop_down))

        select.select_by_visible_text(select_item)


    @logged()
    def _attach_rs(self,
                   attachrsexisting,
                   attachrslibrary,
                   attachrsmodule,
                   rateschedulename,
                   emodulefilename,
                   search_criteria,
                   exeaccountid):
        """
        Select Rate Schedules with one or all three possible ways:
        1. Via Select Agreement
        2. From Library
        3. Upload eModule file
        """
        if attachrsmodule == 'True':
            self._select_agreement_emodule(emodulefilename, exeaccountid)

        if attachrsexisting == 'True':
            self._select_existing_agreement(exeaccountid, search_criteria)

        if attachrslibrary == 'True':
            self._select_agreement_library(rateschedulename, exeaccountid)


    @logged()
    def _select_existing_agreement(self, exeaccountid, search_criteria):
        """
        Select Rate Schedule Via Select Agreement
        """

        time.sleep(2)
        # click 'Select Agreement' button on Account and Rates page
        self._wait_for_page('Agreement2.RSSelectAgreement.Button')
        self._click_element_by_xpath(self._control_xpath_lookup('Agreement2.RSSelectAgreement.Button'))

        # handle alert - Did you save all your changes? All not saved changes will be lost
        self._handle_alert()

        self._switch_window(self._window_title_lookup('EGUSQueue'))

        self._login_again('EGUSHome', 'EGUSQueue', 'Agreement2.RSSelectAgreement.Button')

        self._search_agreement_via_search_criteria(search_criteria)

        self._wait_for_page('Search.SelectAgreement.RadioButton')
        self._click_element_by_xpath(self._control_xpath_lookup('Search.SelectAgreement.RadioButton'))

        self._click_element_by_xpath(self._control_xpath_lookup('Search.SelectAgreement.Button'))

        self._handle_alert()

        self._switch_window(self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

        self._set_exe_acc_id()


    @logged()
    def _select_agreement_library(self, rate_schedule, exeaccountid):
        """
        Attach Rate Schedule to an Agreement via Rate Schedule Library
        """

        self._wait_for_page('Agreement2.RSSelectLib.DropDown')
        self._select_drop_down(self._control_xpath_lookup('Agreement2.RSSelectLib.DropDown'), rate_schedule)

        self._wait_for_page('Agreement2.RSSelectLibAttach.Button')
        self._click_element_by_xpath(self._control_xpath_lookup('Agreement2.RSSelectLibAttach.Button'))

        self._handle_alert()

        #self._set_text_box_by_xpath(self._control_xpath_lookup('Agreement2.RSExeAccID.TextBox'),exeaccountid)
        self._set_exe_acc_id()


    @logged()
    def _select_agreement_emodule(self, filename, exeaccountid):
        """
        Attach Rate Schedule to an Agreement via upload eModule
        """
        self._wait_for_page('Agreement2.RSeModChooseFile.Button')
        element = self.browser.find_element_by_xpath(self._control_xpath_lookup('Agreement2.RSeModChooseFile.Button'))

        path_emodule = os.path.join(self.base_path, 'SupportFiles', 'EGUS', filename)

        element.send_keys(path_emodule)

        self._click_element_by_xpath(self._control_xpath_lookup('Agreement2.RSeModuleAttach.Button'))

        self._wait_for_page('Agreement2.RSExeAccID.TextBox')
        self._set_text_box_by_xpath(self._control_xpath_lookup('Agreement2.RSExeAccID.TextBox'), exeaccountid)


    @logged()
    def _set_exe_acc_id(self):
        """
        Set executing Account ID for all Rate Schedule attached to an Agreement
        """
        time.sleep(5)
        exe_acc_ids = self.browser.find_elements_by_xpath('//input[starts-with(@name, "executingAccountId")]')

        for exe_acc_id in exe_acc_ids:
            # generate unique Account ID -  combination of day, month, year, hour, minute and second
            account_id = time.strftime("%d%m%y%H%M%S")

            exe_acc_id.send_keys(account_id)

            #to change account id which is combination of date and time
            time.sleep(2)


    @logged()
    def _attach_supplement(self, attach_supplement, upload_supplement, supplement_filename, search_criteria):

        if attach_supplement == 'True':
            self._attach_supplement_from_existing(search_criteria)

        if upload_supplement == 'True':
            self._upload_supplement(supplement_filename)


    @logged()
    def _upload_supplement(self, supplement_file):
        """
        Attach supplement to an Agreement via Suplement file
        """
        self._wait_for_page('Agreement2.SupplementChooseFile.Button')
        element = self.browser.find_element_by_xpath(
            self._control_xpath_lookup('Agreement2.SupplementChooseFile.Button'))

        path_emodule = os.path.join(self.base_path, 'SupportFiles', 'EGUS', supplement_file)

        element.send_keys(path_emodule)

        self._click_element_by_xpath(self._control_xpath_lookup('Agreement2.SupplementAttach.Button'))


    @logged()
    def _attach_supplement_from_existing(self, search_criteria):
        """
        attached supplement from existing agreement
        """
        self._wait_for_page('Agreement2.SupplSelectAgreement.Button')
        self._click_element_by_xpath(self._control_xpath_lookup('Agreement2.SupplSelectAgreement.Button'))

        self._handle_alert()

        self._switch_window(self._window_title_lookup('EGUSQueue'))

        self._search_agreement_via_search_criteria(search_criteria)

        self._wait_for_page('Search.SelectAgreement.Button')
        self._click_element_by_xpath(self._control_xpath_lookup('Search.SelectAgreement.Button'))


    @logged()
    def _search_agreement(self, agreement_id):
        """
        Search and Select Agreement with Agreement ID as agreement_id
        """
        # enter and find agreement
        self._switch_to_frame('body')

        self._wait_for_page('SearchAgreement.FilterAgrID.TextBox')

        self._set_text_box_by_xpath(self._control_xpath_lookup('SearchAgreement.FilterAgrID.TextBox'), agreement_id)

        # click search button
        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.Search.Button'))


    @logged()
    def _search_agreement_via_search_criteria(self, search_criteria):
        """
        Search and Select Agreement with Agreement ID as agreement_id
        """
        search = search_criteria.split('=')
        field = search[0]
        value = search[1]

        self._switch_to_frame('body')

        self._wait_for_page('SearchAgreement.FilterAgrID.TextBox')

        self._set_text_box_by_xpath(self._control_xpath_lookup('SearchAgreement.FilterAgrID.TextBox'), '')

        if field == 'agreement_id':
            self._set_text_box_by_xpath(self._control_xpath_lookup('SearchAgreement.FilterAgrID.TextBox'), value)

        elif field == 'rate_schedule':
            self._set_text_box_by_xpath(self._control_xpath_lookup('SearchAgreement.FilterRS.TextBox'), value)

        # click search button
        self._wait_for_page('SearchAgreement.Search.Button')
        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.Search.Button'))


    @logged()
    def _navigate_to(self, tab, link):
        """
        to navigate to particular page Agreement (tab) -> InitiateGive-UPAgreement page (link)
        """
        self._switch_to_frame('menu')

        self._wait_for_page('HomePage.Agreements.Tab')

        if tab == 'Agreements':
            self._click_element_by_xpath(self._control_xpath_lookup('HomePage.Agreements.Tab'))

        elif tab == 'Admin':
            self._click_element_by_xpath(self._control_xpath_lookup('HomePage.Admin.Tab'))

        elif tab == 'Tools':
            self._click_element_by_xpath(self._control_xpath_lookup('HomePage.Tools.Tab'))

        time.sleep(2)

        if link == 'InitiateGiveUpAgreement':
            self._click_element_by_xpath(self._control_xpath_lookup('Agreement.InitiateGiveUpAgreement.Link'))

        elif link == 'SearchGiveUpAgreement':
            self._click_element_by_xpath(self._control_xpath_lookup('Agreement.SearchGiveUpAgreement.Link'))

        elif link == 'WaiverApplicationQueue':
            self._click_element_by_xpath(self._control_xpath_lookup('HomePage.WaiverAppliQueue.Link'))

        elif link == 'MaintainRS':
            self._click_element_by_xpath(self._control_xpath_lookup('Tools.MaintainRS.Link'))


    @logged()
    def _select_by_search(self, value):
        """
        To select parties on InitiateGive-UPAgreement page via Search button
        """

        # click on respective search button
        self._click_element_by_xpath(self._control_xpath_lookup(value['Control']))

        self._switch_window(self._window_title_lookup('SearchInstitutions&Parties'))

        # enter party name in search text box
        self._set_text_box_by_xpath(self._control_xpath_lookup('SearchParty.Name.TextBox'), value['Value'])

        # select radio button for 'Party
        self._wait_for_page('SearchParty.Party.RadioButton')
        self._click_element_by_xpath(self._control_xpath_lookup('SearchParty.Party.RadioButton'))

        # click Search button on search party window
        self._wait_for_page('SearchParty.Search.Button')
        self._click_element_by_xpath(self._control_xpath_lookup('SearchParty.Search.Button'))

        # select radio button corresponding to party name pass
        # value attribute of radio button will start with party name

        x_path = '//input[contains(@name, "selectPartyRadio") and contains(@value, "{partyname}")]'.format(
            partyname=value['Value'])

        self._wait_for_page(x_path)
        self._click_element_by_xpath(x_path)

        # select Add Party To Agreement button
        self._wait_for_page('SearchParty.AddPartyToAgrmt.Button')
        self._click_element_by_xpath(self._control_xpath_lookup('SearchParty.AddPartyToAgrmt.Button'))

        self._switch_window(self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')


    @logged()
    def _waiver_agreement(self, reason, reason_description, rs_pdf_file):
        """
        Apply for Waiver based upon one out of 5 reasons
        i.e. reason1, reason2, reason3...reason5
        """
        self._wait_for_page('Agreement2.Waiver.Button')

        self._click_element_by_xpath(self._control_xpath_lookup('Agreement2.Waiver.Button'))

        self._handle_alert()

        reason_xpath = '//input[@name = "{reason}"]'.format(reason=reason)

        self._wait_for_page(reason_xpath)
        self._click_element_by_xpath(reason_xpath)

        self._wait_for_page('Waiver.ReasonDescription.TextBox')
        element = self.browser.find_element_by_xpath(self._control_xpath_lookup('Waiver.ReasonDescription.TextBox'))

        element.send_keys(reason_description)

        if rs_pdf_file != '':
            element = self.browser.find_element_by_xpath(self._control_xpath_lookup('Waiver.ChooseFile.Button'))

            path_pdf_file = os.path.join(self.base_path, 'SupportFiles', 'EGUS', rs_pdf_file)

            element.send_keys(path_pdf_file)

            self._wait_for_page('Waiver.Attach.Button')
            self._click_element_by_xpath(self._control_xpath_lookup('Waiver.Attach.Button'))

            self._wait_for_page('Waiver.Save.Button')
            self._click_element_by_xpath(self._control_xpath_lookup('Waiver.Save.Button'))

        self._wait_for_page('Agreement2.WaiverPending.Link')

        self._click_element_by_xpath(self._control_xpath_lookup('Agreement2.WaiverPending.Link'))

        self._switch_window(self._window_title_lookup('WaiverRequest'))

        self._login_again('EGUSHome', 'WaiverRequest', 'Agreement2.WaiverPending.Link')

        self._wait_for_page('WaiverRequest.ID.VerifyText')
        waiver_request_id = self.browser.find_element_by_xpath(
            self._control_xpath_lookup('WaiverRequest.ID.VerifyText')).text

        waiver_agreement_id = self.browser.find_element_by_xpath(self._control_xpath_lookup(
            'WaiverRequest.AgreementID.VerifyText')).text

        self.browser.close()

        self.log.info('Wiaver ID - {waiver_request_id}'.format(waiver_request_id=waiver_request_id))

        self.log.info('Agreement ID - {waiver_agreement_id}'.format(waiver_agreement_id=waiver_agreement_id))

        return '{waiver_agreement_id};{waiver_request_id}'.format(waiver_agreement_id=waiver_agreement_id,
                                                                  waiver_request_id=waiver_request_id)


    @logged()
    def _upload_rs_pdf(self, filename, exeaccountid):
        """
        Upload Rate Schedule via pdf file post the waiver approval
        """
        self._wait_for_page('Agreement2.RSPDFChooseFile.Button')

        element = self.browser.find_element_by_xpath(self._control_xpath_lookup('Agreement2.RSPDFChooseFile.Button'))

        path_emodule = os.path.join(self.base_path, 'SupportFiles', 'EGUS', filename)

        element.send_keys(path_emodule)

        self._click_element_by_xpath(self._control_xpath_lookup('Agreement2.AttachPDFRate.Button'))

        self._set_text_box_by_xpath(self._control_xpath_lookup('Agreement2.RSExeAccID.TextBox'), exeaccountid)


    @logged()
    def _handle_alert(self):
        """
        handle expected application alerts like - all processors have been notified this Agreement is ready for Review
        """

        try:
            time.sleep(5)
            alert = self.browser.switch_to_alert()
            alert_message = alert.text
            alert.accept()
            self.log.info('Alert {alert_message} is handle'.format(alert_message=alert_message))
        except:
            print "no alert"


    @logged()
    def _handle_certificate_error(self):
        """
        Handle certificate error by selecting on 'Continue with....' on Microsoft Internet Explorer
        """
        for i in range(5):
            try:
                time.sleep(2)
                if "Certificate Error" in self.browser.title:
                    self.browser.get("javascript:document.getElementById('overridelink').click();")
                    self.log.info('Certificate Error handle successfully before {window_title}'.format(
                        window_title=self.browser.title))
                    return
                if "Certificate Error" not in self.browser.title:
                    return
            except:
                self.log.info('Handle No Certificate Error -- Attempt {ii}'.format(ii=i))

            self.log.info(' '.format(ii=i))


    @logged()
    def _switch_window(self, window_title):
        for i in range(5):
            try:
                time.sleep(1)
                for handle in self.browser.window_handles:
                    self.browser.switch_to.window(handle)
                    self._handle_certificate_error()
                    if self.browser.title == window_title or 'Login' in self.browser.title:
                        self.log.info('Switch to window {window_title}'.format(window_title=window_title))
                        return
                self.log.info('Switch to window {window_title} -- Attempt {ii}'.format(window_title=window_title))
            except:
                pass
        self.log.error('{window_title} is not found'.format(window_title=window_title))


    @logged()
    def _login_again(self, before_window, after_window, control_key):
        time.sleep(2)
        if "Login" in self.browser.title:
            self._login_user(username=self.username, password=self.password)
            self.log.info('Re-login to system')
            self.browser.close()
            self.log.info('Close Window')
            self._switch_window(self._window_title_lookup(before_window))
            self._switch_to_frame('body')
            self._wait_for_page(control_key)
            time.sleep(2)
            self._click_element_by_xpath(self._control_xpath_lookup(control_key))
            self._handle_alert()
            self._switch_window(self._window_title_lookup(after_window))


    @logged()
    def _check_agreement_status(self, agreement_id, expected_status):
        """
        """

        self._switch_to_frame('body')

        status_xpath = '//a[@href="#" and @title ="Click to View Actions"]'

        self._wait_for_page(status_xpath)
        ele_status = self.browser.find_element_by_xpath(status_xpath)

        actual_status = ele_status.text

        self.log.info('Checking agreement status actual status = {actual_status} and excepted status = '
                      '{expected_status}'.format(actual_status=actual_status, expected_status=expected_status))

        assertTrue(actual_status == expected_status)


    @logged()
    def _fill_clearing_accounts(self):
        """
        """
        self._wait_for_page('Agreement2.ClearingAccID.TextBox')
        clearing_accounts = self.browser.find_elements_by_xpath(
            self._control_xpath_lookup('Agreement2.ClearingAccID.TextBox'))

        for clearing_account in clearing_accounts:
            account_id = time.strftime("%d%m%y%H%M%S")
            self._set_text_box(clearing_account, account_id)
            time.sleep(2)


    @logged()
    def _wait_for_page(self, control_key):
        delay = 15  # seconds
        try:
            ele_xpath = self._control_xpath_lookup(control_key)
            WebDriverWait(self.browser, delay).until(EC.presence_of_element_located((By.XPATH, ele_xpath)))

            self.log.info('Page load in time')

        except TimeoutException:
            self.log.error('Loading took too much time')


    @logged()
    def _check_exists_by_xpath(self, xpath):
        try:
            time.sleep(5)
            self.browser.find_element_by_xpath(xpath)
        except NoSuchElementException:
            return False
        return True


    @logged()
    def _verify_value(self, xpath, property, expected_value):
        """
        Verify attribute of an element
        """
        element = self.browser.find_element_by_xpath(xpath)
        actual_value = element.get_attribute(property)
        assertTrue(actual_value == expected_value)


    @logged()
    def SearchInstitute(self, User, InstituteName):
        """
        To search Institute via Search Institutions and Parties tab.
        """

        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page('SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(self._control_xpath_lookup('MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.SearchInProgress'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.AttachRS.AgID'))

        self._switch_window(self._window_title_lookup('Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Lib.SelectErate'))

        # Select Add to existing
        self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Action.Dropdown'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'))

        account_id = time.strftime("%d%m%y%H%M%S")
        self._set_text_box_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'), account_id)

        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._click_element_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Message'))

        self._switch_window(self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

    @logged()
    def SearchInstitute2(self, User, InstituteName):

        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page('SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(self._control_xpath_lookup('MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.SearchReview'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.AttachRS.AgID'))

        self._switch_window(self._window_title_lookup('Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Lib.SelectErate'))

        # Select Add to existing
        self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Action.Dropdown'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'))

        account_id = time.strftime("%d%m%y%H%M%S")
        self._set_text_box_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'), account_id)

        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._click_element_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Message'))

        self._switch_window(self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

    @logged()
    def SearchInstitute3(self, User, InstituteName):
        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page('SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(self._control_xpath_lookup('MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.SearchApproval'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.AttachRS.AgID'))

        self._switch_window(self._window_title_lookup('Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Lib.SelectErate'))

        # Select Add to existing
        self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Action.Dropdown'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'))

        account_id = time.strftime("%d%m%y%H%M%S")
        self._set_text_box_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'), account_id)

        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._click_element_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Message'))

        self._switch_window(self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

    @logged()
    def SearchInstitute4(self, User, InstituteName):
        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page('SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(self._control_xpath_lookup('MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.SearchAmended'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.AttachRS.AgID'))

        self._switch_window(self._window_title_lookup('Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Lib.SelectErate'))

        # Select Add to existing
        self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Action.Dropdown'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'))

        account_id = time.strftime("%d%m%y%H%M%S")
        self._set_text_box_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'), account_id)

        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._click_element_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Message'))

        self._switch_window(self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

    @logged()
    def SearchInstitute5(self, User, InstituteName):
        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page('SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(self._control_xpath_lookup('MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.SearchExecuted'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.AttachRS.AgID'))

        self._switch_window(self._window_title_lookup('Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Lib.SelectErate'))

        # Select Add to existing
        self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Action.Dropdown'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'))

        account_id = time.strftime("%d%m%y%H%M%S")
        self._set_text_box_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'), account_id)

        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._click_element_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Message'))

        self._switch_window(self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

    @logged()
    def SearchInstitute6(self, User, InstituteName):
        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page('SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(self._control_xpath_lookup('MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.SearchStale'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.AttachRS.AgID'))

        self._switch_window(self._window_title_lookup('Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Lib.SelectErate'))

        # Select Add to existing
        self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Action.Dropdown'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'))

        account_id = time.strftime("%d%m%y%H%M%S")
        self._set_text_box_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'), account_id)

        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._click_element_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Message'))

        self._switch_window(self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

    @logged()
    def SearchInstitute7(self, User, InstituteName):
        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page('SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(self._control_xpath_lookup('MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.SearchTerminated'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(
            self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.AttachRS.AgID'))

        self._switch_window(self._window_title_lookup('Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        #self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Lib.SelectErate'))

        # Select Add to existing
        #self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Action.Dropdown'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        #self._check_exists_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'))

        #account_id = time.strftime("%d%m%y%H%M%S")
        #self._set_text_box_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'), account_id)

        #self._check_exists_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        #self._click_element_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        #self._check_exists_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Message'))

        self._handle_alert()

        self._switch_window(self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

    @logged()
    def InitiateNewVersion(self, User, InstituteName):
        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page('SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(self._control_xpath_lookup('MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.SearchInProgress'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(
            self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.AttachRS.AgID'))

        self._switch_window(self._window_title_lookup('Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Lib.SelectErate'))

        # Select Add to existing
        self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Action.Dropdown2'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'))

        account_id = time.strftime("%d%m%y%H%M%S")
        self._set_text_box_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'), account_id)

        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._click_element_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._handle_alert()

        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Message'))

        self._switch_window(self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

    @logged()
    def InitiateNewVersion2(self, User, InstituteName):
        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page('SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(self._control_xpath_lookup('MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(
            self._control_xpath_lookup('SearchAgreement.SearchReview'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(
            self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup('SearchAgreement.AttachRS.AgID'))

        self._switch_window(self._window_title_lookup('Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Lib.SelectErate'))

        # Select Add to existing
        self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Action.Dropdown2'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'))

        account_id = time.strftime("%d%m%y%H%M%S")
        self._set_text_box_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'), account_id)

        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._click_element_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._handle_alert()

        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Message'))

        self._switch_window(self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

    @logged()
    def InitiateNewVersion3(self, User, InstituteName):
        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page('SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(
            self._control_xpath_lookup('MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(
            self._control_xpath_lookup('SearchAgreement.SearchApproval'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(
            self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup('SearchAgreement.AttachRS.AgID'))

        self._switch_window(self._window_title_lookup('Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Lib.SelectErate'))

        # Select Add to existing
        self._click_element_by_xpath(
            self._control_xpath_lookup('AttachRs.Action.Dropdown2'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'))

        account_id = time.strftime("%d%m%y%H%M%S")
        self._set_text_box_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'),
                                    account_id)

        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._click_element_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._handle_alert()

        self._check_exists_by_xpath(
            self._control_xpath_lookup('AttachRs.Executing.Message'))

        self._switch_window(self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

    @logged()
    def InitiateNewVersion4(self, User, InstituteName):
        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page('SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(
            self._control_xpath_lookup('MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(
            self._control_xpath_lookup('SearchAgreement.SearchAmended'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(
            self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup('SearchAgreement.AttachRS.AgID'))

        self._switch_window(self._window_title_lookup('Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        self._click_element_by_xpath(
            self._control_xpath_lookup('AttachRs.Lib.SelectErate'))

        # Select Add to existing
        self._click_element_by_xpath(
            self._control_xpath_lookup('AttachRs.Action.Dropdown2'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'))

        account_id = time.strftime("%d%m%y%H%M%S")
        self._set_text_box_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'),
                                    account_id)

        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._click_element_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._handle_alert()

        self._check_exists_by_xpath(
            self._control_xpath_lookup('AttachRs.Executing.Message'))

        self._switch_window(self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

    @logged()
    def InitiateNewVersion5(self, User, InstituteName):
        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page('SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(
            self._control_xpath_lookup('MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(
            self._control_xpath_lookup('SearchAgreement.SearchExecuted'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(
            self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup('SearchAgreement.AttachRS.AgID'))

        self._switch_window(self._window_title_lookup('Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        self._click_element_by_xpath(
            self._control_xpath_lookup('AttachRs.Lib.SelectErate'))

        # Select Add to existing
        self._click_element_by_xpath(
            self._control_xpath_lookup('AttachRs.Action.Dropdown2'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'))

        account_id = time.strftime("%d%m%y%H%M%S")
        self._set_text_box_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'),
                                    account_id)

        self._check_exists_by_xpath(
            self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._click_element_by_xpath(
            self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._handle_alert()

        self._check_exists_by_xpath(
            self._control_xpath_lookup('AttachRs.Executing.Message'))

        self._switch_window(self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

    @logged()
    def InitiateNewVersion6(self, User, InstituteName):
        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page('SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(
            self._control_xpath_lookup('MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(
            self._control_xpath_lookup('SearchAgreement.SearchStale'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(
            self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup('SearchAgreement.AttachRS.AgID'))

        self._switch_window(self._window_title_lookup('Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        self._click_element_by_xpath(
            self._control_xpath_lookup('AttachRs.Lib.SelectErate'))

        # Select Add to existing
        self._click_element_by_xpath(
            self._control_xpath_lookup('AttachRs.Action.Dropdown2'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        self._check_exists_by_xpath(
            self._control_xpath_lookup('AttachRs.Exct.ID'))

        account_id = time.strftime("%d%m%y%H%M%S")
        self._set_text_box_by_xpath(
            self._control_xpath_lookup('AttachRs.Exct.ID'), account_id)

        self._check_exists_by_xpath(
            self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._click_element_by_xpath(
            self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._handle_alert()

        self._check_exists_by_xpath(
            self._control_xpath_lookup('AttachRs.Executing.Message'))

        self._switch_window(self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

    @logged()
    def InitiateNewVersion7(self, User, InstituteName):
        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page('SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(
            self._control_xpath_lookup('MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(
            self._control_xpath_lookup('SearchAgreement.SearchTerminated'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup('SearchAgreement.AttachRS.AgID'))

        self._switch_window(self._window_title_lookup('Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        #self._click_element_by_xpath(
            #self._control_xpath_lookup('AttachRs.Lib.SelectErate'))

        # Select Add to existing
        #self._click_element_by_xpath(
            #self._control_xpath_lookup('AttachRs.Action.Dropdown2'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        #self._check_exists_by_xpath(
            #self._control_xpath_lookup('AttachRs.Exct.ID'))

        #account_id = time.strftime("%d%m%y%H%M%S")
        #self._set_text_box_by_xpath(
            #self._control_xpath_lookup('AttachRs.Exct.ID'), account_id)

        #self._check_exists_by_xpath(
            #self._control_xpath_lookup('AttachRS.ApplyButton'))

        #self._click_element_by_xpath(
            #self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._handle_alert()

        #self._check_exists_by_xpath(
            #self._control_xpath_lookup('AttachRs.Executing.Message'))

        self._switch_window(self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

    @logged()
    def InitiateFastPath(self, User, InstituteName):
        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page('SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(
            self._control_xpath_lookup('MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(self._control_xpath_lookup(
            'SearchAgreement.SearchInProgress'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup('SearchAgreement.AttachRS.AgID'))

        self._switch_window(self._window_title_lookup('Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        self._click_element_by_xpath(
            self._control_xpath_lookup('AttachRs.Lib.SelectErate'))

        # Select Add to existing
        self._click_element_by_xpath(
            self._control_xpath_lookup('AttachRs.Action.Dropdown3'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        self._check_exists_by_xpath(
            self._control_xpath_lookup('AttachRs.Exct.ID'))

        account_id = time.strftime("%d%m%y%H%M%S")
        self._set_text_box_by_xpath(
            self._control_xpath_lookup('AttachRs.Exct.ID'), account_id)

        self._check_exists_by_xpath(
            self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._click_element_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._handle_alert()

        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Message'))

        self._switch_window(self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

    @logged()
    def InitiateFastPath2(self, User, InstituteName):
        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page('SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(self._control_xpath_lookup(
            'SearchAgreement.SearchReview'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AttachRS.AgID'))

        self._switch_window(self._window_title_lookup('Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        self._click_element_by_xpath(
            self._control_xpath_lookup('AttachRs.Lib.SelectErate'))

        # Select Add to existing
        self._click_element_by_xpath(
            self._control_xpath_lookup('AttachRs.Action.Dropdown3'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        self._check_exists_by_xpath(
            self._control_xpath_lookup('AttachRs.Exct.ID'))

        account_id = time.strftime("%d%m%y%H%M%S")
        self._set_text_box_by_xpath(
            self._control_xpath_lookup('AttachRs.Exct.ID'),
            account_id)

        self._check_exists_by_xpath(
            self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._click_element_by_xpath(
            self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._handle_alert()

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Executing.Message'))

        self._switch_window(self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

    @logged()
    def InitiateFastPath3(self, User, InstituteName):
        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page('SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(self._control_xpath_lookup(
            'SearchAgreement.SearchApproval'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AttachRS.AgID'))

        self._switch_window(
            self._window_title_lookup('Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Lib.SelectErate'))

        # Select Add to existing
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Action.Dropdown3'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        self._check_exists_by_xpath(
            self._control_xpath_lookup('AttachRs.Exct.ID'))

        account_id = time.strftime("%d%m%y%H%M%S")
        self._set_text_box_by_xpath(
            self._control_xpath_lookup('AttachRs.Exct.ID'),
            account_id)

        self._check_exists_by_xpath(
            self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._click_element_by_xpath(
            self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._handle_alert()

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Executing.Message'))

        self._switch_window(
            self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

    @logged()
    def InitiateFastPath4(self, User, InstituteName):
        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements',
                          'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page(
            'SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.SearchAmended'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AttachRS.AgID'))

        self._switch_window(
            self._window_title_lookup('Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Lib.SelectErate'))

        # Select Add to existing
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Action.Dropdown3'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        self._check_exists_by_xpath(
            self._control_xpath_lookup('AttachRs.Exct.ID'))

        account_id = time.strftime("%d%m%y%H%M%S")
        self._set_text_box_by_xpath(
            self._control_xpath_lookup('AttachRs.Exct.ID'),
            account_id)

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'AttachRS.ApplyButton'))

        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'AttachRS.ApplyButton'))

        self._handle_alert()

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Executing.Message'))

        self._switch_window(
            self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

    @logged()
    def InitiateFastPath5(self, User, InstituteName):
        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements',
                          'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page(
            'SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.SearchExecuted'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AttachRS.AgID'))

        self._switch_window(
            self._window_title_lookup('Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Lib.SelectErate'))

        # Select Add to existing
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Action.Dropdown3'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Exct.ID'))

        account_id = time.strftime("%d%m%y%H%M%S")
        self._set_text_box_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Exct.ID'), account_id)

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'AttachRS.ApplyButton'))

        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'AttachRS.ApplyButton'))

        self._handle_alert()

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Executing.Message'))

        self._switch_window(
            self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

    @logged()
    def InitiateFastPath6(self, User, InstituteName):
        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements',
                          'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page(
            'SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.SearchStale'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AttachRS.AgID'))

        self._switch_window(
            self._window_title_lookup('Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Lib.SelectErate'))

        # Select Add to existing
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Action.Dropdown3'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Exct.ID'))

        account_id = time.strftime("%d%m%y%H%M%S")
        self._set_text_box_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Exct.ID'), account_id)

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'AttachRS.ApplyButton'))

        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'AttachRS.ApplyButton'))

        self._handle_alert()

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Executing.Message'))

        self._switch_window(
            self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

    @logged()
    def InitiateFastPath7(self, User, InstituteName):
        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements',
                          'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page(
            'SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.SearchTerminated'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AttachRS.AgID'))

        self._switch_window(
            self._window_title_lookup(
                'Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        #self._click_element_by_xpath(
            #self._control_xpath_lookup(
                #'AttachRs.Lib.SelectErate'))

        # Select Add to existing
        #self._click_element_by_xpath(
            #self._control_xpath_lookup(
                #'AttachRs.Action.Dropdown3'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        #self._check_exists_by_xpath(
            #self._control_xpath_lookup(
                #'AttachRs.Exct.ID'))

        #account_id = time.strftime(
            #"%d%m%y%H%M%S")
        #self._set_text_box_by_xpath(
            #self._control_xpath_lookup(
                #'AttachRs.Exct.ID'), account_id)

        #self._check_exists_by_xpath(
            #self._control_xpath_lookup(
                #'AttachRS.ApplyButton'))

        #self._click_element_by_xpath(
            #self._control_xpath_lookup(
                #'AttachRS.ApplyButton'))

        self._handle_alert()

        #self._check_exists_by_xpath(
            #self._control_xpath_lookup(
                #'AttachRs.Executing.Message'))

        self._switch_window(
            self._window_title_lookup(
                'EGUSHome'))

        self._switch_to_frame('body')

    @logged()
    def CopyAgreementAddRS(self, User, InstituteName):
        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements',
                          'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page(
            'SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.SearchInProgress'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AttachRS.AgID'))

        self._switch_window(
            self._window_title_lookup(
                'Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Lib.SelectErate'))

        # Select Add to existing
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Action.Dropdown4'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Exct.ID'))

        account_id = time.strftime(
            "%d%m%y%H%M%S")
        self._set_text_box_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Exct.ID'), account_id)

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'AttachRS.ApplyButton'))

        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'AttachRS.ApplyButton'))

        self._handle_alert()

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Executing.Message'))

        self._switch_window(
            self._window_title_lookup(
                'EGUSHome'))

        self._switch_to_frame('body')

    @logged()
    def CopyAgreementAddRS2(self, User, InstituteName):
        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page('SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(self._control_xpath_lookup(
            'SearchAgreement.SearchReview'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AttachRS.AgID'))

        self._switch_window(self._window_title_lookup('Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        self._click_element_by_xpath(
            self._control_xpath_lookup('AttachRs.Lib.SelectErate'))

        # Select Add to existing
        self._click_element_by_xpath(
            self._control_xpath_lookup('AttachRs.Action.Dropdown4'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        self._check_exists_by_xpath(
            self._control_xpath_lookup('AttachRs.Exct.ID'))

        account_id = time.strftime("%d%m%y%H%M%S")
        self._set_text_box_by_xpath(
            self._control_xpath_lookup('AttachRs.Exct.ID'),
            account_id)

        self._check_exists_by_xpath(
            self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._click_element_by_xpath(
            self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._handle_alert()

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Executing.Message'))

        self._switch_window(self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

    @logged()
    def CopyAgreementAddRS3(self, User, InstituteName):
        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements', 'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page('SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(self._control_xpath_lookup(
            'SearchAgreement.SearchApproval'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AttachRS.AgID'))

        self._switch_window(
            self._window_title_lookup('Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Lib.SelectErate'))

        # Select Add to existing
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Action.Dropdown4'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        self._check_exists_by_xpath(
            self._control_xpath_lookup('AttachRs.Exct.ID'))

        account_id = time.strftime("%d%m%y%H%M%S")
        self._set_text_box_by_xpath(
            self._control_xpath_lookup('AttachRs.Exct.ID'),
            account_id)

        self._check_exists_by_xpath(
            self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._click_element_by_xpath(
            self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._handle_alert()

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Executing.Message'))

        self._switch_window(
            self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

    @logged()
    def CopyAgreementAddRS4(self, User, InstituteName):
        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements',
                          'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page(
            'SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.SearchAmended'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AttachRS.AgID'))

        self._switch_window(
            self._window_title_lookup('Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Lib.SelectErate'))

        # Select Add to existing
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Action.Dropdown4'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        self._check_exists_by_xpath(
            self._control_xpath_lookup('AttachRs.Exct.ID'))

        account_id = time.strftime("%d%m%y%H%M%S")
        self._set_text_box_by_xpath(
            self._control_xpath_lookup('AttachRs.Exct.ID'),
            account_id)

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'AttachRS.ApplyButton'))

        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'AttachRS.ApplyButton'))

        self._handle_alert()

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Executing.Message'))

        self._switch_window(
            self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

    @logged()
    def CopyAgreementAddRS5(self, User, InstituteName):
        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements',
                          'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page(
            'SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.SearchExecuted'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'SearchAgreement.AttachRS.AgID'))

        self._switch_window(
            self._window_title_lookup('Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Lib.SelectErate'))

        # Select Add to existing
        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Action.Dropdown4'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Exct.ID'))

        account_id = time.strftime("%d%m%y%H%M%S")
        self._set_text_box_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Exct.ID'), account_id)

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'AttachRS.ApplyButton'))

        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'AttachRS.ApplyButton'))

        self._handle_alert()

        self._check_exists_by_xpath(
            self._control_xpath_lookup(
                'AttachRs.Executing.Message'))

        self._switch_window(
            self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')
    @logged()
    def CopyAgreementAddRS6(self, User, InstituteName):
        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements',
                          'SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page(
            'SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(
            self._control_xpath_lookup(
                'MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.SearchStale'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.AttachRS.AgID'))

        self._switch_window(self._window_title_lookup('Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Lib.SelectErate'))

        # Select Add to existing
        self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Action.Dropdown4'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'))

        account_id = time.strftime("%d%m%y%H%M%S")
        self._set_text_box_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'), account_id)

        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._click_element_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._handle_alert()

        self._check_exists_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Message'))

        self._switch_window(self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')

    @logged()
    def CopyAgreementAddRS7(self, User, InstituteName):
        # Navigate to Search Give UP Agreement in Agreements Tab
        self._navigate_to('Agreements','SearchGiveUpAgreement')
        self._switch_to_frame('body')

        # Find agreement eligible for Attach RS.
        self._wait_for_page('SearchAgreement.AgreementId.ID')

        # self._select_drop_down(self._control_xpath_lookup('SearchAgreement.RSType.DropDown'), '2')

        self._click_element_by_xpath(self._control_xpath_lookup('MyQueue.RSType.SelectErate'))

        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.SearchTerminated'))

        # Select Checkbox and Open AttachRs Window

        self._check_exists_by_xpath(self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.AgreementId.CheckBox'))
        self._click_element_by_xpath(self._control_xpath_lookup('SearchAgreement.AttachRS.AgID'))

        self._switch_window(self._window_title_lookup('Attach RS'))

        # select radio button for 'Party
        # Select First RS from Library dropdown Dropdown
        #self._click_element_by_xpath(
            #self._control_xpath_lookup(
                #'AttachRs.Lib.SelectErate'))

        # Select Add to existing
        #self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Action.Dropdown4'))

        # self._click_element_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Role'))
        #self._check_exists_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'))

        #account_id = time.strftime("%d%m%y%H%M%S")
        #self._set_text_box_by_xpath(self._control_xpath_lookup('AttachRs.Exct.ID'), account_id)

        #self._check_exists_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        #self._click_element_by_xpath(self._control_xpath_lookup('AttachRS.ApplyButton'))

        self._handle_alert()

        #self._check_exists_by_xpath(self._control_xpath_lookup('AttachRs.Executing.Message'))

        self._switch_window(self._window_title_lookup('EGUSHome'))

        self._switch_to_frame('body')




