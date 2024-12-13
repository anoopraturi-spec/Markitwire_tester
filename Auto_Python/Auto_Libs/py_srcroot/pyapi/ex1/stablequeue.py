from collections import OrderedDict
from threading import Condition
from bisect import bisect_right


class StableQueue(object):
    """A stable queue allows iteration by multiple threads at the same
    time whilst the collection is being modified. New items may be
    pushed onto the end. Existing items may be removed from
    anywhere. Iterators into the collection will not miss any
    items."""

    def __init__(self):
        self.q = OrderedDict()
        self.count = 0
        self.condition = Condition()

    def push(self, v):
        with self:
            self.count = self.count + 1
            self.q[self.count] = v
            self.condition.notify()

    def wait(self):
        with self:
            self.condition.wait()

    def clear(self):
        print "Clearing q"
        with self:
            self.q.clear()

    def __enter__(self):
        self.condition.__enter__()

    def __exit__(self, exc_type, exc_value, traceback):
        self.condition.__exit__(exc_type, exc_value, traceback)

    def __len__(self):
        with self:
            return len(self.q)

    def __delitem__(self, i):
        with self:
            del self.q[i]

    def __getitem__(self, i):
        with self:
            return self.q[i]

    def __str__(self):
        with self:
            return str(self.q.values())

    def iterate(self):
        """This is a generator rather than an iterator. It does not
        raise StopIteration when reaching the end of the
        queue. Instead it returns None."""
        i = 0
        while True:
            #
            # Don't want to yield while holding the lock so save flag
            # of result.
            #
            atEnd = True
            with self:
                #
                # Find the next key after our existing index.
                #
                keys = self.q.keys()
                next = bisect_right(keys, i)
                #
                # next now points to one after i in the keys list.
                #
                if next < len(keys):
                    i = keys[next]
                    atEnd = False
            #
            # If next is off the end of the array so we don't have
            # a next item. Return None rather than raise
            # StopIteration. This allows the caller to do
            # something to push more items onto the queue.
            #
            yield None if atEnd else i

    def blocking_iterate(self, timeout=None):
        """Blocking iteration waits if there's no more data."""
        for i in self.iterate():
            if i is None:
                self.wait(self.timeout)
                continue
            yield i

    def __iter__(self):
        """Conventional iteration terminates with StopIteration. Also
        holds the lock for the duration of the iteration."""
        with self:
            for i in self.iterate():
                if i is None:
                    raise StopIteration()
                yield self[i]
