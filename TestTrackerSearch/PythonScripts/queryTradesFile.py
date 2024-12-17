import time

class Collection(list):
    def get(self, attr):
        """Return a collection of same-named attributes from our items. """
        return Collection([getattr(x, attr) for x in self if hasattr(x, attr)])
    def call(self, attr, *args, **kwds):
        """Return the result of calling 'attr' for each of our elements."""
        attrs = self.get(attr)
        return Collection([x(*args, **kwds) for x in attrs if callable(x)])

class GenericObject(object):
    def __init__(self, lock = False):
        self.lock = lock
    
    def add_property(self, name, value):
        # create local fget and fset functions
        # You can write this instead of lambdas
        # def fget(self):
        #    return self._get_property(name)
        
        # def fset(self, value):
        #    self._set_property(name, value)
        
        fget = lambda self: self._get_property(name)
        fset = lambda self, value: self._set_property(name, value)
    
        setattr(self.__class__, name, property(fget, fset))
        setattr(self, '_' + name, value)                   
    
    
    def _set_property(self, name, value):
        if not self.lock:                    # locked?
            setattr(self, '_' + name, value) 
        else:
            print('Cannot change "{0}": properties are locked'.format(name))
    
    def _get_property(self, name):
        return getattr(self, '_' + name)        
   

def buildTradesList(path):
    f = open(path, "r")  
    tradesList = [] 

    header = f.readline().strip("\n").split(",")
        
    lines = [x.strip("\n") for x in f.readlines()]
    for i in range(len(lines)):
        dataList = lines[i].split(",")
        tradeRow = GenericObject()
        for j in range(len(dataList)):            
            tradeRow.add_property(header[j], dataList[j])        
        tradesList.append(tradeRow)
    
    f.close()
#    for tradeRow in tradesList:
#        print tradeRow.__dict__   
       
    return tradesList

def convert_value_to_int(valueIn):    
    if len(valueIn) == 0:
        return 0
    try:
        t = time.strptime(valueIn, '%d %b %Y')
        valueReturn = int("{0}{1}{2}".format(t.tm_year, t.tm_mon if t.tm_mon >=10 else '0' + str(t.tm_mon), t.tm_mday if t.tm_mday >=10 else '0' + str(t.tm_mday)))
    except (ValueError, TypeError) as e:
        valueReturn = int(valueIn)
    return valueReturn
    
def queryTradeDateFields(tradesList, queryItem):
    returnList = []
    
    conditionList = ['is','is in the range', 'yesterday', 'today', 'current week', 'previous week', 'current month', 'previous month']
    conditionList.append(['greater than', 'greater or equal to', 'less than', 'less or equal to'])
    conditionList.append(['is set', 'is not set', 'is equal to'])
    conditionList.append(['is in the list', 'is internal ID', 'is Allocation ID', 'is Novation ID', 'is Prime Broker ID', 'is Block Cancel ID', 'is Strategy ID', 'is BreakOut ID'])
    
    queryList = queryItem.split("|")
    #print "queryList ", queryList
    if len(queryList) >= 1:
        searchCriteria = "_" + queryList[0]        
    
    if queryList[1] == "is":
        returnList = [x for x in tradesList if x.__dict__[searchCriteria]==queryList[2]]
    elif queryList[1] == "is in the range":        
        b = convert_value_to_int(queryList[2])
        c = convert_value_to_int(queryList[3])
        returnList = [x for x in tradesList if convert_value_to_int(x.__dict__[searchCriteria]) >= b and convert_value_to_int(x.__dict__[searchCriteria]) <= c]
        if queryList[0] == "Trade ID":
            returnList = [x for x in tradesList if x.__dict__["_Contract State"]!=""]
        #print "return List111 ", returnList
    elif queryList[1] == "is in the list":        
        returnList = [x for x in tradesList if x.__dict__[searchCriteria] in queryList[2]]
        if queryList[0] == "Trade ID":
            returnList = [x for x in tradesList if x.__dict__["_Contract State"]!=""]
        #print "return List111 ", returnList
    elif queryList[1] == "is Novation ID":               
        returnList = [x for x in tradesList if x.__dict__["_Novation ID"] == queryList[2]]
    elif queryList[1] == "is Allocation ID":               
        returnList = [x for x in tradesList if x.__dict__["_Allocation ID"] == queryList[2]]
    else:
        returnList = [x for x in tradesList if x.__dict__[searchCriteria]=='|'.join(queryList[1:])]      
            
    return returnList

def queryTradeList(tradesList, queryString):    
    returnList = tradesList
    for queryItem in queryString.split("~"):
        returnList = queryTradeDateFields(returnList, queryItem)
    missingTradeList = [x for x in tradesList if x not in returnList]
    return {"found" : returnList, "not found" : missingTradeList}
   
def main(): 
    filePath = r"N:\TradesData.csv"
    tradesList = buildTradesList(filePath)
    queryString = "Activity Date|is in the range|14 Nov 2012|16 Nov 2012~Draft Flag|False (Exclude drafts)"
    resultDict = queryTradeList(tradesList, queryString)
    
    print "Found"    
    for tradeRow in resultDict["found"]:
        print tradeRow.__dict__
    print "Not Found"    
    for tradeRow in resultDict["not found"]:
        print tradeRow.__dict__

    print len(resultDict["found"])
    print len(resultDict["not found"])
    #tradesCollection = Collection(resultList)
    #print tradesCollection.get("_Trade ID")
    
if __name__ == '__main__':
    main()