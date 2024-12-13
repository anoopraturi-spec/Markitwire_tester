entity = LoadEntity('Equity Share Variance Option;1')
entity['Equity Name'] = 'ADDAX PETROLEUM CORPORATION ORD'
entity['Equity RIC'] = 'AXC.L'
entity['Equity Exchange'] = 'LSE'
entity['Docs Type'] = 'European Master'
entity['Currency'] = 'GBP'
entity.nextButton()

# Run unit tests
run_tests = False
if run_tests:
    import unittest
    from pyscal.test.products.equities import layout

    suite = unittest.TestLoader().loadTestsFromModule(layout)
    print 'Running tests..'
    unittest.TextTestRunner(verbosity=2).run(suite)
