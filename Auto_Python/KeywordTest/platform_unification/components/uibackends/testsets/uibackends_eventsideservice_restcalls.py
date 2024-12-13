if __name__ == '__main__':
    import os
    import sys
    from drivers.nose_driver_script import NoseTestSet
    NoseTestSet(src_file=os.path.join('components', 'uibackends', 'tests',
                                      'uibackends_eventsideservice_tests.py'),
                class_='EventSideServiceTests',
                story='MCPC-147',
                test_level='Component',
                args=sys.argv)


