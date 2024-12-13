if __name__ == '__main__':
    import os
    import sys
    from drivers.nose_driver_script import NoseTestSet
    NoseTestSet(src_file=os.path.join('system', 'functionality', 'BilateralMatchingNewTrade', 'tests',
                                      'error_transitions.py'),
                class_='ErrorTransitions',
                story='MCPD-650',
                test_level='Functional',
                product='FxNonDeliverableForward',
                args=sys.argv)


