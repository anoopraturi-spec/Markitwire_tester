if __name__ == '__main__':
    import os
    import sys
    from drivers.nose_driver_script import NoseTestSet
    NoseTestSet(src_file=os.path.join('components', 'cds', 'tests',
                                      'cds_red_northamerican_loan_tests.py'),
                class_='CDS_NorthAmericanLoan_ServiceTests',
                story='MCPD-63',
                test_level='Component',
                args=sys.argv)


