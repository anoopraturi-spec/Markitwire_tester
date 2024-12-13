from stablequeue import StableQueue
import unittest
from test_common import TestProgramEx

class TestStableQueue(unittest.TestCase):

    def setUp(self):
        self.q = StableQueue()
        self.counter = 0

    def push(self):
        self.counter = self.counter + 10
        self.q.push(self.counter)

    def testOperations(self):
        """It's easier to string these operations together into a
        single test."""

        self.assertEqual(len(self.q), 0)

        self.push()
        self.push()
        self.push()

        self.assertEqual(len(self.q), 3)

        #
        # Queue should have the following values in it. This tests
        # that the pushes worked and the the standard __iter__ works.
        #
        self.assertEqual([i for i in self.q], [10, 20, 30])
        #
        # Test that generator style iterator works.
        #
        g = self.q.iterate()
        i = g.next()
        self.assertEqual((i, self.q[i]), (1, 10))
        i = g.next()
        self.assertEqual((i, self.q[i]), (2, 20))
        i = g.next()
        self.assertEqual((i, self.q[i]), (3, 30))
        #
        # We should get None if there are no more items.
        #
        i = g.next()
        self.assertEqual(i, None)
        #
        # Even if we do this twice.
        #
        i = g.next()
        self.assertEqual(i, None)
        #
        # But if we push again we should get another item.
        #
        self.push()
        i = g.next()
        self.assertEqual((i, self.q[i]), (4, 40))
        #
        # But now we're at the end again.
        #
        i = g.next()
        self.assertEqual(i, None)

    def testDeleteCurrent(self):
        """Test deleting the current iterator item."""
        self.push()
        self.push()
        self.push()

        g = self.q.iterate()
        i = g.next()

        self.assertEqual(i, 1)
        #
        #  We should be able to delete the current item and continue
        #  iteration.
        #
        del self.q[i]
        self.assertEqual(len(self.q), 2)
        i = g.next()
        self.assertEqual((i, self.q[i]), (2, 20))
        #
        # But if we try to delete the same item twice it's an error.
        #
        del self.q[i]
        with self.assertRaises(KeyError):
            del self.q[i]
        #
        # Delete all the items just to show the queue is now empty.
        #
        del self.q[3]
        self.assertEqual(len(self.q), 0)

    def testDeleteFromBehind(self):
        """Test deleting an item from behind the current iterator
        item."""
        self.push()
        self.push()
        self.push()

        g = self.q.iterate()
        i = g.next()
        i = g.next()
        self.assertEqual(i, 2)
        del self.q[1]
        #
        # Should still be able to go to next.
        #
        i = g.next()
        self.assertEqual((i, self.q[i]), (3, 30))

    def testDeleteFromInFront(self):
        """Test deleting an item from in front of the current iterator
        item."""
        self.push()
        self.push()
        self.push()

        g = self.q.iterate()
        i = g.next()
        self.assertEqual(i, 1)
        #
        # We know there are three items on the queue so we can delete
        # from in front of i.
        #
        del self.q[2]
        #
        # The next position should be 3.
        #
        i = g.next()
        self.assertEqual((i, self.q[i]), (3, 30))

        return 0


if __name__ == '__main__':
    TestProgramEx()
