entity = LoadEntity('Equity Share Option;1')
entity['Equity Name'] = 'DOW CHEMICAL ORD'
entity['Equity RIC'] = 'DOW.N'
entity['Equity Exchange'] = 'NYS'
entity['Docs Type'] = 'Americas Master'
entity['Currency'] = 'USD'
entity.nextButton()

# Run unit tests
run_tests = False
if run_tests:
    import unittest
    from pyscal.test.products.equities import layout

    suite = unittest.TestLoader().loadTestsFromModule(layout)
    print 'Running tests..'
    unittest.TextTestRunner(verbosity=2).run(suite)
