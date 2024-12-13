from pyapi.http_session import HTTPSession

import sys

host, username = sys.argv[1:]
password = username

session = HTTPSession(host)
session.Login(username, password)
print session.GetActiveDealInfo()
