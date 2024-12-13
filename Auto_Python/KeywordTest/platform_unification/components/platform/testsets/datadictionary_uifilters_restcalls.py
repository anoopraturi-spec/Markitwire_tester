if __name__ == '__main__':
    import os
    import sys
    from drivers.nose_driver_script import NoseTestSet
    NoseTestSet(src_file=os.path.join('components', 'platform', 'tests',
                                      'platform_datadictionary_uifilters_tests.py'),
                class_='DataDictionary_UIFiltersServiceTests',
                story='MCPD-660',
                test_level='Component',
                args=sys.argv)


