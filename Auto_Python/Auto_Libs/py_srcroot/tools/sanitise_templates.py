""" Uncrustify for template files """
import os
import sys
import difflib
import argparse

# TODO:
# - Code formatting:
#  - Indent according to code structure/Enforce indent being a multiple of 4
#  - 'and'/'or' should not begin a line of code (put at the end of the prev. line instead)
#  - '[ ' => '['
# - More?

def FormatCodeImpl(s):

    # Prefer != to <>
    s = s.replace('<>', '!=')

    res = ''
    srcLen = len(s)
    quote = ''
    attr = False
    ppLine = False
    i = 0
    while i < srcLen and s[i] == ' ':
        res += s[i]
        i = i + 1 # Skip leading space
    if i < srcLen and s[i] == '#':
        # Skip leading preprocessor directives
        ppLine = True
        res += s[i]
        i += 1
        while i < srcLen and s[i] != ':':
            res += s[i]
            i += 1
        if i < srcLen and s[i] == ':':
            res += s[i]
            i += 1
    firstChar = i
    while i < srcLen:
        c = s[i]
        if attr:
            # Copy attribute names unchanged
            res += c
            i += 1
            if c == '}':
                attr = False
                if i < srcLen and s[i] not in [' ', ';', ')', ',', '.', '[', ']']:
                    # Force a space after attribute references
                    res += ' '
        elif quote != '':
            # Copy quoted strings unchanged
            if c != ' ' or res[-1] != ';':
                res += c # Except replace "; " with ";"
            i += 1
            if c == quote:
                if i < srcLen and s[i] not in [' ', ';', ')', ',']:
                    # Force a space after strings
                    res += ' '
                quote = ''
        elif c == '{':
            # Start of an attribute name. Note 'k' is for 'link{'
            if len(res) and res[-1] not in [' ', '(', '.', '[', 'k']:
                # Force a space before attribute references
                res += ' '
            attr = True
            res += c
            i += 1
            continue
        elif c in ['"', "'"]:
            # Start of a quoted string
            if len(res) and res[-1] not in [' ', '(']:
                # Force a space between strings
                res += ' '
            quote = c
            res += c
            i += 1
        elif c in ['(', ',', ':']:
            # Remove spaces before/after braces/commas/colons,
            # add a single space after commas/colons
            if c == ',' or (c  == ':' and (i == srcLen - 1 or s[i + 1] != '=')):
                while len(res) > firstChar and res[-1] == ' ':
                    res = res[0:-1]
            res += c
            if c == ',' or (c  == ':' and (i == srcLen - 1 or s[i + 1] != '=')):
                res += ' '
            i += 1
            while i < srcLen and s[i] == ' ':
                i += 1
        elif not ppLine and c in ['!','=','<','>'] and res[-1] not in [' ', ':', '!', '=', '<', '>']: #in [')', '}', '"', "'"]:
            # Force a space befoew comparisons
            res += ' '
            res += c
            i += 1
        elif not ppLine and c in ['+','-','/','*'] and len(res) and res[-1] not in [' ', '(','/']: # and (i == srcLen - 1 or s[i + 1] != c):
            # Force a space before/after math symbols
            res += ' '
            res += c
            i += 1
            if i < srcLen and s[i] not in [' ']:
                res += ' '
        elif not ppLine and c in ['+','-','/','*'] and i < srcLen - 2 and s[i + 1] not in [' '] and s[i + 2] not in [')', ',', ';']:
            # Force a space after math symbols
            res += c
            i += 1
            res += ' '
        else:
            if c == ')':
                # Force a space between comparisons and attrs/expressions
                while len(res) > firstChar and res[-1] == ' ':
                    res = res[0:-1]
            res += c
            i += 1

    # Fix up unary minus's
    for prefix in ['=', ',', '*', 'then', 'else']:
        res = res.replace('%s - ' % prefix, '%s -' % prefix)
    # Prefer '==' to '=' for comparisons
    res = res.replace(' = ', ' == ')
    return res

def FormatCode(line, stripped, new):
    """ Standardise common code lines """
    line = FormatCodeImpl(line)
    stripped = FormatCodeImpl(stripped)
    return line, stripped

expressionProperties = set(['action', 'applies if', 'body', 'calculation function',
    'cell enabled if', 'child if', 'child side', 'columns variable',
    'column titles', 'default if', 'denormalised column', 'denormalised value',
    'enabled if', 'exercise type', 'expression', 'filter', 'invisible to sides',
    'nugatory to sides', 'mandatory if', 'match score expression',
    'max precision expression',
    'novation error', 'novation type', 'on change', 'on element change',
    'on hide', 'on show', 'prompt expression',
    'prompt width', 'read only if', 'recalculate if',
    'relevant if', 'require', 'requires', 'requires version',
    'selection description', 'selection parameters', 'settable by sides', 'show if',
    'show mandatory if', 'tabs attrs', 'values expression', 'x', 'xml scaling', 'y'])

