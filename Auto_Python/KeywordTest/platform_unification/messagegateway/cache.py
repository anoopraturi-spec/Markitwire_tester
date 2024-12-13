from time import time, sleep
from threading import RLock


class CacheEntry(object):
    def __init__(self, string, ttl=60):
        self.string = string
        self.expires_at = time() + ttl
        self._expired = False

    def expired(self):
        if self._expired is False:
            return (self.expires_at < time())
        else:
            return self._expired


class Cache(object):
    def __init__(self):
        self.entries = {}
        self.lock = RLock()

    def add_entry(self, key, string, ttl=60):
        with self.lock:
            self.clean_cache()
            self.entries[key] = CacheEntry(string, ttl)

    def read_entry(self, key):
        if not key:
            return None
        with self.lock:
            self.clean_cache()
            try:
                entry = self.entries[key].string
                self.remove_entry(key)
                return entry
            except KeyError as e:
                assert key in e.message
                return None

    def clean_cache(self):
        with self.lock:
            tmp = dict(self.entries)
            for key, value in self.entries.iteritems():
                if value.expired():
                    self.remove_entry(key, tmp)
            self.entries = tmp

    def remove_entry(self, key, d=None):
        if d is None:
            d = self.entries
        with self.lock:
            del d[key]


def test_cache():
    test_cache = Cache()
    test_cache.add_entry('A1', 'A1A1A1A1')
    test_cache.add_entry('B1', 'B1B1B1B1')
    test_cache.add_entry('C1', 'C1C1C1C1', 2)
    test_cache.add_entry('D1', 'D1D1D1D1', 100)
    print test_cache.read_entry('A1')
    print test_cache.read_entry('C1')
    sleep(10)
    print test_cache.read_entry('A1')
    try:
        print test_cache.read_entry('C1')
    except KeyError as e:
        if 'C1' in e.message:
            pass
        else:
            raise e
    print test_cache.read_entry('B1')
    print test_cache.read_entry('D1')
    sleep(15)
    try:
        print test_cache.read_entry('B1')
    except KeyError as e:
        if 'B1' in e.message:
            pass
        else:
            raise e


if __name__ == '__main__':
    test_cache()
