if __name__ == '__main__':
    import os
    import sys
    from drivers.nose_driver_script import NoseTestSet
    NoseTestSet(src_file=os.path.join('system', 'functionality', 'ValidationFramework', 'tests',
                                      'fxDigitaloption_field_format_type_xmlvalidations.py'),
                story='MCPD-551',
                product='FxDigitalOption',
                args=sys.argv)
