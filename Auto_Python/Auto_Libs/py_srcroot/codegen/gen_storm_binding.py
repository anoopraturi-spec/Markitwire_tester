#!/usr/bin/python
""" Generate C++ binding code to load/store an entity using ott objects """
import sys
import re
import os.path
from pyapi.swxml import *

class MetaData(object):
    pass

class Attribute(object):
    pass

class Location(object):
    pass

non_ws = re.compile(r'\W')
strip_oracle = re.compile(r'Oracle.*')

def MakeIdentitifier(name):
    return 'attr%s' % non_ws.sub('_', name) # replace non whitespace with '_'

def MakePDFIdentifier(name, ns="PDF::",uc=True):
    if uc:
        name = name.upper()
    name = name.replace(' ', '_').replace('%','PERCENT').replace('/','_')
    return ns + 'ATTR_' + ''.join(c for c in name if c not in "'-")

def GetMetaData(inputXmlName):
    """ Return a python object representing the parsed STORM product metadata """
    meta = MetaData()
    meta.inputXmlName = inputXmlName
    meta.baseXmlName = os.path.basename(inputXmlName)
    meta.xml = Parse(open(inputXmlName).read())

    meta.productName = GetValue(meta.xml, "mapping_set/net_name")
    meta.productSymbol = meta.productName.lower().replace(' ','_')
    meta.root_type = GetValue(meta.xml, "mapping_set/root_type")
    meta.root_type = meta.root_type.lower()
    # Sproc name, e.g. ST_NOVATION_FEE_TRADE_TYP ->  sttrade_obj.read_trade_novation_fee
    assert(meta.root_type.startswith('st_'))
    meta.sproc_name = 'sttrade_obj.read_trade_' + meta.root_type[3:].replace('_trade_typ', '')

    # Get the unique set of product aliases
    meta.productAliases = { meta.productName : '' }
    for alias in meta.xml.xpath("//alias"):
        meta.productAliases[alias.text] = ''
    meta.productAliases = meta.productAliases.keys()

    meta.attributes = [] # The parsed attributes
    meta.ott_types = {}  # The set of referenced types

    #
    # We always need the root type, most of the time we'll get this
    # anyway because at least one location will refer to it. However
    # this is not guaranteed so add it now.
    #
    meta.ott_types[meta.root_type] = ''

    meta.enablers = {}   # The set of names of enabler attributes
    meta.num_enabled = 0 # The number of attributes enabled by another attribute
    meta.locations = {}  # memoised location lookups
    meta.ignored = []

    for node in meta.xml.xpath("//mapping"):
        attr = Attribute()
        attr.enabler = None
        for p in [ 'sdt_name', 'obj_attr', 'trt_type',
                   'ct_type', 'seq_no', 'parent_ct_type', 'parent_seq_no',
                   'ignore_ind', 'inherited_ind' ]:
            v = node.find(p)
            v = v.text if v is not None and v.text else ''
            if p == 'obj_attr':
                v = v.lower()
            setattr(attr, p, v)

        if attr.ignore_ind != 'F':
            meta.ignored.append(attr.sdt_name)
            continue # Ignore this attribute

        # Lookup the instance data
        instance_node = node.find('instance')
        attr.instance_name = instance_node.text
        href = instance_node.get('href')
        if href not in meta.locations:
            # parse and memoise this Location
            loc = Location()
            file_ = os.path.join(os.path.dirname(inputXmlName), href)
            loc.xml = Parse(open(file_).read())

            # Convert the path into a python dict-lookup format string,
            # for future substitution with the attribute values.
            path_node = loc.xml.xpath('//path')[0]
            loc.path = path_node.text
            for child in path_node.getchildren():
                loc.path += '%%(%s)s' % child.tag
                if child.tail:
                    loc.path += child.tail
            # Add the types referenced by this instance
            for t in loc.xml.xpath('//leaf_type'):
                meta.ott_types[t.text] = ''
            meta.locations[href] = loc # memoise

        instanceData = meta.locations[href]
        attr.path = instanceData.path

        # Override our defaults with the template ones where needed
        override = instanceData.xml.xpath("//location/instances/instance[name='%s']" % attr.instance_name)
        if len(override) == 1:
            override = override[0]
            for p in [ 'instance_num', 'name', 'ct_type', 'seq_no',
                       'parent_ct_type', 'parent_seq_no', 'enabler']:
                v = override.find(p)
                if v is not None and not getattr(attr, p, ''):
                    setattr(attr, p, v.text)
        if attr.enabler is None:
            attr.enabler = ''
        if attr.enabler != '':
            meta.enablers[attr.enabler] = ''
            meta.num_enabled += 1
        attr.attrIdent = MakeIdentitifier(attr.sdt_name)
        attr.attrPDFIdent = MakePDFIdentifier(attr.sdt_name)
        meta.attributes.append(attr)

    # Convert sets to lists
    meta.ott_types = meta.ott_types.keys()

    # Order the attributes by their enabler. Those with no enabler
    # come first, which is the order we need them in for loading/saving.
    meta.attributes = sorted(meta.attributes, key=lambda a: a.enabler)
    return meta

