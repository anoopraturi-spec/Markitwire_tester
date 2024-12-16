import os
import re
import codecs
import glob
import sys

functionNamepattern = re.compile('^(Private\s)?(Public\s)?(Function|Sub)(\s*?)(\S*?)(\s*?)\(')
endFunctionpattern = re.compile('^End (Function|Sub)')

patterns = ['\s+?Do While\s+.*?', 
			'\s+?Do Until\s+.*?', 
			'\s+?Loop While\s+.*?',
			'\s+?Loop Until\s+.*?',
			'\s+?While\s+.*?',
			'\s+?For\s+.*?', 
			'\s+?If\s+.*?',
			'\s+?ElseIf\s+.*?', 
			'\s+?(?!Select )Case\s+.*?',
			'.*?\s+Or\s+.*?', 
			'.*?(\s|\))+And\s+.*?']

directory = "..\\..\\Libraries\\"  #Sam- relative path is not working good in pywin while debugging
#directory="C:\\Perforce\\testing\\MarkitWire_QTP\\Libraries\\"

qflFileNames = []
for qflFile in glob.glob(directory + "*.qfl"):
	qflFileNames.append(qflFile)
	
fo = open("Cyclocomplexity.xls", "w")
fo.write("Filename\tFunction\tCyclocomplexity\n")

for qflFile in qflFileNames:
	print qflFile

	f  = codecs.open(qflFile, "r", encoding="utf-16")
	
	lines = f.readlines()

	currentFunction = ""

	cycloComplexity = {}

	def stripQuotedStrings(s):
		return re.sub('\".*?\"','',s)

	def stripComments(s):
		return re.sub('\'.*$','',s)

	for line in lines:
		lqs = stripQuotedStrings(line)
		ls  = stripComments(lqs)
		
		# see if this line is the start of a new function
		if functionNamepattern.match(ls):
			type = functionNamepattern.match(ls).group(3)
			currentFunction = functionNamepattern.match(line).group(5)
			cycloComplexity[currentFunction] = 1
		
		#if currentFunction == 'GetTransformFileFromDtd':
		for p in patterns:
			pn = re.compile(p, re.IGNORECASE)
			if pn.match(ls):
				count = len(pn.findall(ls))
				#print p + " " + ls + " count = " + str(count)
				if currentFunction != "":
					cycloComplexity[currentFunction] += count
		
		# If we got to the end of the function then clear the function name
		if endFunctionpattern.match(ls):
			currentFunction = ""
		
	f.close()	
	
	cycloKeys = cycloComplexity.keys()
	cycloKeys.sort()
	#code added to check the complexity for a single function via arguments
	if len(sys.argv)==2:
		for c in cycloKeys:
			if sys.argv[1].lower()==str(c).lower():
				print ""
				print  "CyC for %s=%s" % (sys.argv[1], str(cycloComplexity[c]))
				if (cycloComplexity[c])<=10:
					print "CyC Check Passed !"
				else:
					print "CyC Check Failed ! CyC should be <=10 " 
				exit()
		#worst case - if user provide invalid filename 			
		if 	qflFile==qflFileNames[len(qflFileNames)-1]:
			print ""
			print "!!!Please check your functionName!!!" 
	else:
		for c in cycloKeys:
			fo.write(qflFile.replace(directory, "") + "\t" + c + "\t" + str(cycloComplexity[c]) + "\n")
