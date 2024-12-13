if __name__ == '__main__':
    import os
    import sys
    from drivers.nose_driver_script import NoseTestSet
    NoseTestSet(src_file=os.path.join('system', 'smoke', 'tests',
                                      'smoke_tests.py'),
                test_level='Smoke',
                args=sys.argv)
