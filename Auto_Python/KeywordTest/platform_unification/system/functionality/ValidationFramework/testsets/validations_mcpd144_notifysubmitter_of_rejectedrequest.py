if __name__ == '__main__':
    import os
    import sys
    from drivers.nose_driver_script import NoseTestSet
    NoseTestSet(src_file=os.path.join('system', 'functionality', 'ValidationFramework', 'tests',
                                      'notifysubmitter_of_rejectedrequest.py'),
                story='MCPD-144',
                test_level='Functional',
                product='FxOption',
                args=sys.argv)


