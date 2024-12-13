if __name__ == '__main__':
    import os
    import sys
    from drivers.nose_driver_script import NoseTestSet
    NoseTestSet(src_file=os.path.join('system', 'functionality', 'BilateralMatchingNewTrade', 'tests',
                                      'state_transition.py'),
                class_='ProcessStateTransition',
                story='MCPD-373',
                test_level='Functional',
                product='FxNonDeliverableBarrierOption',
                args=sys.argv)
