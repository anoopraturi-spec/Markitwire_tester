"""A really simple future abstraction."""

from threading import Condition


class Future(object):
    def __init__(self):
        self.cv = Condition()
        self.value = None

    def set(self, x):
        with self.cv:
            self.value = x
            self.cv.notifyAll()

    def get(self, timeout=None):
        with self.cv:
            if self.value is None:
                self.cv.wait(timeout)
            return self.value

    def __call__(self, x=None, timeout=None):
        if x is None:
            return self.get(timeout)
        self.set(x)

    def __str__(self):
        return str(get())
