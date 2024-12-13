from notification import *

if __name__ == "__main__":
    n = Notification(None, {"dealId": 1})

    assert(n == {"dealId": 1})

    assert(
        Notification(
            None,
            {'newStateStr': 'AllocationsCountUpdate',
             'dealId': 123}) ==
        {'dealId': 123,
         'newStateStr': {'AllAllocationsCleared', 'AllocationsCountUpdate'}})
