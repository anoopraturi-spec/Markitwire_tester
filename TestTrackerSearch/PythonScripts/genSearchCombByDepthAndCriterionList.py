import csv
import re
import itertools
import random
from optparse import OptionParser
from collections import defaultdict
from queryTradesFile import buildTradesList, queryTradeList, Collection

def buildTradesDataDict(csvPath): 
    csvPath = r'%s' % csvPath  
    f = open(csvPath, "r")
    
    tradesDict = defaultdict(set) 

    header = f.readline().strip("\n").rstrip(",").split(",")
           
    lines = [x.strip("\n").rstrip(",") for x in f.readlines()]    
    for i in range(len(lines)):
        dataList = lines[i].split(",")        
        for j in range(len(dataList)):            
            tradesDict[header[j]].add(dataList[j])
    
    for x in tradesDict["Novation ID"]:
        tradesDict["Trade ID"].add(x)
    f.close()
       
    return tradesDict

def GenerateMWCriterionByCondAndValue(tradeDict, criterionString, depth):
    criterionList = addAllValidValuesToList(tradeDict, criterionString.split(":"))
    combinationList = []
    # in case we don't have any results for supplied depth we decrease depth by one
    while depth > 0:
        combinationList = list(addAdvancedCombinationsToCriterionList(criterionList, 0, "", depth))
        if combinationList:
            break
        depth-=1
    combinationList = list(addAdvancedCombinationsToCriterionList(criterionList, 0, "", depth))
    combinationList = removeBusinessDuplicateCriteria(combinationList)
    
    criterionList = []    
    
    #join all tuples in one string and add it to the list
    if combinationList != [()]:
        print "L1: %s" % combinationList
        for i in combinationList:        
            criterionList.append("".join(i))          

        # strip the trailing "~"
        criterionList = [c.strip("~") for c in criterionList]    
    print "L: %s" % criterionList
    return criterionList

def addAllValidValuesToList(tradesDict, listOfCriterion):
    emptyListCond = ["is set", "is not set", "yesterday", "today", "current week", "previous week"]    
    criterionList = []
    for i in range(len(listOfCriterion)):        
        splitCriteriaList = listOfCriterion[i].split("|")
        if len(splitCriteriaList) > 1: 
            sCriteria = splitCriteriaList[len(splitCriteriaList) - 1]
            if sCriteria in emptyListCond:
                sInCriteria = listOfCriterion[i] + "~"
                criterionList.append(sInCriteria)
            else:
                
                listOfValues = buildListOfValues(tradesDict, splitCriteriaList[0], sCriteria)                    
            
                if listOfValues:
                    for sValue in listOfValues:
                        sInCriteria = listOfCriterion[i] + "|" + sValue + "~"       
                        criterionList.append(sInCriteria)
        else:
            # we don't have search condition for this search criteria
            listOfValues = buildListOfValues(tradesDict, listOfCriterion[i], "")
            if listOfValues:                                       
                # yes, so add different combinations    
                for sValue in listOfValues:
                        sInCriteria = listOfCriterion[i] + "|" + sValue + "~"       
                        criterionList.append(sInCriteria)
    return  criterionList

def addAdvancedCombinationsToCriterionList(criterionList, startIdx, parentCriteria, depth):           
    return itertools.combinations(criterionList, depth)                    

def removeBusinessDuplicateCriteria(combinationList): 
    # removes criteria like "Trade ID|is in the range|A|B~Trade ID|is in the range|B|C"
    resultList = []          
    for c in combinationList:
        isPresent = False
        if len(c) > 1:
            for i in range(len(c)):
                firstCiteria = c[i].split("|")[0]                              
                for j in range(i + 1, len(c)):
                    nextCriteria = c[j].split("|")[0]                    
                    if firstCiteria == nextCriteria:
                        isPresent = True
        if not isPresent:
            resultList.append(c)
    return resultList
            
            
