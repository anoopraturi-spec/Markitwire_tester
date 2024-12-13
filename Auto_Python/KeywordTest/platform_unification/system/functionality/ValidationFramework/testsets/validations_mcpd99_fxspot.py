if __name__ == '__main__':
    import os
    import sys
    from drivers.nose_driver_script import NoseTestSet
    NoseTestSet(src_file=os.path.join('system', 'functionality', 'ValidationFramework', 'tests',
                                      'fxspot_validation.py'),
                story='MCPD-99',
                test_level='Functional',
                product='FxSpot',
                args=sys.argv)


