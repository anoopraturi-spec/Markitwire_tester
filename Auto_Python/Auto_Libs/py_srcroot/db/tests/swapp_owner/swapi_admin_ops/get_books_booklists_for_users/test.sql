/*swapi_admin_ops.get_books_booklists_for_users input/output tests*/
DECLARE
   participant_id1 groups.id%TYPE := 'E40F4C0E27162122E0436803150ADB5C'; -- ADMINAPIBANK01
   participant_id2 groups.id%TYPE := 'E40F4C0E272F2122E0436803150ADB5C'; -- ADMINAPIBANK02
   failed_list     VARCHAR2(1000) := '';
   error_log       CLOB := 'Error Log' || chr(13) || chr(10);
   failed_flag     VARCHAR2(1) := 'F';
   test_source VARCHAR2(100) := 'DB_API_TEST';
   
   c_procname CONSTANT VARCHAR(30) := 'get_books_booklists_for_users';

   /*PROC used to log errors into the swtest_owner.api_test_log table*/
   PROCEDURE log_test_error
   (
      aiv_test_name             IN VARCHAR2
     ,aicl_test_input           IN CLOB
     ,aicl_test_expected_output IN CLOB
     ,aicl_test_actual_output   IN CLOB
   ) IS
      v_api_err swtest_owner.api_error_log_ot;
      v_anydata anydata;
   BEGIN
      failed_list := failed_list || aiv_test_name || ' failed' ||
                     chr(13) || chr(10);
      dbms_output.put_line('----------' || chr(13) || chr(10));
      dbms_output.put_line(aiv_test_name || ' failed' || chr(13)||chr(10));
      dbms_output.put_line('Expected output:' || chr(13) || chr(10));
      dbms_output.put_line(aicl_test_expected_output || chr(13) ||chr(10));
      dbms_output.put_line('Actual output:' || chr(13) || chr(10));
      dbms_output.put_line(aicl_test_actual_output || chr(13) ||chr(10));
      dbms_output.put_line('----------' || chr(13) || chr(10));
   
      v_api_err := swtest_owner.api_error_log_ot(substr(aiv_test_name,1,50)
                                                   ,aicl_test_input
                                                   ,aicl_test_expected_output
                                                   ,aicl_test_actual_output);
      v_anydata := anydata.convertobject(v_api_err);
   
      --LOG TEST ERROR INTO TABLE
      swplog.error(msg_in          => aiv_test_name || ' failed'
                  ,logtableinfo_in => dba_utils_owner.log_logtableinfo_type(test_source
                                                                           ,v_anydata));
      failed_flag := 'T';
   END;

   /*PROC used for validating expected output and actual output*/
   PROCEDURE run_test
   (
      test_name        IN VARCHAR
     ,test_input       IN CLOB
     ,test_participant IN groups.id%TYPE
     ,test_expected    IN CLOB
   ) IS
      test_output CLOB;
   BEGIN
      swapi_admin_ops.process_xml_query(xml_clob_in       => test_input
                                       ,participant_id_in => test_participant
                                       ,xml_out           => test_output); --Procedure to be tested
      IF test_output = test_expected
      THEN
         dbms_output.put_line(test_name || ' Passed' || chr(13) ||
                              chr(10));
      ELSE
         log_test_error(aiv_test_name             => test_name
                       ,aicl_test_input           => test_input
                       ,aicl_test_expected_output => test_expected
                       ,aicl_test_actual_output   => test_output);
      END IF;
   EXCEPTION
      WHEN OTHERS THEN
         log_test_error(aiv_test_name             => test_name
                       ,aicl_test_input           => test_input
                       ,aicl_test_expected_output => test_expected
                       ,aicl_test_actual_output   => SQLERRM);
   END;