def buildDictionaryDataSet(csvPath, valueSeprator):
    content = {}
    print 'Reading file %s' % csvPath
    csvPath = r'%s' % csvPath
    reader = csv.reader(open(csvPath))
    for row in reader:
        if valueSeprator != "":
            content[row[0]] = set(row[1].split(valueSeprator))
        else:
            content[row[0]] = set(row[1])
    return content   

def buildListOfValues(tradesDict, searchCriteria, searchCond):
    # remove duplicate by converting list to set and then back to list and remove empty entries (x <> "")    
    listOfValues = [x for x in tradesDict[searchCriteria] if x <> ""]
    
    if listOfValues:             
        if searchCond == "is in the list":
            sValues = ""        
            for x in listOfValues:
                sValues += x + ";"  
            return [sValues.rstrip(";")]
        elif searchCond == "is in the range":
            return [listOfValues[0] + "|" + listOfValues[len(listOfValues) - 1]]       
     
    return listOfValues

def filterCriterion(criterionList, searchInvalidValuesPath):
    print 'Reading file %s' % searchInvalidValuesPath
    searchInvalidValuesPath = r'%s' % searchInvalidValuesPath
    reader = csv.reader(open(searchInvalidValuesPath))    
    newList = criterionList
    for row in reader:
        print "Row", row[0]     
        regex = re.compile(r'%s' % row[0])                
        newList = [x for x in newList if not regex.match(x)]    
    return newList    


def saveResultsToFile(dictIn, outputFilePath):
    outputFilePath = r'%s' % outputFilePath
    writer = open(outputFilePath, 'w')
    writer.write("Criteria,Found,Not Found\n")     
    for key, value in dictIn.items():
        strToOutput = key + ","        
        for k, v in value[0].items():            
            strToOutput += k + ":" + str(v) + ";"            
        strToOutput = strToOutput.rstrip(";") + ","
        for k, v in value[1].items():
            strToOutput += k + ":" + str(v) + ";"
        strToOutput = strToOutput.rstrip(";")
        print strToOutput 
        writer.write(strToOutput + "\n")  
   
    writer.close()
    
def saveResultsToFile1(dictIn, outputFilePath):
    outputFilePath = r'%s' % outputFilePath
    writer = open(outputFilePath, 'w')
    writer.write("Criteria,Found,Not Found\n")     
    for key, value in dictIn.items():   
        writer.write("%s\n" % (key))
        print type(value)
        for x,y,z in value:
            strToOutput = x + ","
            for k, v in y.items():            
                strToOutput += k + ":" + str(v) + ";"            
            strToOutput = strToOutput.rstrip(";") + ","
            for k, v in z.items():
                strToOutput += k + ":" + str(v) + ";"
            strToOutput = strToOutput.rstrip(";")            
            writer.write("%s\n" % strToOutput)
    writer.close()
    
def saveRandomListResultToFile(dictIn, outputFilePath):
    outputFilePath = r'%s' % outputFilePath
    writer = open(outputFilePath, 'w')
    writer.write("Criteria,Found,Not Found\n")     
    for key, value in dictIn.items():   
        #writer.write("%s\n" % (key))
        index = random.randrange( len(value) )
        print index
        (x,y,z) = value[index]        
        strToOutput = x + ","
        for k, v in y.items():            
            strToOutput += k + ":" + str(v) + ";"            
        strToOutput = strToOutput.rstrip(";") + ","
        for k, v in z.items():
            strToOutput += k + ":" + str(v) + ";"
        strToOutput = strToOutput.rstrip(";")            
        writer.write("%s\n" % strToOutput)
    writer.close()

def buildTradesStringFromList(listIn):
    filterTradesDataCollection = Collection(listIn)    
    checkSearchString = ""            
    if len(filterTradesDataCollection) > 0:           
        for i in range(len(filterTradesDataCollection.get("_Trade ID"))):
            if i > 0:
                checkSearchString = checkSearchString + ";"
            checkSearchString = checkSearchString + filterTradesDataCollection.get("_Trade ID")[i]
    return checkSearchString

