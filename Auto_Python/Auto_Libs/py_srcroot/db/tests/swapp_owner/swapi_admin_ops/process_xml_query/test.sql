/*swapi_admin_ops.process_xml_query tests*/
DECLARE
   participant_id1 groups.id%TYPE := 'E40F4C0E27162122E0436803150ADB5C'; -- ADMINAPIBANK01
   participant_id2 groups.id%TYPE := 'E40F4C0E272F2122E0436803150ADB5C'; -- ADMINAPIBANK02
   failed_list     VARCHAR2(1000) := '';
   error_log       CLOB := 'Error Log' || chr(13) || chr(10);
   failed_flag     VARCHAR2(1) := 'F';
   test_source     VARCHAR2(100) := 'DB_API_TEST';

   c_procname CONSTANT VARCHAR(30) := 'process_xml_query';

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

   /*Some tests purposly invoke errors in order to satisfy the test*/
   /*process_xml_query invalid XML test*/
   DECLARE
      process_xml_query_in  CLOB := 'Invalid xml<><><><><><';
      process_xml_query_ok  CLOB := 'ORA-31011: XML parsing failed...';
      process_xml_query_out CLOB;
      test_name             VARCHAR(30) := 'process_xml_query invalid XML';
      correct_error EXCEPTION;
      PRAGMA EXCEPTION_INIT(correct_error, -31011);
   BEGIN
   
      swapi_admin_ops.process_xml_query(xml_clob_in       => process_xml_query_in
                                       ,participant_id_in => participant_id1
                                       ,xml_out           => process_xml_query_out); --Procedure to be tested
   
      /*If no error is returned, log the output because an error was expected*/
      log_test_error(aiv_test_name             => test_name
                    ,aicl_test_input           => process_xml_query_in
                    ,aicl_test_expected_output => process_xml_query_ok
                    ,aicl_test_actual_output   => process_xml_query_out);
   
   EXCEPTION
      WHEN correct_error THEN
         dbms_output.put_line(test_name || ' Passed' || chr(13) ||
                              chr(10));
      WHEN OTHERS THEN
         log_test_error(aiv_test_name             => test_name
                       ,aicl_test_input           => process_xml_query_in
                       ,aicl_test_expected_output => process_xml_query_ok
                       ,aicl_test_actual_output   => SQLERRM);
   END;

   /*process_xml_query XML NULL test*/
   DECLARE
      process_xml_query_in  CLOB := '';
      process_xml_query_ok  CLOB := 'ORA-20760: swapi_admin_ops : process_xml_query : Inbound XML cannot be NULL';
      process_xml_query_out CLOB;
      test_name             VARCHAR(30) := 'process_xml_query XML NULL';
      correct_error EXCEPTION;
      PRAGMA EXCEPTION_INIT(correct_error, -20760);
   BEGIN
   
      swapi_admin_ops.process_xml_query(xml_clob_in       => process_xml_query_in
                                       ,participant_id_in => participant_id1
                                       ,xml_out           => process_xml_query_out); --Procedure to be tested
   
      /*If no error is returned, log the output because an error was expected*/
      log_test_error(aiv_test_name             => test_name
                    ,aicl_test_input           => process_xml_query_in
                    ,aicl_test_expected_output => process_xml_query_ok
                    ,aicl_test_actual_output   => process_xml_query_out);
   
   EXCEPTION
      WHEN correct_error THEN
         dbms_output.put_line(test_name || ' Passed' || chr(13) ||
                              chr(10));
      WHEN OTHERS THEN
         log_test_error(aiv_test_name             => test_name
                       ,aicl_test_input           => process_xml_query_in
                       ,aicl_test_expected_output => process_xml_query_ok
                       ,aicl_test_actual_output   => SQLERRM);
   END;

   /*process_xml_query XML NO PID test*/
   DECLARE
      process_xml_query_in  CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>USR01</User><User>FULLUSR01</User></Users><Query>ReturnBooksBooklistsForUsers</Query></ParticipantInfoQuery>';
      process_xml_query_ok  CLOB := 'ORA-20765: swapi_admin_ops : process_xml_query : Invalid Participant ID';
      process_xml_query_out CLOB;
      test_name             VARCHAR(30) := 'process_xml_query XML NO PID';
      correct_error EXCEPTION;
      PRAGMA EXCEPTION_INIT(correct_error, -20765);
   BEGIN
   
      swapi_admin_ops.process_xml_query(xml_clob_in       => process_xml_query_in
                                       ,participant_id_in => ''
                                       ,xml_out           => process_xml_query_out); --Procedure to be tested
   
      /*If no error is returned, log the output because an error was expected*/
      log_test_error(aiv_test_name             => test_name
                    ,aicl_test_input           => process_xml_query_in
                    ,aicl_test_expected_output => process_xml_query_ok
                    ,aicl_test_actual_output   => process_xml_query_out);
   
   EXCEPTION
      WHEN correct_error THEN
         dbms_output.put_line(test_name || ' Passed' || chr(13) ||
                              chr(10));
      WHEN OTHERS THEN
         log_test_error(aiv_test_name             => test_name
                       ,aicl_test_input           => process_xml_query_in
                       ,aicl_test_expected_output => process_xml_query_ok
                       ,aicl_test_actual_output   => SQLERRM);
   END;

   /*process_xml_query Short PID test*/
   DECLARE
      process_xml_query_in  CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>USR01</User><User>FULLUSR01</User></Users><Query>ReturnBooksBooklistsForUsers</Query></ParticipantInfoQuery>';
      process_xml_query_ok  CLOB := 'ORA-20765: swapi_admin_ops : process_xml_query : Invalid Participant ID';
      process_xml_query_out CLOB;
      test_name             VARCHAR(30) := 'process_xml_query Short PID';
      correct_error EXCEPTION;
      PRAGMA EXCEPTION_INIT(correct_error, -20765);
   BEGIN
   
      swapi_admin_ops.process_xml_query(xml_clob_in       => process_xml_query_in
                                       ,participant_id_in => 'E40F4C0E'
                                       ,xml_out           => process_xml_query_out); --Procedure to be tested
   
      /*If no error is returned, log the output because an error was expected*/
      log_test_error(aiv_test_name             => test_name
                    ,aicl_test_input           => process_xml_query_in
                    ,aicl_test_expected_output => process_xml_query_ok
                    ,aicl_test_actual_output   => process_xml_query_out);
   
   EXCEPTION
      WHEN correct_error THEN
         dbms_output.put_line(test_name || ' Passed' || chr(13) ||
                              chr(10));
      WHEN OTHERS THEN
         log_test_error(aiv_test_name             => test_name
                       ,aicl_test_input           => process_xml_query_in
                       ,aicl_test_expected_output => process_xml_query_ok
                       ,aicl_test_actual_output   => SQLERRM);
   END;
   
   /*process_xml_query long PID test*/
   DECLARE
      process_xml_query_in  CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>USR01</User><User>FULLUSR01</User></Users><Query>ReturnBooksBooklistsForUsers</Query></ParticipantInfoQuery>';
      process_xml_query_ok  CLOB := 'ORA-20765: swapi_admin_ops : process_xml_query : Invalid Participant ID';
      process_xml_query_out CLOB;
      test_name             VARCHAR(30) := 'process_xml_query long PID';
      correct_error EXCEPTION;
      PRAGMA EXCEPTION_INIT(correct_error, -20765);
   BEGIN
   
      swapi_admin_ops.process_xml_query(xml_clob_in       => process_xml_query_in
                                       ,participant_id_in => 'E40F4C0E27162122E0436803150ADB5CE40F4C0E27162122E0436803150ADB5CE40F4C0E27162122E0436803150ADB5CE40F4C0E27162122E0436803150ADB5CE40F4C0E27162122E0436803150ADB5CE40F4C0E27162122E0436803150ADB5CE40F4C0E27162122E0436803150ADB5CE40F4C0E27162122E0436803150ADB5CE40F4C0E27162122E0436803150ADB5CE40F4C0E27162122E0436803150ADB5CE40F4C0E27162122E0436803150ADB5CE40F4C0E27162122E0436803150ADB5CE40F4C0E27162122E0436803150ADB5CE40F4C0E27162122E0436803150ADB5C'
                                       ,xml_out           => process_xml_query_out); --Procedure to be tested
   
      /*If no error is returned, log the output because an error was expected*/
      log_test_error(aiv_test_name             => test_name
                    ,aicl_test_input           => process_xml_query_in
                    ,aicl_test_expected_output => process_xml_query_ok
                    ,aicl_test_actual_output   => process_xml_query_out);
   
   EXCEPTION
      WHEN correct_error THEN
         dbms_output.put_line(test_name || ' Passed' || chr(13) ||
                              chr(10));
      WHEN OTHERS THEN
         log_test_error(aiv_test_name             => test_name
                       ,aicl_test_input           => process_xml_query_in
                       ,aicl_test_expected_output => process_xml_query_ok
                       ,aicl_test_actual_output   => SQLERRM);
   END;

   /*process_xml_query invalid query test*/
   DECLARE
      process_xml_query_in  CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>USR01</User><User>FULLUSR01</User></Users><Query>SomeInvalidQuery</Query></ParticipantInfoQuery>';
      process_xml_query_ok  CLOB := 'ORA-20763: swapi_admin_ops : process_xml_query : Invalid Query in XML file';
      process_xml_query_out CLOB;
      test_name             VARCHAR(30) := 'process_xml_query invalidQuery';
      correct_error EXCEPTION;
      PRAGMA EXCEPTION_INIT(correct_error, -20763);
   BEGIN
   
      swapi_admin_ops.process_xml_query(xml_clob_in       => process_xml_query_in
                                       ,participant_id_in => participant_id1
                                       ,xml_out           => process_xml_query_out); --Procedure to be tested
   
      /*If no error is returned, log the output because an error was expected*/
      log_test_error(aiv_test_name             => test_name
                    ,aicl_test_input           => process_xml_query_in
                    ,aicl_test_expected_output => process_xml_query_ok
                    ,aicl_test_actual_output   => process_xml_query_out);
   
   EXCEPTION
      WHEN correct_error THEN
         dbms_output.put_line(test_name || ' Passed' || chr(13) ||
                              chr(10));
      WHEN OTHERS THEN
         log_test_error(aiv_test_name             => test_name
                       ,aicl_test_input           => process_xml_query_in
                       ,aicl_test_expected_output => process_xml_query_ok
                       ,aicl_test_actual_output   => SQLERRM);
   END;
   
   /*process_xml_query no query test*/
   DECLARE
      process_xml_query_in  CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>USR01</User><User>FULLUSR01</User></Users><Query></Query></ParticipantInfoQuery>';
      process_xml_query_ok  CLOB := 'ORA-20763: swapi_admin_ops : process_xml_query : Invalid Query in XML file';
      process_xml_query_out CLOB;
      test_name             VARCHAR(30) := 'process_xml_query no query';
      correct_error EXCEPTION;
      PRAGMA EXCEPTION_INIT(correct_error, -20763);
   BEGIN
   
      swapi_admin_ops.process_xml_query(xml_clob_in       => process_xml_query_in
                                       ,participant_id_in => participant_id1
                                       ,xml_out           => process_xml_query_out); --Procedure to be tested
   
      /*If no error is returned, log the output because an error was expected*/
      log_test_error(aiv_test_name             => test_name
                    ,aicl_test_input           => process_xml_query_in
                    ,aicl_test_expected_output => process_xml_query_ok
                    ,aicl_test_actual_output   => process_xml_query_out);
   
   EXCEPTION
      WHEN correct_error THEN
         dbms_output.put_line(test_name || ' Passed' || chr(13) ||
                              chr(10));
      WHEN OTHERS THEN
         log_test_error(aiv_test_name             => test_name
                       ,aicl_test_input           => process_xml_query_in
                       ,aicl_test_expected_output => process_xml_query_ok
                       ,aicl_test_actual_output   => SQLERRM);
   END;
   
   /*process_xml_query no query tag test*/
   DECLARE
      process_xml_query_in  CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>USR01</User><User>FULLUSR01</User></Users></ParticipantInfoQuery>';
      process_xml_query_ok  CLOB := 'ORA-20764: swapi_admin_ops : process_xml_query : Query tag missing in XML file';
      process_xml_query_out CLOB;
      test_name             VARCHAR(30) := 'process_xml_query no query tag';
      correct_error EXCEPTION;
      PRAGMA EXCEPTION_INIT(correct_error, -20764);
   BEGIN
   
      swapi_admin_ops.process_xml_query(xml_clob_in       => process_xml_query_in
                                       ,participant_id_in => participant_id1
                                       ,xml_out           => process_xml_query_out); --Procedure to be tested
   
      /*If no error is returned, log the output because an error was expected*/
      log_test_error(aiv_test_name             => test_name
                    ,aicl_test_input           => process_xml_query_in
                    ,aicl_test_expected_output => process_xml_query_ok
                    ,aicl_test_actual_output   => process_xml_query_out);
   
   EXCEPTION
      WHEN correct_error THEN
         dbms_output.put_line(test_name || ' Passed' || chr(13) ||
                              chr(10));
      WHEN OTHERS THEN
         log_test_error(aiv_test_name             => test_name
                       ,aicl_test_input           => process_xml_query_in
                       ,aicl_test_expected_output => process_xml_query_ok
                       ,aicl_test_actual_output   => SQLERRM);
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
