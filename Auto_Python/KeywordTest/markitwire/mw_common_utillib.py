from core.logs import logged
from core import utils
import re
from core import logs
from core import test_user

class SupportFunctions(test_user.TestUser):
    def __init__(self, user, community, products, parameters, read_db):
        self.parameters =  parameters
        self.base_path = self.parameters.get_parameter('BasePath')
        self.community = community
        self.logger = logs.Logger()
        self.log = self.logger.get_logger()

    @logged()
    def _parse_deal_data(self, deal_data=None, deal_data_file=None):
        """ Parses the data in the deal_data and deal_data_file into one string to check the XML with. """
        checks = []

        def _reformat_deal_data(deal_data, checks):
            for item in [x for x in deal_data.replace(';', '\n').split('\n')]:
                item = self._convert_set_to_check(item)

                assert '==' in item or '<>' in item, 'Check must use "==" or "<>" to separate xpath and value and must not be blank.'

                xpath, expected = re.split('==|<>', item)

                xpath = self.parameters.replace_parameter(xpath)

                expected = self._replace_lebic_from_le_name(expected)

                if '==' in item:
                    checks.append('{xpath}=={expected}'.format(xpath=xpath, expected=expected))
                else:
                    checks.append('{xpath}<>{expected}'.format(xpath=xpath, expected=expected))

        if deal_data:
            _reformat_deal_data(deal_data, checks)

        if deal_data_file:
            if '\\' in deal_data_file[:1]:
                deal_data_file = deal_data_file[1:]
            deal_data_file = utils.path_join(self.base_path, 'TradeData', deal_data_file)

            _reformat_deal_data(utils.read_file_contents(deal_data_file), checks)

        self.log.info(checks)
        self.log.info(';'.join(checks))

        return ';'.join(checks)

    @logged()
    def _convert_set_to_check(self, item):
        """ This converts a string for setting a value into one that can be used for checking.

            Example 1:
            SetNode,//amount,123456
            Is converted to:
            //amount==123456

            Example 2:
            SetAttribute,//party,id,partyA
            Is converted to:
            //party/@id==partyA
        """

        set_value_pattern = re.compile('^SetNode,(.*?),(.*?)$')

        set_attribute_pattern = re.compile('^SetAttribute,(.*?),(.*?),(.*?)$')

        if set_value_pattern.match(item):
            xpath, value = set_value_pattern.match(item).groups()

            return '{xpath}=={value}'.format(xpath=xpath, value=value)
        elif set_attribute_pattern.match(item):
            xpath, attribute, value = set_value_pattern.match(item).groups()

            return '{xpath}/@{attribute}=={value}'.format(xpath=xpath, attribute=attribute, value=value)
        else:
            return item

    @logged()
    def _replace_lebic_from_le_name(self, value):
        """ This is used to convert LEName to LEBIC in the xml modifier string value.

            The modifier string could look like:
            SetNode,//positionChangeFee/payerPartyReference,GetLEBICFromLEName($Param#SenderLE#)
            Or
            //positionChangeFee/payerPartyReference=<<GetLEBICFromLEName>>$Param#SenderLE#
        """
        result = self.parameters.replace_parameter(value)

        lebic_matches = [re.compile('(.*)<<GetLEBICFromLEName>>(.*)$'),
                         re.compile('(.*)GetLEBICFromLEName\((.*)\)$')]

        for lebic_match in lebic_matches:
            if lebic_match.match(result):
                first, second = lebic_match.match(result).groups()

                second = self.community.lebic_from_le_name(second)

                result = first + second

        return result
