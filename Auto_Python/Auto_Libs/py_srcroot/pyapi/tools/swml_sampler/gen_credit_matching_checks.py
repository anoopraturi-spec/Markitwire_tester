"""Script that goes through all Credit Matching-related sample trades
and adds checks for newly implemented fields"""

import glob

from pyapi.util import PyAPITestCase
from pyapi.swxml import EvalXPath

CHECK_TAGS = {
    'CDS_Index': ['//fpml:creditDefaultSwap/fpml:generalTerms/fpml:modifiedEquityDelivery',
                  '//fpml:creditDefaultSwap/fpml:generalTerms/fpml:indexReferenceInformation/fpml:settledEntityMatrix/fpml:matrixSource',
                  '//fpml:creditDefaultSwap/fpml:generalTerms/fpml:indexReferenceInformation/fpml:settledEntityMatrix/fpml:publicationDate'],
    'CDS_Matrix': ['//fpml:creditDefaultSwap/fpml:feeLeg/fpml:initialPayment/fpml:adjustablePaymentDate'],
    'both': ['//fpml:creditDefaultSwap/fpml:generalTerms/fpml:additionalTerm',
             '//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:calculationAgentBusinessCenter'],
}

for product in ('CDS_Index', 'CDS_Matrix'):
    for trade in sorted(glob.glob(PyAPITestCase.srcFilePath(
          'sample_trades/valid/swdml/4.9/%s/*.xml.swdml.xml' % product))):
        xml = PyAPITestCase.parseSrcFile(trade)
        checks = []

        contents = open(trade).read()

        # Generate checks for all fields in "4.4.3 Template Changes"
        # Output should have values equal to input with the same XPaths
        for tag in CHECK_TAGS['both'] + CHECK_TAGS[product]:
            found = EvalXPath(xml, tag)
            if len(found) == 0:
                continue
            if found[0]:
                # If node contains text, require the same data in SWML
                assert type(found[0].text) == str
                new_check = tag + '/text()="%s"' % found[0].text
            else:
                # Otherwise, if it's empty, only require its presence
                new_check = 'count(//' + tag + ')=1'

            if not new_check in contents:
                checks.append(new_check)

        if not checks:
            continue

        # Add pyapi tag after <?xml declaration, keeping rest of document untouched
        assert '?>' in contents
        out = contents.replace('?>\n', '?>\n<!-- pyapi:\n%s\n-->\n' % '\n'.join(
            '     check: %s' % c for c in checks))
        with open(trade, 'w') as f:
            f.write(out)
