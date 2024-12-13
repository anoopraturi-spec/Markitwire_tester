from __future__ import with_statement
from flask import Flask, url_for, render_template, request, redirect, abort
from werkzeug.contrib.cache import SimpleCache

from chat.process.browser import get_algebraic_protocols, Process

import os
from time import time

app = Flask(__name__)

DEBUG = True
PORT = 5000

STATIC = 'static/'

cache = SimpleCache()

@app.route("/")
def index():
    t0 = time()

    protocols = []
    for protocol in get_algebraic_protocols():
        img = os.path.join(STATIC, '%s.gif' % (protocol, ))
        cmap = os.path.join(STATIC, '%s.map' % (protocol, ))

        # XXX this is not threadsafe - ignore for the moment
        if not os.path.exists(cmap) or not os.path.exists(img) :
            p = Process(uri="algebra:%s" % (protocol, ))
            p.draw_hierarchy(file=img, url_fun=lambda path: url_for('view', protocol='.'.join(path)), map_file=cmap)

        with open(cmap, 'r') as file:
            map = file.read()

        protocols.append((protocol, img, map))

    return render_template('index.html', protocols=protocols, sec=time()-t0)


@app.route("/gen/<protocol>", methods=['POST'])
def gen(protocol):
    t0 = time()

    inex = request.form.get('inex', 'include') # make include default action
    project = request.form.get('project', True) == 'on'
    minimise = request.form.get('minimise', True) == 'on'

    try:
        #inex_actions = set(exc.strip() for exc in request.form['actions'].split(',') if exc)
        inex_actions = set(request.form.getlist('actions'))
    except:
        inex_actions = set()

    if project:
        root = protocol.split('.')[0]
        process = Process("algebra:%s" % (root, ), project=True).get_hierarchy()[protocol]
    else:
        process = Process("algebra:%s" % (protocol, ))

    all_actions = process.get_actions()

    if inex == 'include' and inex_actions:
        excludes = all_actions - inex_actions
    else:
        excludes = inex_actions

    excludes = excludes & all_actions

    all_actions = process.get_actions()

    if inex == 'include' and inex_actions:
        excludes = all_actions - inex_actions
    else:
        excludes = inex_actions

    excludes = excludes & all_actions

    if excludes:
        process.exclude(excludes)

    options = []
    if project:
        options.append('pro')

    if minimise:
        options.append('min')
        process.minimise()

    uniq_name = '_'.join(options) + '__' + '_'.join(sorted(all_actions - excludes))

    img = '%s_%s.gif' % (protocol, uniq_name)

    filename = os.path.join(protocol, img)
    process.draw(file=os.path.join(STATIC, filename))

    return render_template('generated.html', protocol=protocol, excludes=excludes,
            imgs=[(filename, img)], sec=time()-t0)


@app.route("/view/<protocol>")
def view(protocol):
    t0 = time()

    actions = cache.get(protocol)

    if actions is None:
        try:
            actions = Process("algebra:%s" % (protocol, )).get_actions()
        except:
            raise
            abort(404)

        cache.set(protocol, actions)

    try:
        imgs = sorted((os.path.join(protocol, file), file) for file in os.listdir(os.path.join(STATIC, protocol)) if file.endswith('.gif'))
    except OSError:
        imgs = []

    return render_template('protocol.html', protocol=protocol, actions=sorted(actions), imgs=imgs, sec=time()-t0)


@app.route("/clear/<protocol>")
def clear(protocol):

    try:
        for file in os.listdir(os.path.join(STATIC, protocol)):
            os.unlink(os.path.join(STATIC, protocol, file))

        cache.delete(protocol)
    except OSError:
        pass

    return redirect(url_for('view', protocol=protocol))


if __name__ == "__main__":
    import sys
    try:
        port = int(sys.argv[1])
    except:
        port = PORT

    app.run(host='0.0.0.0', port=port, debug=DEBUG)

