#!/usr/bin/python

from gen_storm_binding import GetMetaData
import sys
import _pyscal
import pyscal
import pyscal.factoryplus

fw = pyscal.factoryplus.FactoriesWrapper()

# Allow invalid attribute references so we can catch mispellings without asserting
_pyscal._sw_comn_Config_setConfig('/PDF/AllowOverflowAttributes', 'y', False)

def FindAttrs(meta, fn):
    return [attr.sdt_name for attr in meta.attributes if fn(attr)]

def CheckBindings(inputXmlName):
    """ Check a storm binding is consistent with its template """
    meta = GetMetaData(inputXmlName)
    entity = pyscal.Entity(meta.productName, fw.factories)
    env = _pyscal.ExpressionEnvironment(entity.entity, entity.sideId)

    # NOTE: The DB team have indicated they are not interested in the warnings
    #       this tool can generate, so they are currently disabled.
    showWarnings = False

    def IsPresent(attrName):
        return entity.entity.HasAttribute(attrName, entity.sideId)

    # Misspelled/unknown attribute in the mapping file
    def InvalidName(attr):
        return not IsPresent(attr.sdt_name)
    misspelled = FindAttrs(meta, InvalidName)

    # Unsorted arrays which do not have a SEQ_NO.
    def NoSeqNo(attr):
        if not IsPresent(attr.sdt_name):
            return False
        dt = entity.getAttributeDataType(attr.sdt_name)
        return dt.GetMinimumCardinality() > 1 and not dt.IsSorted() and attr.seq_no == ''
    seqnos = FindAttrs(meta, NoSeqNo) if showWarnings else []

    # Mapped volatile calculated/total attributes
    def IsVolatile(attr):
        if not IsPresent(attr.sdt_name):
            return False
        dt = entity.getAttributeDataType(attr.sdt_name)
        return dt.GetVolatility() in [_pyscal.AV_TotallyVolatile, _pyscal.AV_Calculated]
    volatiles = FindAttrs(meta, IsVolatile) if showWarnings else []

    # Mispelled enabler
    def BadEnabler(attr):
        if not IsPresent(attr.sdt_name):
            return False
        return attr.enabler != '' and not IsPresent(attr.enabler)
    enablers = FindAttrs(meta, BadEnabler)

    # Unmapped attributes
    unmapped = []
    for a in entity.entityType.Attributes:
        attrName = a.GetName()
        if len([attr for attr in meta.attributes if attr.sdt_name == attrName]) == 0:
            if attrName not in meta.ignored:
                dt = entity.getAttributeDataType(attrName)
                if dt.GetVolatility() not in [_pyscal.AV_TotallyVolatile, _pyscal.AV_Calculated]:
                    unmapped.append(attrName)

    def PrintSummary(meta, names, description, isFatal = False):
        if len(names):
            print '%s: %s: %s: %s' % (['warning','error'][isFatal], meta.baseXmlName, description, names)

    if len(misspelled) or len(seqnos) or len(volatiles) or len(enablers) or len(unmapped):
        PrintSummary(meta, misspelled, 'Misspelled attribute(s) in the mapping file', True)
        PrintSummary(meta, enablers, 'Misspelled enabler(s) in the mapping file', True)
        PrintSummary(meta, unmapped, 'Unmapped non-volatile attribute(s) from the template file', True)
        PrintSummary(meta, seqnos, 'Unsorted array(s)s which do not have a SEQ_NO')
        PrintSummary(meta, volatiles, 'Mapped volatile calculated/total attribute(s)')
    else:
        print meta.baseXmlName, ': OK'
    print

if __name__ == "__main__":
    CheckBindings(sys.argv[1]) # Arg is <source xml>
