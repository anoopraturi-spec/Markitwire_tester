import unittest
import core.process_step
import core.parameters


class ProcessSheetTest(unittest.TestCase):
    def setUp(self):
        self.parameters = core.parameters.Parameters()

    def test_parameter(self):
        self.parameters.add_parameter('DealId', '123456')

        process_step = core.process_step.ProcessStep('Action\tbResult\tPickUp\tDealId^$param#DealId#',
                                                     self.parameters)

        args = process_step.build_arguments(process_step.params)

        self.assertEqual(args['DealId'], '123456')

    def test_parameter_different_case(self):
        self.parameters.add_parameter('DealId', '123456')

        process_step = core.process_step.ProcessStep('Action\tbResult\tPickUp\tDealId^$param#dealid#',
                                                     self.parameters)

        args = process_step.build_arguments(process_step.params)

        self.assertEqual(args['DealId'], '123456')

    def test_same_parameter_twice(self):
        self.parameters.add_parameter('DealId', '123456')

        step = 'Action\tbResult\tPickUp\tDealId^aaa$param#DealId#aaa$param#DealId#aaa'

        process_step = core.process_step.ProcessStep(step, self.parameters)

        args = process_step.build_arguments(process_step.params)

        self.assertEqual(args['DealId'], 'aaa123456aaa123456aaa')

    def test_two_different_parameters(self):
        self.parameters.add_parameter('DealId', '123456')
        self.parameters.add_parameter('Another', '9Z9Z9Z')

        step = 'Action\tbResult\tPickUp\tDealId^aaa$param#DealId#aaa$param#Another#aaa$param#DealId#aaa'

        process_step = core.process_step.ProcessStep(step, self.parameters)

        args = process_step.build_arguments(process_step.params)

        self.assertEqual(args['DealId'], 'aaa123456aaa9Z9Z9Zaaa123456aaa')

if __name__ == '__main__':
    unittest.main()