def GenerateSTORMBinding(inputXmlName, outputCppName, outputDepsName):
    """ Generate load/store bindings from an input xml metadata file"""
    meta = GetMetaData(inputXmlName)
    ostream = open(outputCppName, 'w')
    ostream.write("""
// File generated by gen_storm_binding.py - do not edit!
#include <comn_lib/comn_platform.h>
#include <pdf_lib/pdf_attributeconstants.h>

#include <storm_db_io/binding/product_io.h>
#include <storm_db_io/binding/loadstoreappid.h>

SW_FORCELINK_C(storm_db_io_%s)
""" % meta.productSymbol)

    for t in meta.ott_types:
        ostream.write('#include <storm_db_io/ott/%s.h>\n' % t.lower())

    #
    # Loading
    #
    ostream.write("""
namespace
{
    using namespace SwapsWire;
    using namespace StormDBIO;

    struct Binder
    {
        void load(const PDF::EntityPtr& entity,
                  const %s& rowRef) const
        {
            std::vector<PDF::AttributeId> notPersistedFields;
            notPersistedFields.reserve(%d);
            const %s* row = &rowRef;

            AppId::load(entity, row);

            SW_LOGF("STORM-OBJECT-LOAD", "Loading...");
            PDF::EntityLock lock(entity->GetHeader());
            PDF::IHaveYourEntityLocked locked;
""" % (meta.root_type, meta.num_enabled, meta.root_type))
    for a in meta.attributes:
        a.getSet = 'get'
        a.slice = 'slice'
        a.value = ''
        # We need a data value pointer if we have an enabler or enable others.
        requireDV = a.enabler != '' or a.sdt_name in meta.enablers

        enableOthers = a.sdt_name in meta.enablers
        if enableOthers:
            ostream.write('bool %s_enabled = false;\n' % a.attrIdent)
        ostream.write('{\n')
        if requireDV:
            ostream.write('OCCI2Entity %s(entity, locked, %s);\n' % (a.attrIdent, a.attrPDFIdent))
        if a.enabler != '':
            # Only load the attribute if our enabler is enabled
            ostream.write('if(%s_enabled){\n' % MakeIdentitifier(a.enabler))
        path = (a.path % a.__dict__).replace('STORMDBIO_CHILD', 'STORMDBIO_NO_ADD_CHILD')
        if requireDV:
            ostream.write('{STORMDBIO_IGNORE_NOTFOUND(%s = %s);}\n' % (a.attrIdent, path))
        else:
            # Delay the lookup of the attribute in case we have nothing to load
            ostream.write('{STORMDBIO_IGNORE_NOTFOUND((OCCI2Entity(entity, locked, %s)) = %s);}\n' % (a.attrPDFIdent, path))
        if a.enabler != '':
            ostream.write('}\nelse{\nnotPersistedFields.push_back(%s);\n}\n' % a.attrPDFIdent)
        # If we enable other attributes, store whether we are enabled
        if enableOthers:
            ostream.write('%s_enabled = %s.IsEnabled();\n' % (a.attrIdent, a.attrIdent))
        ostream.write('}\n')

    ostream.write("""
SW_LOGF("STORM-OBJECT-LOAD", "Done");
entity->SetAttributesToCalcOrDefault(notPersistedFields);
        }
""")

    #
    # Saving
    #
    ostream.write("""
        void store(const PDF::CEntityPtr&     entity,
                   %s& rowRef) const
        {
            SW_LOGF("STORM-OBJECT", "Saving %s object...");
            std::vector<PDF::AttributeId> notPersistedFields;
            notPersistedFields.reserve(%d);
            %s* row = &rowRef;

            AppId::store(row, entity);

            Comn::TraceFacilityState logOBJECT_SAVE = Comn::Trace::FacilityState("STORM-OBJECT-SAVE");
            const bool shouldLog = Comn::Trace::ShouldLog(logOBJECT_SAVE);
            const SaveContext ctx(entity, logOBJECT_SAVE, shouldLog);

            SW_LOGF("STORM-OBJECT-SAVE", "Storing...");
            PDF::EntityLock lock(entity->GetHeader());
 """ % (meta.root_type, meta.root_type, meta.num_enabled, meta.root_type))

    for attr in meta.attributes:
        attr.getSet = 'set'
        attr.slice = 'splice'
        attr.value = attr.attrIdent
        enableOthers = attr.sdt_name in meta.enablers
        if enableOthers:
            ostream.write('bool %s_enabled = false;\n' % attr.attrIdent)
        ostream.write('{\n')
        if attr.enabler != '':
            ostream.write('if(%s_enabled){\n' % MakeIdentitifier(attr.enabler))
        ostream.write('const Entity2OCCI %s(ctx, %s);\n' % (attr.attrIdent, attr.attrPDFIdent))
        path = (attr.path % attr.__dict__).replace('STORMDBIO_CHILD', 'STORMDBIO_ADD_CHILD')
        ostream.write('if(!%s.IsNull()) %s;\n' % (attr.attrIdent, path))
        if attr.enabler != '':
            ostream.write('}\nelse{\nnotPersistedFields.push_back(%s);\n}\n' % attr.attrPDFIdent)
        # If we enable other attributes, store whether we are enabled
        if enableOthers:
            ostream.write('%s_enabled = %s.IsEnabled();\n' % (attr.attrIdent, attr.attrIdent))
        ostream.write('}\n')

    ostream.write("""
            SW_LOGF("STORM-OBJECT-SAVE", "Done");
            entity->AssertAttributesAreCalcOrDefault(notPersistedFields);
        }

        const char* getLoadSQL() const
        {
            return "BEGIN %s(mev_id_in => :1,es_id_in  => :2,pd_product_type_in => :3,trade_out => :4); END;";
        }

        const char* getRootType() const
        {
            return "STORM_OWNER.%s";
        }
    };
""" % (meta.sproc_name, meta.root_type.upper()))

    # Plugins
    i = 1
    for alias in meta.productAliases:
        ostream.write('    static ProductIOT<%s, Binder> plugin%i("%s");\n' % (meta.root_type, i, alias))
        i += 1

    ostream.write("""
} // namespace
""")

    # Dependencies
    if outputDepsName is not None:
        ostream = open(outputDepsName, 'w')
        assert outputCppName[-4:] == '.cpp'
        objFileName = outputCppName[0:-3] + 'o'
        # the cpp file depends on the location xml files
        for href in meta.locations.keys():
            ostream.write('%s: $(mapping_dir)/%s\n' % (outputCppName, href))
            ostream.write('$(mapping_dir)/%s:\n' % href)
        # the object file depends on the type headers
        for t in meta.ott_types:
            ostream.write('%s: storm_db_io/ott/%s.h\n' % (objFileName, t.lower()))

if __name__ == "__main__":
    # Args are <source xml> <output file> [deps file]
    deps = None
    if len(sys.argv) > 3:
        deps = sys.argv[3]

    GenerateSTORMBinding(sys.argv[1], sys.argv[2], deps)
