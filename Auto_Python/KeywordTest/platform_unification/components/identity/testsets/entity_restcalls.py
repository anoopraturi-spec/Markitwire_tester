if __name__ == '__main__':
    import os
    import sys
    from drivers.nose_driver_script import NoseTestSet
    NoseTestSet(src_file=os.path.join('components', 'identity', 'tests',
                                      'identity_entity_tests.py'),
                class_='EntityServiceTests',
                story='MCPD-541',
                test_level='Component',
                args=sys.argv)


