
from hashlib import md5
import shlex
import subprocess
import os
import glob
from lxml import etree

from pyapi.util import PyAPITestCase
from pyapi.swxml import EvalXPath, Print

def replace_contents_with_text(dom, el, text):
    map(el.remove, list(el.getchildren()))
    el.text = 'message'

def clean_trade(path):
    path = path.replace(os.getenv('SRCROOT'), '')
    xml = PyAPITestCase.parseSrcFile(path)

    for comment in EvalXPath(xml, '//comment()'):
        # Keep equal trades with different pyapi tags (like *CopyPremium*)
        if 'pyapi' in Print(comment):
            continue
        if comment.getparent() is not None:
            comment.getparent().remove(comment)

    for tag, text in (('//swml:swbMessageText', 'message'),
                      ('//fpml:tradeId', 'trade_id'),
                      ('//fpml:partyId', 'PID'),
                      ('//fpml:partyName', 'Party'),
                      ('//swml:swbBrokerTradeId', 'broker_id')):
        for smt in EvalXPath(xml, tag):
            replace_contents_with_text(xml, smt, text)
   
    # Some pyapi checks are before root element and we want to keep them
    pre_root_comments = [comment.text.strip() for comment in xml.itersiblings(tag=etree.Comment, preceding=True)]
    xml = Print(xml)
    for comment in pre_root_comments:
        if 'pyapi' in comment:
            xml = comment + xml

    return xml



if __name__ == '__main__':
    count = 0
    
    for i, directory in enumerate(glob.glob(PyAPITestCase.srcFilePath('sample_trades/valid/sw?ml/*/*'))):
        
        trades = [(clean_trade(t), t) for t in glob.glob(os.path.join(directory, '*.sw?ml.xml'))]
        
        md5s = [(md5(contents.encode('utf-8')).hexdigest(), contents, t) for contents, t in trades]
        
        prev = None
        for _, contents, name in sorted(md5s):
            if contents == prev:
                print '{}: duplicate of {}\n'.format(name, prev_name)
                count += 1
                # Check if file is safe to remove:
                py_srcroot = subprocess.Popen(
                    shlex.split('grep -r --include=*.py %s %s' %
                                (os.path.basename(name), PyAPITestCase.srcFilePath('py_srcroot'))),
                    stdout=subprocess.PIPE).communicate()[0].strip()

                if py_srcroot:
                    print py_srcroot + '\n'
                    
            prev = contents
            prev_name = name

    print 'There are {} duplicate trades !'.format(count)