listProperties = set(['values', 'columns', 'dependent on', 'data', 'rules', 'side field', 'column titles'])

allProperties = set(['action', 'active', 'adjustment', 'alignment', 'allow indeterminate',
    'anchors', 'applicable both', 'applicable for side', 'applies if', 'arrays',
    'attribute', 'background', 'back link', 'body', 'bold', 'bottom sibling',
    'broker initial is default', 'broker supplied', 'bumps private version',
    'calculation function', 'case handling', 'case sensitive', 'cell enabled if',
    'child if', 'child side', 'class', 'classification', 'columns', 'columns variable',
    'column titles', 'compatible with', 'controls', 'csv', 'currency', 'data',
    'data column', 'decimal places', 'decoration', 'default', 'default field',
    'default if', 'default in overlay', 'deleted', 'denormalised column',
    'denormalised value', 'dependent on', 'description', 'edit', 'editable',
    'editable if', 'elements mandatory', 'element rules', 'elide height if hidden',
    'enabled for cancellation', 'enabled for end user', 'enabled if',
    'enabled no entity', 'enabler sense', 'exercise description', 'exercise type',
    'expression', 'expose as','extended properties', '__extended property values__',
    'filter', 'font', 'foreground', 'format', 'height', 'highlight', 'holiday centre',
    'holiday currency', 'holiday index', 'hourglass', 'id', 'invisible to sides',
    'image', 'import from', 'increment', 'initial calculated', 'initial is default',
    'is displayed', 'js action', 'label', 'left margin', 'left sibling', 'limit',
    'lines', 'link', 'link page', 'link view', 'list source', 'loaded',
    'nugatory to sides', 'mandatory', 'mandatory if', 'match score expression',
    'match score', 'maximum', 'maximum bound', 'maximum length', 'maximum precision',
    'max precision expression', 'maximum cardinality', 'message', 'message is expression',
    'minimum', 'minimum bound', 'minimum length', 'minimum places', 'minimum precision',
    'minimum cardinality', 'module', 'multiple', 'novation error', 'novation type',
    'on change', 'on element change', 'on hide', 'on show', 'other side', 'other side error',
    'other side prompt', 'other side short prompt', 'pages', 'participant', 'participant list',
    'populator', 'position attribute', 'product name', 'prompt',
    'prompt expression', 'prompt is expression', 'prompt width', 'provisioned',
    'read only', 'read only if', 'recalculate if', 'relevant if', 'relevant',
    'require', 'requires', 'requires version', 'reset in clone', 'right sibling',
    'rules', 'sample parameters', 'selection description', 'selection parameters',
    'sequence', 'settable by sides', 'severity', 'shareable', 'short label',
    'short prompt', 'show if', 'show irrelevant', 'show mandatory if', 'show no entity',
    'show prompt', 'side field', 'single currency', 'sizeable', 'sorted', 'span rows',
    'system', 'tabbed', 'tabs attrs', 'tabs height', 'tabs width', 'tab order',
    'tooltip', 'top margin', 'top sibling', 'type', 'unilateral', 'user dependent',
    'user filter module', 'user filter params', 'values', 'values expression',
    'view', 'view style', 'visible to sides', 'volatile', 'vspace', 'white space',
    'width', 'x', 'xml scaling', 'y',
    'entity type difference', 'id', 'type', 'base', 'applies if', 'sequence',
    'changed at', 'refreshed at', 'loaded at', '$Id', '$Id$', 'boolean',
    'datetime', 'duration', 'link', 'money', 'numeric', 'rate', 'string',
    'list', 'rule', 'view', 'function', 'final',
    'page', 'button', 'calendar', 'checkbox', 'combobox', 'edit', 'grid', 'groupbox',
    'multicombo', 'static', 'subview',])

preprocessorKeywords = set(['$Id$', '#if', '#include', '$Id', '#else', '#undef',
    '#ifdef', '#endif', 'include', '#define', '#ifndef', 'define'])

def GetPreprocessorKeywords():
    # Load the list of preprocessor keywords from its keywords file
    lines = open('pdf_lib/pdf_entityparserdirectives.keywords', 'r').readlines()
    lines = [l[1:l.find('"', 1)] for l in lines if l.startswith('"')]
    return set(lines)

