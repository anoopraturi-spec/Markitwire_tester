@echo off
CD

set /p dbname="Enter DB Name e.g TST04MSV-"
set /p Participantname="Enter Participantname e.g DPC060bankA-"
set /p shortcode="Enter shortcode Name e.g dapi-"
set /p userlongcode="Enter userlongcode Name e.g dealerapi-"
set /p numberofusers="Number of users to be created e.g 10-"


echo please wait for few minutes. DONT CLOSE THIS WINDOW

sqlplus swrobot/swrobot@%dbname% @create_N_user %Participantname% %shortcode% %userlongcode% %numberofusers%


pause