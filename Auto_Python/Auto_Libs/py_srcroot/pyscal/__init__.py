import pyscal.wrappers
Entity = pyscal.wrappers.EntityWrapper
SourceFileEntityTypeFactoryWrapper = pyscal.wrappers.SourceFileEntityTypeFactoryWrapper

import _pyscal
import os

# Set default config values
srcroot = os.path.normpath(os.getenv('SW_UNIT_TEST_SRCROOT'))

def setCfg(str_, isMulti = False):
    k, v = str_.split('=', 1)
    _pyscal._sw_comn_Config_setConfig(k, v, isMulti)

## SWML
setCfg('SWML/repository={}'.format(os.path.join(srcroot, 'swml', 'templates') + os.sep))
setCfg('SWML/validation={}'.format(os.path.join(srcroot, 'api', 'files') + os.sep))
for validationType in ('CSV', 'Clearing', 'Publishing', 'SDR', 'SWML', 'DF'):
    # FIXME: These should default to on and just be disabled in specific places e.g. rtapi.py
    setCfg('SWML/validate/{}=n'.format(validationType))
setCfg('SWML/cache=y')

## Repo Server
setCfg('RepoServer/TransformPath={}'.format(os.path.join(srcroot, 'sdr', 'transform')))
setCfg('RepoServer/SchemaPath={}'.format(os.path.join(srcroot, 'sdr', 'schema')))
setCfg('RepoServer/Validate=n')
for validationType in ('DF', 'ODRF'):
    for assetClass in ('InterestRate', 'Equity', 'Credit'):
        setCfg('RepoServer/Validate{}/{}=n'.format(validationType, assetClass))
setCfg('RepoServer/LogSDR=n')
setCfg('RepoServer/LogGeneratedMessage=n')

## PDF
# Template locations
setCfg('PDF/repository={};{}'.format(os.path.join(srcroot,'templates','src'), os.path.join(srcroot, 'templates') + os.sep))
# Set default file location for dumped Global Data;1 (prevents pyscal reading all static data from the database)
setCfg('PDF/GlobalDataOverride={}'.format(os.path.join(srcroot, 'py_srcroot', 'pyscal', 'Global Data;1.entity_type')))
# Rule location
setCfg('PDF/RuleRepository={}'.format(os.path.join(srcroot, 'templates', 'rules') + os.sep))
# Cache size (set to minimum for servers)
setCfg('PDF/EntityFactory/CacheSize=1000')
# Default to source files mode for server factories
setCfg('PDP/ServerEntityTypeFactory/UseDB=sourceFiles')
# Don't refresh factories on a timer
setCfg('PDP/ServerEntityTypeFactory/refreshInterval=-1')
# Don't auto load products
setCfg('PDP/ServerEntityTypeFactory/Load=None')
# Don't load or refresh commodity lists
setCfg('PDP/ServerEntityTypeFactory/IgnoreCommodities=y')
# Don't auto load all overlays
setCfg('PDP/ServerEntityTypeFactory/skipOverlays=y')
# Don't preload holidays
setCfg('PDF/PreloadHolidays=n')
# Prevent invalid attribute references in pyscal tests
setCfg('PDF/AllowOverflowAttributes=n')
# Catch for loop constructs that would crash old clients
setCfg('PDF/AssertForLoops=y')
# Catch null booleans being serialised
setCfg('PDF/AssertNullBools=y')

## Misc
# Use the STORM 11G Oracle types bug workaround
setCfg('/STORM/11G=y')

from pyscal.static_data import StaticData
static_data = StaticData()