def SanitiseTemplates(gettemplates=None, check=False):
    keywords = []
    numCheckErrors = 0
    for f in gettemplates or []:
        old = open(f, 'r').readlines()
        new = []
        indent = 0
        multi = False
        inFunction = False
        lastKeyword = ''
        lineno = 0

        for l in old:
            lineno += 1

            # Remove trailing whitespace
            l = l.rstrip()

            # Replace Tabs following any indent with spaces
            stripped = l.lstrip().replace('\t', ' ')
            firstNonWS = len(l) - len(stripped)
            isComment = stripped.startswith('!')
            if not isComment and not inFunction and not multi:
                # Replace multiple spaces with a single space
                stripped = ' '.join(stripped.split())
            colonIndex = -1 if inFunction or multi or isComment else stripped.find(':')
            # Ensure no space before keyword colon and exactly one space after
            # (except for preprocessor directives which have no space after).
            keyword = stripped[0:colonIndex] if colonIndex != -1 else ''
            kwStripped = keyword.strip()
            if kwStripped in preprocessorKeywords:
                # Don't mess with preprocessor directives, they seem 'sensitive'
                new.append(l + '\n')
                continue
            if kwStripped != '' and kwStripped in allProperties:
                stripped = (kwStripped + ': ' + stripped[len(keyword)+1:].strip()).rstrip()
                keyword = kwStripped
                lastKeyword = keyword
            l = l[0:firstNonWS] + stripped
            forceIndent = False
            appendNewline = False

            if stripped.startswith('function:'):
                inFunction = True

            # Remove blanks from properties that hold lists
            if keyword in listProperties:
                stripped = stripped.replace('; ', ';')

            # Remove blank lines between list values
            if keyword == 'value' and new[-1] == '\n':
                new.pop()

            # Remove multiple blank lines
            if stripped == '' and len(new) and new[-1] == '\n':
                continue
            # Remove blank lines after opening '{' or '\\'
            if stripped == '' and len(new) and (new[-1].strip() == '{' or new[-1].endswith('\\\\\n')):
                continue
            # Remove blank lines before closing '}' or '//'
            if stripped in ['}','//'] and len(new) and new[-1] == '\n':
                new.pop()
            # Replace {/} on 2 lines with {} in lists
            if indent == 8 and stripped == '}' and len(new) and new[-1].strip() == '{':
                new.pop()
                stripped = '{}'
                indent = indent - 4
                keywords.pop()

            # Determine when we are in a multi-line state
            postIndent = 0
            if not isComment:
                if stripped.endswith('\\\\'):
                    assert not multi
                    forceIndent = True
                    multi = keyword in ['prompt','message'] or keyword in expressionProperties
                    postIndent = 4
                if stripped == '//':
                    multi = False
                    indent = indent - 4
                    # collapse single line multi expressions
                    if len(new) >= 3 and new[-2].endswith('\\\\\n') and len(new[-1]) <= 80:
                        new[-2] = new[-2][0:-3] + new[-1].lstrip()
                        new.pop()
                        continue

            if not isComment and (inFunction or multi or keyword in expressionProperties):
                l, stripped = FormatCode(l, stripped, new)

            # For non code blocks, auto-indent using 4 spaces
            if stripped == '}':
                indent = indent - 4
                if indent == 0:
                    inFunction = False
                # Enforce a blank line after each non repeated '}',
                # except for list values.
                assert len(keywords)
                appendNewline = keywords[0] != 'list' or indent == 0
                keywords.pop()
            if keyword not in preprocessorKeywords and lastKeyword != 'columns' and (forceIndent or (not multi and not inFunction)) :
                l = ' ' * indent + stripped
            if stripped == '{':
                assert lastKeyword != ''
                keywords.append(lastKeyword)
                indent = indent + 4

            # Add the reformatted line, replacing any tabs with 4 spaces
            new.append(l.replace('\t', '    ').rstrip() + '\n')

            indent = indent + postIndent

            if appendNewline:
                new.append('\n')

        # Remove any trailing blank line
        if len(new) > 0 and new[-1] == '\n':
            new.pop()

        # Compare the reformatted and original templates, either updating
        # in place or printing an error
        diff_lines = [l for l in difflib.unified_diff(old, new)]
        if diff_lines:
            if check:
                print 'error: %s: template is not uncrustified:\n %s' % (f, ''.join(diff_lines))
                numCheckErrors = numCheckErrors + 1
            else:
                open(f, 'w').write(''.join(new))

    if numCheckErrors:
        sys.exit(1)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", default=False, help='check only')
    parser.add_argument("files", type=str, metavar='file', nargs='*', help='file to check/sanitise')
    args = parser.parse_args(sys.argv[1:])
    SanitiseTemplates(args.files, args.check)

