if __name__ == '__main__':
    import os
    import sys
    from drivers.nose_driver_script import NoseTestSet
    NoseTestSet(src_file=os.path.join('system', 'functionality', 'BilateralPostTradeEventSubmission', 'test',
                                      'fx_amendments.py'),
                story='MCPD-559',
                test_level='Functional',
                product='FxNonDeliverableBarrierOption',
                args=sys.argv)