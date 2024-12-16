'''
Module to support older client version
    It's actually to support older pyapi versions, but as we get the same version of swapi and pyapi
    then it may as well be referred to as Client Version.
'''

# P4C#182351 - MWDEV-36637 - Make Complete*Deal() return one (set of) deal
def getOneDeal(deal):
    if deal.has_key("0"):
        return deal[0]
    return deal