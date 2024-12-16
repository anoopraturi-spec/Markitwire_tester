@echo off
rem Samchristopher -09-Aug-2012
CD
Setlocal EnableDelayedExpansion

rem *********Configuration **************
SET COMMUNITYFILE=%CD%\TESTCOMMUNITY.txt
SET LISTOFBANKS=A,B,C,D,E
SET STARTUSERNUMBER=1
SET ENDUSERNUMBER=5
SET USERRSHORTTypeCode=mapi
SET USERLONGTypeCode=matcherapi
SET RIGENV=tst02msv
SET QUERYFILENAME=create_a_user
rem *********Configuration **************

ECHO INFO	 :======================================	
Echo INFO    : Summary - %date% - %time%
Echo INFO    : CREATE USER -  BAT FILE
ECHO INFO	 :======================================	

SET /P SINPUT=Have you read the readme.txt file Y/N? 
If %SINPUT%==Y (
GoTo:process
)Else (
echo "Sorry can't Proceed" 
Pause 
goto:eof
) 

:process

Echo INFO    : Please wait....
FOR /F %%X IN (%COMMUNITYFILE%) DO (
	SET SCOMMUNITY=%%X
	echo **************!SCOMMUNITY!************************ started >> C:\temp\CreateUserLog.txt
	FOR %%B IN (%LISTOFBANKS%) DO (
		FOR /l %%U IN (%STARTUSERNUMBER%,1,%ENDUSERNUMBER%) DO (
			SET	SBANK=bank%%B
			SET SSHORTNAME=!SCOMMUNITY!BK%%B
			SET SUSERNAME=!SCOMMUNITY!!SBANK!%USERRSHORTTypeCode%%%U
			SET SFULLNAME=!SCOMMUNITY!!SBANK!%USERLONGTypeCode%%%U
			SET SQLQUERY=sqlplus swrobot/swrobot@%RIGENV% @%QUERYFILENAME% !SSHORTNAME! !SUSERNAME! !SFULLNAME!
REM			echo !SQLQUERY! >> C:\temp\CreateUserLog.txt
			!SQLQUERY! >> C:\temp\CreateUserLog.txt
			echo completed  !SUSERNAME!
		)
	)
	echo **************!SCOMMUNITY!**************************Completed >> C:\temp\CreateUserLog.txt
)
echo "Completed sucessfully"
Pause 

