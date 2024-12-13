import xmlrpclib

s = xmlrpclib.ServerProxy('http://localhost:16999')
print 'Creating example...',
entityId = s.createEntity('Example')
print ' entity id = %s' % entityId

def updateDict(target, delta):
    print 'delta = ' + str(delta)
    for id, d in delta:
        if id not in target:
            target[id] = d
        else:
            target[id].update(d)

print 'Getting pages...',
pages = {}
ssid, delta = s.getPageDiffs(entityId, 'LFDT', '0', 0)
updateDict(pages, delta)

# Find the id of the page with the label 'Main'
for k, v in pages.iteritems():
    if v['label'] == 'Page A':
        mainPageId = k

print 'Getting controls for page "Page A"',
controls = {}
diffs = s.getControlDiffs(entityId, 'LFDT', mainPageId, '0', 0)
ssid, delta = diffs
updateDict(controls, delta)
for k, v in controls.iteritems():
    print k
    for k, v in v.iteritems():
        print '\t%s: %s' % (k, v)
