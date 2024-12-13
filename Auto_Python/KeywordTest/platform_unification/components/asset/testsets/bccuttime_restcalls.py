if __name__ == '__main__':
    import os
    import sys
    from drivers.nose_driver_script import NoseTestSet
    NoseTestSet(src_file=os.path.join('components', 'asset', 'tests',
                                      'asset_bccuttime_tests.py'),
                class_='BCCutTimeServiceTests',
                story='MCPD-668',
                test_level='Component',
                args=sys.argv)


