from datetime import datetime 

def generateNamespace(bic):
	s=set(range(1,6))
	import random
	hostnum=str(random.choice(list(s)))
	month = str(datetime.now().strftime('%m'))
	year = str(datetime.now().strftime('%y'))
	if bic[:-1] in 'R':
		letype = bic[-7:]
		print 'letype is', letype
	else:
		letype=bic[-6:]
		#print 'letype is', letype
	for s in letype.split("LE"):
		if "BR" in s:
			letype = 'R' + letype[-2:]
		else:   
			letype = letype[:1] + letype[-2:]     
	usinamespace = '10' + hostnum + letype + month + year
	print 'namespace is', usinamespace
	return usinamespace


