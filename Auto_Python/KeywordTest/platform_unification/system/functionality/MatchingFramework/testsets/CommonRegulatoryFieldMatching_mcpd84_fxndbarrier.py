if __name__ == '__main__':
    import os
    import sys
    from drivers.nose_driver_script import NoseTestSet
    NoseTestSet(src_file=os.path.join('system', 'functionality', 'MatchingFramework', 'tests',
                                      'matchingframework_CommonRegulatoryFieldMatching.py'),
                class_='CommonRegulatoryFieldMatching',
                story='MCPD-84',
                test_level='Functional',
                product='FxNonDeliverableBarrierOption',
                args=sys.argv)