def buildTradesDictFromList(listIn):    
    filterTradesDataCollection = Collection(listIn)    
    tradeDictOccurance = {}            
    if len(filterTradesDataCollection) > 0:           
        for i in range(len(filterTradesDataCollection.get("_Trade ID"))):     
            currentTrade = filterTradesDataCollection.get("_Trade ID")[i]            
            if currentTrade not in tradeDictOccurance:                
                tradeDictOccurance[currentTrade] = 1
            else:                
                tradeDictOccurance[currentTrade] = tradeDictOccurance[currentTrade] + 1
    return tradeDictOccurance

def buildDefaultDictFromList(listIn):    
    filterTradesDataCollection = Collection(listIn)    
    tradeDictOccurance = {}
	#filterList = list(set(filterTradesDataCollection.get("_Trade ID")) | set(filterTradesDataCollection.get("_Novated ID")))
    filterList = filterTradesDataCollection.get("_Trade ID")
    print "filterList ", filterList
    filterList = [x for x in filterList if x <> ""]            
    if len(filterTradesDataCollection) > 0:           
        for i in range(len(filterList)):     
            currentTrade = filterList[i]            
            if currentTrade not in tradeDictOccurance:                
                tradeDictOccurance[currentTrade] = 0            
    return tradeDictOccurance

def getCriteriaTemplate(item):
    listOfSearchCondition = ['is', 'is in the range', 'is in the list', 'is Allocation ID', 'is Novation ID', 'false', 
                             'true', 'Set', 'Not Set', 'is one of']
    l = item.split("~")
    resultStr = ""
    for i in l:
        l1 = i.split("|")
        if l1[1] in listOfSearchCondition:
            resultStr += ":" + l1[0] + "|" + l1[1]
        else:
            resultStr += ":" + l1[0]
    return resultStr
 
def getCriteriaTemplate1(item):
    l = item.split("~")
    resultStr = ""
    for i in l:
        l1 = i.split("|")        
        resultStr += ":" + l1[0]
    return resultStr        
    
def optimizeList(criterionList):
    for i in criterionList:       
        template1 = getCriteriaTemplate(i)        

def mergeTradeDataDict(dict1, dict2):    
    
    dict3 = dict((k, [dict1.get(k), dict2.get(k)]) for k in set(dict1.keys() + dict2.keys()))
    
    for k, v in dict3.items():
        s = set()
        for s1 in v:
            if s1:
                s |= s1
        dict3[k] = sorted([x for x in s if x != ""])
    
    return dict3        
