import eserv
eservimpl = eserv.eservimpl

# For profiling
for i in range(1):

    entityId = eservimpl.createEntity("Single Currency Interest Rate Swap")

    # We'd start by showing the template selection view's main page
    pages_snapshot, pagediffs = eservimpl.getPageDiffs(entityId, 'Template Selection', '0', 0)
    page_name = 'Main'
    assert page_name in pagediffs
    controls_snapshots = {}
    controls_snapshots[page_name], controldiffs = eservimpl.getControlDiffs(entityId, 'Template Selection', page_name, '0', 0)

    # Set the currency and tenor
    # Note that here we magically know how to refer to the controls by name, a GUI
    # application wouldn't know that, it would rely on the user recognising the
    # rendered controls
    # The return value is a tuple of hash values, the first refers to the view
    # that would result from applying the specified change to the GUI, the
    # second is the view after PDF has recalculated (may be the same)
    my_view, updated_view, pages = eservimpl.postPageChange(entityId, 'Template Selection', 'Main', 'Currency', 'USD', controls_snapshots[page_name])
    assert pages == pages_snapshot

    # What we'd be interested in now is how to get from 'my_view' to 'updated_view'.
    # Note that the retrieval of that 'diff' is cacheable so that if someone comes
    # along later and performs the same operations, no server round-trip is required
    diff = eservimpl.getSnapshotDiffs(my_view, updated_view)

    # Assuming I've now applied those diffs I'm displaying 'updated_view'. The
    # user now selects a tenor
    my_view, updated_view, pages = eservimpl.postPageChange(entityId, 'Template Selection', 'Main', 'Tenor', '1y', updated_view)
    diff = eservimpl.getSnapshotDiffs(my_view, updated_view)
    assert pages == pages_snapshot

    # I happen to know that having set currency and tenor the entity is valid
    # and I can press 'next'
    eservimpl.nextButton(entityId)

    # The next thing I'd do is magically know that I have to move to a
    # view called 'LFDT'
    pages_snapshot, pagediffs = eservimpl.getPageDiffs(entityId, 'LFDT', '0', 0)

    # Assuming we select the "Main" page first, get a view of that
    page_name = 'Main'
    assert page_name in pagediffs
    controls_snapshot, controldiffs = eservimpl.getControlDiffs(entityId, 'LFDT', page_name, '0', 0)

    # Perform some typical operations you might expect a user to perform
    #
    # Set My party
    updated_view = controls_snapshot
    def setval(page, control, val):
        global updated_view
        my_view, updated_view, pages_view = eservimpl.postPageChange(entityId, 'LFDT', page, control, val, updated_view)
        diffs = eservimpl.getSnapshotDiffs(my_view, updated_view)

        if pages_view != pages_snapshot:
            pages_diffs = eservimpl.getSnapshotDiffs(pages_snapshot, pages_view)

    setval('Main', 'My+Entity+A', 'BIC1')
    setval('Main', 'Counterparty+A', 'BIC6')
    setval('Main', 'Direction+Combo+A', 'Pay')
    setval('Main', 'Notional', '10000000.0')
    setval('Main', 'Fixed+Rate', '3.4')

    # At this point the entity is valid and ready to go, but let's simulate
    # the user doing a bit more messing around
    updated_view, controldiffs = eservimpl.getControlDiffs(entityId, 'LFDT', 'Internal+Data', '0', 0)
    setval('Internal+Data', 'Private+Internal+Trade+ID', 'SCF234')
    setval('Internal+Data', 'Private+Internal+Trade+ID', 'SCF324')

    # Set client clearing deal because it's unusual in that it causes new
    # pages to appear
    v = 'T'
    for j in range(200):
        updated_view, controldiffs = eservimpl.getControlDiffs(entityId, 'LFDT', 'Clearing', '0', 0)
        setval('Clearing', 'Client+Clearing+Deal', v)
        v = {'T': 'F', 'F': 'T'}[v]

eservimpl.print_timing_summary()
