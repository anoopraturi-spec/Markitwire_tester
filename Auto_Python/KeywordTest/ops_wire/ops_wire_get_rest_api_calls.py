import requests
import hashlib

username = 'TST154bankAowsuadmin1'
password = hashlib.sha1(username).hexdigest()
password = password.upper()
data = {
    'userName': 'TST154bankAowsuadmin1',
    'osdClientBrowser': 'X',
    'osdClientBrowserVersion': 'X',
    'userAuthData': password
}

headers = {'content-type': 'application/json'}
response = requests.post('http://opswire-test2.mserv.local:8080/opswire-server/login/signin',
                         data=data,
                         headers=headers)

resp_parent = requests.get('http://opswire-test2.mserv.local:8080/opswire-server/api-docs')

with open('ops_wire_rest_api_calls.py', 'wt') as f:
    f.write('from core import base_rest_api\n\n')
    f.write('class OpsWireRestAPICalls(base_rest_api.BaseRestAPI):\n')

    for a in [a['path'] for a in resp_parent.json()['apis']]:
        response = requests.get('http://opswire-test2.mserv.local:8080/opswire-server/api-docs' + a)
        for a in response.json()['apis']:
            assert len(a['operations']) == 1
            method = a['operations'][0]['method'].lower()
            summary = a['operations'][0]['summary'].lower()
            path = a['path']
            rest_path = '/opswire-server{p}'.format(p=path)
            fn = '_{m}{p}'.format(m=method, p=path)
            fn = fn.replace('/', '_').replace('{', '_').replace('}', '_').replace('__', '_').rstrip('_').lower()
            if '{groupID}' in path:
                f.write("    def {fn}(self, group_id, **kwargs):\n".format(fn=fn))
            else:
                f.write("    def {fn}(self, **kwargs):\n".format(fn=fn))
            f.write('        """ {s}. """\n'.format(s=summary))
            if '{groupID}' in path:
                f.write("        return self.{m}('{p}'.format(groupID=group_id), **kwargs)\n\n".format(m=method,
                                                                                                       p=rest_path))
            else:
                f.write("        return self.{m}('{p}', **kwargs)\n\n".format(m=method, p=rest_path))

