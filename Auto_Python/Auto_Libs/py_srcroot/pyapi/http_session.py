import os, time, re
import base64, urllib2, cookielib
from xml.etree import cElementTree as etree
from collections import deque

import poster # requiored to handle multipart posts
from pyapi.session import APIError, APISessionAbstract
from codegen import apipatterns

def xmlize(obj):
    return obj.toxml('UTF-8') if hasattr(obj, 'toxml') else obj

class TntClientGenerator(object):

    def userGet0(self, f):
        return lambda self: self._get(f[0], None)

    def userGet1(self, f):
        return lambda self, arg: self._get(f[0], None, **{f[3]: xmlize(arg)})

    def dealGet(self, f):
        return lambda self, dvh: self._get(f[0], dvh)

    def dealUpdate(self, f):
        return lambda self, dvh, arg: self._post(f[0], dvh, **{f[5]: xmlize(arg)})

    def dealXML_v_h(self, f):
        return lambda self, version, dvh: self._get(f[0], dvh, version=version)

    def dealXML_h_v(self, f):
        return lambda self, dvh, version: self._get(f[0], dvh, version=version)

    def actionN(self, n):
        return lambda f: lambda self, dvh, *args: self._post(f[0], dvh, **dict(zip(f[5:4 + 2 * n: 2], map(xmlize, args))))

    def submitN(self, n):
        return lambda f: lambda self, *args: self._post(f[0], None, **dict(zip(f[3:2 + 2 * n: 2], map(xmlize, args))))


def HTTPSessionWrap(cls):
    headers = [os.path.join(os.getenv('SW_UNIT_TEST_SRCROOT'), header_file)
                    for header_file in ['sw_api_inc/sw_api.h', 'sw_api/api_private.h']]
    for f, t in apipatterns.generate(headers, TntClientGenerator()):
        name = f[0][3:]
        func = t(f)
        func.__name__ = name
        setattr(cls, name, func)

    return cls


@HTTPSessionWrap
class HTTPSession(APISessionAbstract):

    class no303redirect(urllib2.HTTPRedirectHandler):

        def http_error_303(self, req, fp, code, msg, hdrs):
            raise urllib2.HTTPError(req.get_full_url(), code, msg, hdrs, fp)

    dvh_re = re.compile(r'/([A-Z0-9]{64})/')
    url_re = re.compile(r'((?P<schema>https?)://)?(?P<host>[\.\w\d-]+)(:(?P<port>[\d]+))?/?')

    def __init__(self, host=os.getenv('SW_PYAPI_HTTP'), verbose=False):
        self.notifications = deque()

        self.cj = cookielib.CookieJar()
        handlers = [poster.streaminghttp.StreamingHTTPHandler,
                    urllib2.HTTPCookieProcessor(self.cj),
                    HTTPSession.no303redirect,
                   ]

        self._opener = urllib2.build_opener(*handlers)

        url_dict = self.url_re.match(host).groupdict()

        self.schema = url_dict['schema'] or 'http'
        self.host = url_dict['host']
        self.port = int(url_dict['port'])

        self.baseurl = "{}://{}:{}/".format(self.schema, self.host, self.port)

        self.singleSided = False

        self.verbose = verbose


    def popNotifications(self, maxtime, timeout, justOne=False):
        if len(self.notifications) == 0 and maxtime is not None:
            self.Poll(maxtime, timeout)

        while self.notifications:
            yield self.notifications.popleft()

    def Login(self, username, password):
        self.cj.clear()
        self._auth = base64.encodestring('{}:{}'.format(username, password))[:-1]
        self._opener.addheaders = [('Authorization', 'Basic {}'.format(self._auth))]

        self.post_login(username)

    def Logout(self):
        pass

    def Disconnect(self):
        pass

    def DealGetDealState(self, dvh):
        deal_xml = self.DealGetXML(dvh, swig_pyapi.SW_DEAL_STATE_INFO_1_0, swig_pyapi.SWX_DealStateInfo)
        tree = etree.fromstring(deal_xml).find('Deal')
        return int(tree.find('DealState').text)

    def DealGetIDVersionsAndSide(self, dvh):
        deal_xml = self.DealGetXML(dvh, swig_pyapi.SW_DEAL_STATE_INFO_1_0, swig_pyapi.SWX_DealStateInfo)
        tree = etree.fromstring(deal_xml).find('Deal')

        trade_id = int(tree.find('tradeId').text)
        major_ver = int(tree.find('swTradeVersionId').text)
        private_ver = int(tree.find('swPrivateDataVersionId').text)
        return trade_id, major_ver, private_ver, -1 # XXX side is dummy

    def DealGetVersionHandle(self, trade_id, major_ver, private_ver, _):
        url = 'SW_{}/{}/{}/'.format(trade_id, major_ver, private_ver)
        return self._get(url, None)

    def _dvh_from_resp(self, resp):
        newurl = resp.headers.getheaders('location')[0]
        resp.read()
        return self.dvh_re.findall(newurl)[0]

    def _get(self, func_name, dvh, **kwargs):
        meth = func_name[3:].lower()
        dvh_url = dvh + '/' if dvh else ''

        if self.verbose:
            print self.userId, '>>>', self.baseurl + dvh_url + meth, kwargs.keys()
        datagen, headers = poster.encode.multipart_encode(kwargs)
        request = urllib2.Request(self.baseurl + dvh_url + meth, datagen, headers)

        try:
            resp = self._opener.open(request)
        except urllib2.HTTPError, ex:
            if ex.code == 303:
                return self._dvh_from_resp(ex)

            if ex.code == 400:
                tree = etree.fromstring(ex.read())
                ex.close()

                code = int(tree.find('code').text)
                specifics = tree.find('specifics').text

                raise APIError(meth, kwargs.values(), code, None, specifics)

            raise

        if resp.code == 201: # created
            return self._dvh_from_resp(resp)

        return resp.read()

    _post = _get

    def Poll(self, maxtime, timeout):
        notify_xml = self._opener.open(self.baseurl + 'notify').read()
        tree = etree.fromstring(notify_xml)

        def safe_int(obj):
            try:
                return int(obj)
            except:
                return obj

        ns = [dict((e.tag, safe_int(e.text)) for e in n.getchildren())
                    for n in tree.findall("DealNotifyData")]
        if ns:
            self.notifications.extend(ns)
            if self.verbose:
                print self.userId, "got notifications:", ns
        else:
            # waiting after request is dumb,
            # maybe need to HEAD first?
            time.sleep(maxtime * .001)

