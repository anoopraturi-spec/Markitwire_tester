if __name__ == '__main__':
    import os
    import sys
    from drivers.nose_driver_script import NoseTestSet
    NoseTestSet(src_file=os.path.join('system', 'functionality', 'ValidationFramework', 'tests',
                                      'fxdigitaloption_field_format_type.py'),
                story='MCPD-551',
                product='FxDigitalOption',
                args=sys.argv)
