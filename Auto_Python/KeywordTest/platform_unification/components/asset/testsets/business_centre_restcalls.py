if __name__ == '__main__':
    import os
    import sys
    from drivers.nose_driver_script import NoseTestSet
    NoseTestSet(src_file=os.path.join('components', 'asset', 'tests',
                                      'asset_business_center_tests.py'),
                class_='BusinessCenterServiceTests',
                story='MCPD-542',
                test_level='Component',
                args=sys.argv)


