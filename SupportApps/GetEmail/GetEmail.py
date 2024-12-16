import poplib 
from email import parser
from lxml import etree
import sys
import datetime
import os

def main(filename):
    POPServer = 'pop.markit.partners'
    deleteMail = "False"
    maxMessages = 100
    
    debug = False
    if debug:
        userName = "test003eua1"
        password = "test003eua1"
    else:
        if (len(sys.argv) > 1):
            userName = sys.argv[1]
            if (len(sys.argv) > 2):
                password = sys.argv[2]
                if (len(sys.argv) > 3):
                    deleteMail = sys.argv[3]
                    if (len(sys.argv) >5):
                        filename = sys.argv[5]
            else:
                print "usage: GetEmail.py UserName Password DeleteEmailsWhenRead(True,False)"
                print "example usage: GetMail.py test001eua1 test001eua1 False"
                print filename
                return
        else:
            print "usage: GetEmail.py UserName Password DeleteEmailsWhenRead(True,False)"
            print "example usage: GetMail.py test001eua1 test001eua1 False"
            print filename
            return  
    
    try:
        pop_conn = poplib.POP3(POPServer)
        pop_conn.user(userName)
        pop_conn.pass_(password)
    except Exception as e:
        print e
        pop_conn.quit()
        return
    
    #get mailbox stats
    stats = pop_conn.stat()
    print "messages found = " + str(stats[0])
    #print "mailbox size = " + str(stats[1])
    
    #Get messages from server: 
    messages = [pop_conn.retr(i) for i in range(1, len(pop_conn.list()[1]) + 1)] 
    
    #mark messages for deletion from server
    if deleteMail <> "False":
        for i in range(1, len(messages) + 1):
            print pop_conn.dele(i) #leaving this off for now
            
    #mark older messages for deletion 
    if len(messages) > maxMessages:
        for i in range(1, len(messages) - maxMessages):
            pop_conn.dele(i)
    
    # Concat message pieces:
    messages = ["\n".join(mssg[1]) for mssg in messages] 
    #Parse message into an email object:
    messages = [parser.Parser().parsestr(mssg) for mssg in messages] 
    
    #start making the xml tree structure
    root = etree.Element("root")
    
    for message in messages:
        email = etree.SubElement(root, "email")
        
        #print message['to']
        toAddress = etree.SubElement(email, "toAddress")
        toAddress.text = message['to']
        
        #print message['from']
        fromAddress = etree.SubElement(email, "fromAddress")
        fromAddress.text = message['from']
        
        print message['subject']
        subject = etree.SubElement(email, "subject")
        subject.text = message['subject']
        
        
        body = etree.SubElement(email, "body")
        body.text = "no body found"
        if message.is_multipart():
            for part in message.walk():
                if part.get_content_type() == 'text/plain':
                    #print part.get_payload()
                    body.text = part.get_payload()
        else:
            body.text = message.get_payload()
    #print etree.tostring(root, pretty_print=True)
    
    #write xml to file
    try:
        print filename
        f = open(filename, "w")
        f.writelines(etree.tostring(root, pretty_print=True))
    except IOError,e:
        print e
    finally:
        try: 
            f.close()
        except: 
            pass    # can't do anything if close throws
    
    pop_conn.quit() # will delete emails if marked for deletion

if __name__ == "__main__":
    main(sys.argv[4])
