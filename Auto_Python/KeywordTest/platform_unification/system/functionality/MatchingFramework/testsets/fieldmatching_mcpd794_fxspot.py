if __name__ == '__main__':
    import os
    import sys
    from drivers.nose_driver_script import NoseTestSet
    NoseTestSet(src_file=os.path.join('system', 'functionality', 'MatchingFramework', 'tests',
                                      'matchingframework_fieldmatching_fxspot.py'),
                story='MCPD-794',
                test_level='Functional',
                product='FxSpot',
                args=sys.argv)
