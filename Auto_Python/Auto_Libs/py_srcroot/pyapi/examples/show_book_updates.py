#! /usr/bin/env python
#
# Repeatedly fetch a users books. When a book is added/removed in admin, the
# change should be propigated to the client and the new books will be printed.
#
# usage: show_book_updates.py <user> [<password>]
#
import sys

from pyapi.util import APITestSession

def main(username, password):
    session = APITestSession()
    session.Login(username, password)
    books = ''
    while True:
        newbooks = session.GetMyBooks()
        if books != newbooks:
            print 'new books: %s' % newbooks
            books = newbooks

    session.Logout()
    session.Disconnect()

if __name__ == "__main__":
    try:
        username = password = sys.argv[1]
        if len(sys.argv) > 2:
            password = sys.argv[2]
    except:
        sys.exit(1)
    main(username, password)
