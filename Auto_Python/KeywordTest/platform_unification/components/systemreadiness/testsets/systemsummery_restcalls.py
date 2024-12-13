if __name__ == '__main__':
    import os
    import sys
    from drivers.nose_driver_script import NoseTestSet
    NoseTestSet(src_file=os.path.join('components', 'systemreadiness', 'tests',
                                      'systemreadiness_systemsummery_tests.py'),
                class_='SystemReadiness_SystemSummeryServiceTests',
                story='MCPD-537',
                test_level='Component',
                args=sys.argv)