BEGIN
   --Logging SET PACKAGE & PROCEDURE
   swplog.entered('swapi_admin_ops', c_procname);
   /*get_books_booklists_for_users test*/
   DECLARE
      getbooks_booklistsforusers_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>USR01</User><User>FULLUSR01</User></Users><Query>ReturnBooksBooklistsForUsers</Query></ParticipantInfoQuery>';
      getbooks_booklistsforusers_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><Users><User><Name>USR01</Name><Booklists></Booklists><Books><Book>Book1</Book></Books></User><User><Name>FULLUSR01</Name><Booklists><Booklist>Booklist3</Booklist></Booklists><Books><Book>Book1</Book><Book>Book2</Book><Book>Book3</Book><Book>Book5</Book><Book>UnusedBook2</Book></Books></User></Users></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_books_booklists_for_users'
              ,test_input       => getbooks_booklistsforusers_in
              ,test_participant => participant_id1
              ,test_expected    => getbooks_booklistsforusers_ok);
   END;

   /*get_books_booklists_for_users input blank test*/
   DECLARE
      getbooks_booklistsforusers_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>USR01</User><User></User></Users><Query>ReturnBooksBooklistsForUsers</Query></ParticipantInfoQuery>';
      getbooks_booklistsforusers_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><Users><User><Name>USR01</Name><Booklists></Booklists><Books><Book>Book1</Book></Books></User><User><Status><Error>UsernameDoesNotExist</Error></Status><Name></Name></User></Users></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_books_booklists_for_users input blank'
              ,test_input       => getbooks_booklistsforusers_in
              ,test_participant => participant_id1
              ,test_expected    => getbooks_booklistsforusers_ok);
   END;
   /*get_books_booklists_for_users input too long (over 240) test*/
   DECLARE
      getbooks_booklistsforusers_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01</User><User>FULLUSR01</User></Users><Query>ReturnBooksBooklistsForUsers</Query></ParticipantInfoQuery>';
      getbooks_booklistsforusers_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><Users><User><Status><Error>UsernameTooLong</Error></Status><Name>USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01USR01</Name></User><User><Name>FULLUSR01</Name><Booklists><Booklist>Booklist3</Booklist></Booklists><Books><Book>Book1</Book><Book>Book2</Book><Book>Book3</Book><Book>Book5</Book><Book>UnusedBook2</Book></Books></User></Users></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_books_booklists_for_users input too long (over 240)'
              ,test_input       => getbooks_booklistsforusers_in
              ,test_participant => participant_id1
              ,test_expected    => getbooks_booklistsforusers_ok);
   END;
   /*get_books_booklists_for_users input does not exist test*/
   DECLARE
      getbooks_booklistsforusers_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>THISISAFAKEUSER45</User><User>FULLUSR01</User></Users><Query>ReturnBooksBooklistsForUsers</Query></ParticipantInfoQuery>';
      getbooks_booklistsforusers_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><Users><User><Status><Error>UsernameDoesNotExist</Error></Status><Name>THISISAFAKEUSER45</Name></User><User><Name>FULLUSR01</Name><Booklists><Booklist>Booklist3</Booklist></Booklists><Books><Book>Book1</Book><Book>Book2</Book><Book>Book3</Book><Book>Book5</Book><Book>UnusedBook2</Book></Books></User></Users></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_books_booklists_for_users input does not exist'
              ,test_input       => getbooks_booklistsforusers_in
              ,test_participant => participant_id1
              ,test_expected    => getbooks_booklistsforusers_ok);
   END;
   /*get_books_booklists_for_users input from another Participant test*/
   DECLARE
      getbooks_booklistsforusers_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>ADMINAPIUser02</User><User>FULLUSR01</User></Users><Query>ReturnBooksBooklistsForUsers</Query></ParticipantInfoQuery>';
      getbooks_booklistsforusers_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><Users><User><Status><Error>UsernameDoesNotExist</Error></Status><Name>ADMINAPIUser02</Name></User><User><Name>FULLUSR01</Name><Booklists><Booklist>Booklist3</Booklist></Booklists><Books><Book>Book1</Book><Book>Book2</Book><Book>Book3</Book><Book>Book5</Book><Book>UnusedBook2</Book></Books></User></Users></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_books_booklists_for_users input from another Participant'
              ,test_input       => getbooks_booklistsforusers_in
              ,test_participant => participant_id1
              ,test_expected    => getbooks_booklistsforusers_ok);
   END;
   /*get_books_booklists_for_users input just spaces test*/
   DECLARE
      getbooks_booklistsforusers_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>    </User><User>FULLUSR01</User></Users><Query>ReturnBooksBooklistsForUsers</Query></ParticipantInfoQuery>';
      getbooks_booklistsforusers_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><Users><User><Status><Error>UsernameDoesNotExist</Error></Status><Name>    </Name></User><User><Name>FULLUSR01</Name><Booklists><Booklist>Booklist3</Booklist></Booklists><Books><Book>Book1</Book><Book>Book2</Book><Book>Book3</Book><Book>Book5</Book><Book>UnusedBook2</Book></Books></User></Users></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_books_booklists_for_users input just spaces'
              ,test_input       => getbooks_booklistsforusers_in
              ,test_participant => participant_id1
              ,test_expected    => getbooks_booklistsforusers_ok);
   END;
   /*get_books_booklists_for_users input tag missing test*/
   DECLARE
      getbooks_booklistsforusers_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users></Users><Query>ReturnBooksBooklistsForUsers</Query></ParticipantInfoQuery>';
      getbooks_booklistsforusers_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><Status><Error>NoUsersFoundInXML</Error></Status></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_books_booklists_for_users input tag missing'
              ,test_input       => getbooks_booklistsforusers_in
              ,test_participant => participant_id1
              ,test_expected    => getbooks_booklistsforusers_ok);
   END;
   /*get_books_booklists_for_users input leading spaces test*/
   DECLARE
      getbooks_booklistsforusers_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>USR01</User><User>   FULLUSR01</User></Users><Query>ReturnBooksBooklistsForUsers</Query></ParticipantInfoQuery>';
      getbooks_booklistsforusers_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><Users><User><Name>USR01</Name><Booklists></Booklists><Books><Book>Book1</Book></Books></User><User><Status><Error>UsernameDoesNotExist</Error></Status><Name>   FULLUSR01</Name></User></Users></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_books_booklists_for_users input leading spaces'
              ,test_input       => getbooks_booklistsforusers_in
              ,test_participant => participant_id1
              ,test_expected    => getbooks_booklistsforusers_ok);
   END;
   /*get_books_booklists_for_users input trailing spaces test*/
   DECLARE
      getbooks_booklistsforusers_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>USR01</User><User>FULLUSR01   </User></Users><Query>ReturnBooksBooklistsForUsers</Query></ParticipantInfoQuery>';
      getbooks_booklistsforusers_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><Users><User><Name>USR01</Name><Booklists></Booklists><Books><Book>Book1</Book></Books></User><User><Status><Error>UsernameDoesNotExist</Error></Status><Name>FULLUSR01   </Name></User></Users></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_books_booklists_for_users input trailing spaces'
              ,test_input       => getbooks_booklistsforusers_in
              ,test_participant => participant_id1
              ,test_expected    => getbooks_booklistsforusers_ok);
   END;
   /*get_books_booklists_for_users input that should return no results in books/booklists test*/
   DECLARE
      getbooks_booklistsforusers_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>USR01</User><User>FULLUSR02</User></Users><Query>ReturnBooksBooklistsForUsers</Query></ParticipantInfoQuery>';
      getbooks_booklistsforusers_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><Users><User><Name>USR01</Name><Booklists></Booklists><Books><Book>Book1</Book></Books></User><User><Name>FULLUSR02</Name><Booklists></Booklists><Books></Books></User></Users></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_books_booklists_for_users input that should return no results in books/booklists'
              ,test_input       => getbooks_booklistsforusers_in
              ,test_participant => participant_id1
              ,test_expected    => getbooks_booklistsforusers_ok);
   END;
   /*get_books_booklists_for_users system default user input test*/
   DECLARE
      getbooks_booklistsforusers_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>ADMINAPIBK01_SYSTEM_DEFAULT_USER</User></Users><Query>ReturnBooksBooklistsForUsers</Query></ParticipantInfoQuery>';
      getbooks_booklistsforusers_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><Users><User><Status><Error>UsernameDoesNotExist</Error></Status><Name>ADMINAPIBK01_SYSTEM_DEFAULT_USER</Name></User></Users></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_books_booklists_for_users system default user input'
              ,test_input       => getbooks_booklistsforusers_in
              ,test_participant => participant_id1
              ,test_expected    => getbooks_booklistsforusers_ok);
   END;

   IF failed_flag = 'F'
   THEN
      NULL;
   ELSE
      swplog.exited;
      raise_application_error(-20001
                             ,'One or more tests failed:' || chr(13) ||
                              chr(10) || failed_list);
   END IF;
   swplog.exited;
END;
