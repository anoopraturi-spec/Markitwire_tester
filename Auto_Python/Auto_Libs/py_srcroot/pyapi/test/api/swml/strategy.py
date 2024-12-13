#! /usr/bin/env python

import re
import os
import glob

def IsFirstLegOfStrategyTrade(strategyTags):
    return int(strategyTags['swbBrokerLegId']) == 1


class StrategyTrade(object):

    """Strategy trades are split across multiple files, one for each leg of the trade.  We have to collect
    files representing the various legs of the trade together and submit them in one go. """

    def __init__(self, filename, strategyTags, swbml):

        assert( int(strategyTags['swbBrokerLegId']) == 1 )
        self.tradeLegs = [ {'tags': strategyTags, 'swbml': swbml} ]

        dirname = os.path.dirname(filename) # All strategy legs must be in the same directory for the trade to work
        numLegs = int(strategyTags['swbTotalLegs'])

        # Do the quick search first by looking for files with similar names, see if we can file all the legs quickly.
        self.SeachByNameForMatchingLegs( dirname, filename, strategyTags)

        # Otherwise we must to a thorough search of all files in the directory.
        if numLegs != len(self.tradeLegs):
            self.SearchDirectoryForMatchingLegs(dirname, filename, strategyTags)

        # If we don't now have all of the legs then there is an error.
        if numLegs != len(self.tradeLegs):
            raise Exception('There are missing legs, this strategy trade has ' + str(len(self.tradeLegs)) + ' legs and should have ' + str(numLegs) + ' legs' )

        # Make sure the legs are in sorted order
        self.tradeLegs.sort(cmp=lambda lhs,rhs: cmp(lhs['tags']['swbBrokerLegId'], rhs['tags']['swbBrokerLegId']) )
        assert len(self.tradeLegs) > 1 # There should be more that one leg to a strategy trade.

    def SeachByNameForMatchingLegs(self, dirname, filename, strategyTags):

        # Have a search for other legs of the strategy with filenames only differing by a number.
        #possibleMatches = re.search("/([\s]*)\d*\.xml\.swbml\.xml", filename)
        possibleMatches = re.search("(\S*)\d*\.xml\.swbml\.xml", os.path.basename(filename))

        # If we have been able to extract a filename which makes sense.
        if possibleMatches is not None:
            # Then file all similar sounding names which vary only by a few characters (hopefully digits) at the end.
            matchingDirFiles = glob.glob(os.path.join(dirname, possibleMatches.group(1) + '*.xml.swbml.xml'))

            # Remove the current file from the list of files to examine.
            if filename in matchingDirFiles:
                matchingDirFiles.remove(filename)

            # Check anyfiles we found for matching swbml leg deatails
            for file in matchingDirFiles:
                (matchingTags, swbml) = self.QueryXMLForMatchingLegs(file, strategyTags)
                if matchingTags is not None:
                    self.tradeLegs.append( {'tags': matchingTags, 'swbml': swbml} )


    def SearchDirectoryForMatchingLegs(self, dirname, filename, strategyTags):

        """This functions seaches the given directory matching legs to this strategy trade.  This is slower than seaching
           by name as it requires each trade file to be opened an parsed to examine their data. """

        # Search the current directory for files of the correct type for possible matching legs
        dirFiles = glob.glob(os.path.join(dirname, '*.xml.swbml.xml'))

        # Remove the current file from the list of files to examine.
        if filename in dirFiles:
            dirFiles.remove(filename)

        # For all of the files in the same directory we need to group together the legs of the strategy trade to be
        # submitted together using the same trade Id.
        for file in dirFiles:
            (matchingTags, swbml) = self.QueryXMLForMatchingLegs(file, strategyTags)
            if matchingTags is not None:
                self.tradeLegs.append( {'tags': matchingTags, 'swbml': swbml} )


    def QueryXMLForMatchingLegs(self, filename, strategyTags):

        # Query the file for strategy info
        swbml = open(filename).read()
        fileStrategyTags = GetStrategyTagsFromTrade(swbml)

        if fileStrategyTags is not None and fileStrategyTags['swbBrokerTradeId'] == strategyTags['swbBrokerTradeId']:
            assert( int(fileStrategyTags['swbBrokerLegId']) > 1 )
            assert( int(fileStrategyTags['swbBrokerLegId']) <= int(strategyTags['swbTotalLegs']) )
            return (fileStrategyTags, swbml)
        else:
            return None

    def __iter__(self):
        return self.tradeLegs.__iter__()

    def __getitem__(self, i):
        assert( len(self.tradeLegs) > i )
        return self.tradeLegs[i].swbml

def GetStrategyTagsFromTrade(trade):

    tags = {}

    # check if this is a strategy trade
    p = re.search('\<swbStrategyType\>([A-Za-z\s]*)\</swbStrategyType\>', trade)
    if p is None:
        return None

    # If so retrieve the imformation from the XML that we need.
    brokerId = re.search('\<swbBrokerTradeId\>([\S]*)\</swbBrokerTradeId\>', trade)
    if brokerId is None:
        return None

    legId = re.search('\<swbBrokerLegId\>([0-9]*)\</swbBrokerLegId\>', trade)
    if legId is None:
        return None

    totalLegs = re.search('\<swbTotalLegs\>([0-9]*)\</swbTotalLegs\>', trade)
    if totalLegs is None:
        return None

    # If we have found all the essential information then store it and return for user.
    tags['swbBrokerTradeId'] = brokerId.group(1)
    tags['swbBrokerLegId'] = legId.group(1)
    tags['swbTotalLegs'] =  totalLegs.group(1)
    return tags