def main():
    
    parser = OptionParser()
    
    parser.add_option('-t', '--tradesDataFile', dest='tradesDataFile', type='string', help='Trades Data File')
    #parser.add_option('-c', '--searchCondFile', dest='searchCondFile', type='string', help='Search Condition Data File')    
    parser.add_option('-i', '--searchInvalidValuesPath', dest='searchInvalidValuesPath', type='string', help='Add search dialog invalid search criterion config file. Default is located in ..CommonObjectRepository\InvalidSearchCriterion.csv')
    parser.add_option('-a', '--addionalDataValuesPath', dest='addionalDataValuesPath', type='string', help='Additional data values')    
    parser.add_option('-r', '--resultCriterion', dest='resultCriterion', type='string', help='Output file of filtered criterion')
    parser.add_option('-c', '--listOfCriterion', dest='listOfCriterion', type='string', help='List of criterion to use')
    #parser.add_option('-d', '--depth', dest='depth', type='int', help='Number of search criteria to use')
    
    (options, args) = parser.parse_args()
    
    # Print search criteria
    print "Using Trades Data File: " + options.tradesDataFile
    
    # Print search dialog config file
    #print "Using Search Dialog Config File: " + options.searchCondFile
   
    # Print search dialog value file
    print "Using Search Dialog Invalid Criterion File: " + options.searchInvalidValuesPath
    
    #addionalDataValuesPath = r"N:\Perforce\testing\MarkitWire_QTP\TestSearch\DataFile\addionalvaluesOut.csv"
    print "Using Additional Data Value from the path: " + options.addionalDataValuesPath
    valuesDataDict = mergeTradeDataDict(buildTradesDataDict(options.tradesDataFile), buildDictionaryDataSet(options.addionalDataValuesPath, ":"))
    
    # add to the list of Trades Novated Trade ID
    # to do: add also Allocated ....
    #for x in tradesDict["Novated ID"]:
    #    tradesDict["Trade ID"].append(x)
    
    print "Trades values"
    for k, v in valuesDataDict.items():
        print k,v
        
    # Print search dialog value file
    #print "Number of search criteria to use: " + str(options.depth)    
    #depth = options.depth
    
    #criterionListPath = r"N:\Perforce\testing\MarkitWire_QTP\TestSearch\DataFile\CriterionList.csv"
    print "Using Criterion list from the path: " + options.listOfCriterion
    criterionListPath = options.listOfCriterion
    
    reader = csv.reader(open(criterionListPath))  
    finalCriterionResultList = []
    for row in reader:        
        if row == []:
            continue
        print "Criterion", row[0]     
        # get all valid search combination as tuples
        criterionString = row[0]
        numOfCriterion = len(criterionString.split(":"))
        criterionResultList = GenerateMWCriterionByCondAndValue(valuesDataDict, criterionString, numOfCriterion)  
               
        # if user wants multiple search combination then remove the invalid one based on known business rules. 
        # Like "Trade ID|is|" is only valid as one combination  
        if numOfCriterion > 1:
            criterionResultList = filterCriterion(criterionResultList, options.searchInvalidValuesPath)
        
        if criterionResultList:    
            finalCriterionResultList.extend(criterionResultList)
        
    for i in finalCriterionResultList:
        print "Value %s" % i        
        
    # build trades object based on inputed trades
    tradesList = buildTradesList(options.tradesDataFile)
    
#    for tradeRow in tradesList:
#        print tradeRow.__dict__
       
    resultDict = defaultdict(list)
    
    for newCriteria in finalCriterionResultList:
        filterTradesData = queryTradeList(tradesList, newCriteria)
        dictFound = buildTradesDictFromList(filterTradesData["found"])
        dictNotFound = buildDefaultDictFromList(filterTradesData["not found"])
        # remove from not found dictionary those entries that are already in the found one
        # example. We have an amended trade for which we might have two entries for the same Trade id. 
        # you only can find the new one by searching by "Trade ID|is". As a result of our filtering we will have
        # found = 1111:1 (amended one) and not found 1111:1 (new trade). This will fail because we do have that trade ID in the result, but only as Amended one.
        # So that'e why we remove from not found dictionary those entries that are already in the found. If in the future we will add more column for checking then we can comment this code
        for k in dictFound.keys():
            if k in dictNotFound:
                del(dictNotFound[k])
        #template = getCriteriaTemplate(newCriteria)
        template = getCriteriaTemplate(newCriteria) + ":" + str((1 if dictFound else 0)) + ":" + str((1 if dictNotFound else 0))
        newTuple = (newCriteria, dictFound, dictNotFound)
        resultDict[template].append(newTuple)
        
    for k, v in resultDict.items():
        print "Key %s:" % k
        for tupleItem in v:
            print tupleItem
            
    saveRandomListResultToFile(resultDict, options.resultCriterion)
    #saveResultsToFile1(resultDict, options.resultCriterion)   
    #===========================================================================
    # print "Found and not found"    
    # for k, v in resultDict.items():
    #    print k , ",", v 
    #   
    # print "Using Output File for filtered criterion: " + options.resultCriterion
    # 
    # print "Saving AFTER criterion to a file"
    # saveResultsToFile(resultDict, options.resultCriterion)
    #===========================================================================
        
if __name__ == '__main__':
    main()
