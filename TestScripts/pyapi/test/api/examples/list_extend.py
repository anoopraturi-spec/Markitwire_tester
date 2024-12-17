
from pyapi.util import *

class Example_ListExtend(PyAPITestCase):
    
    def testExample_ListExtend(self):
        self.eulist = ('E', 'F', 'G', 'H')
        self.list = ('A', 'B', 'C', 'D') + self.eulist
        print self.list

        self.eulist2 = ()
        self.list2 = ('A', 'B', 'C', 'D') + self.eulist2
        print self.list2

        self.list3 = ('A',
                      'B',
                      'C')
        print self.list3
        

if __name__ == "__main__":
    main_test()