if __name__ == '__main__':
    import os
    import sys
    from drivers.nose_driver_script import NoseTestSet
    NoseTestSet(src_file=os.path.join('system', 'functionality', 'BilateralMatchingNewTrade', 'tests',
                                      'message_submission.py'),
                class_='MessagingSubmission',
                story='MCPD-378',
                test_level='Functional',
                product='FxNonDeliverableBarrierOption',
                args=sys.argv)


