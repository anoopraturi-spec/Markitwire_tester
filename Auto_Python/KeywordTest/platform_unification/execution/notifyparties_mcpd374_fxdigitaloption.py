if __name__ == '__main__':
    import os
    import sys
    from platform_unification.execution.execute import ExecuteNoseTestSet
    ExecuteNoseTestSet(src_file=os.path.join('system', 'functionality', 'BilateralMatchingNewTrade', 'tests',
                                             'notify_parties.py'),
                       class_='NotifyParties',
                       story='MCPD-374',
                       test_level='Functional',
                       product='FxDigitalOption',
                       args=sys.argv)


