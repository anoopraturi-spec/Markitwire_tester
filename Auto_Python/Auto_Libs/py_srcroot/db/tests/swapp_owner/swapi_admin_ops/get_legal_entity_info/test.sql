/*swapi_admin_ops.get_legal_entity_info input/output tests*/
DECLARE
   participant_id1 groups.id%TYPE := 'E40F4C0E27162122E0436803150ADB5C'; -- ADMINAPIBANK01
   participant_id2 groups.id%TYPE := 'E40F4C0E272F2122E0436803150ADB5C'; -- ADMINAPIBANK02
   failed_list     VARCHAR2(1000) := '';
   error_log       CLOB := 'Error Log' || chr(13) || chr(10);
   failed_flag     VARCHAR2(1) := 'F';
   test_source     VARCHAR2(100) := 'DB_API_TEST';

   c_procname CONSTANT VARCHAR(30) := 'get_legal_entity_info';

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
   /*get_legal_entity_info test*/
   DECLARE
      get_legal_entity_info_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><LegalEntity>ADMINLE01</LegalEntity><Query>ReturnLegalEntityInfo</Query></ParticipantInfoQuery>';
      get_legal_entity_info_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><LegalEntities><LegalEntity><Name>ADMINLE01</Name><Status><IsActive>T</IsActive><IsHidden>F</IsHidden></Status><ShortName>ALE01</ShortName><FullLegalName>ADMIN LEGAL ENTITY 01</FullLegalName><BIC>ADMLE01</BIC><Description>LE 123</Description><ContactName>My name is</ContactName><Telephone>123</Telephone><CountryOfIncorporation>AF</CountryOfIncorporation><DefaultLE>F</DefaultLE></LegalEntity></LegalEntities></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_legal_entity_info'
              ,test_input       => get_legal_entity_info_in
              ,test_participant => participant_id1
              ,test_expected    => get_legal_entity_info_ok);
   END;
   /*get_legal_entity_info input blank test*/
   DECLARE
      get_legal_entity_info_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><LegalEntity></LegalEntity><Query>ReturnLegalEntityInfo</Query></ParticipantInfoQuery>';
      get_legal_entity_info_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><LegalEntities><LegalEntity><Name></Name><Status><Error>LegalEntityDoesNotExist</Error></Status></LegalEntity></LegalEntities></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_legal_entity_info input blank'
              ,test_input       => get_legal_entity_info_in
              ,test_participant => participant_id1
              ,test_expected    => get_legal_entity_info_ok);
   END;
   /*get_legal_entity_info input too long (over 160) test*/
   DECLARE
      get_legal_entity_info_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><LegalEntity>ADMINLE012ADMINLE012ADMINLE012ADMINLE012ADMINLE012ADMINLE012ADMINLE012ADMINLE012ADMINLE012ADMINLE012ADMINLE012ADMINLE012ADMINLE012ADMINLE012ADMINLE012ADMINLE012ADMINLE012</LegalEntity><Query>ReturnLegalEntityInfo</Query></ParticipantInfoQuery>';
      get_legal_entity_info_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><LegalEntities><LegalEntity><Name>ADMINLE012ADMINLE012ADMINLE012ADMINLE012ADMINLE012ADMINLE012ADMINLE012ADMINLE012ADMINLE012ADMINLE012ADMINLE012ADMINLE012ADMINLE012ADMINLE012ADMINLE012ADMINLE012ADMINLE012</Name><Status><Error>LegalEntityNameTooLong</Error></Status></LegalEntity></LegalEntities></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_legal_entity_info input too long (over 160)'
              ,test_input       => get_legal_entity_info_in
              ,test_participant => participant_id1
              ,test_expected    => get_legal_entity_info_ok);
   END;
   /*get_legal_entity_info input does not exist test*/
   DECLARE
      get_legal_entity_info_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><LegalEntity>FakeLEInput</LegalEntity><Query>ReturnLegalEntityInfo</Query></ParticipantInfoQuery>';
      get_legal_entity_info_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><LegalEntities><LegalEntity><Name>FakeLEInput</Name><Status><Error>LegalEntityDoesNotExist</Error></Status></LegalEntity></LegalEntities></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_legal_entity_info input does not exist'
              ,test_input       => get_legal_entity_info_in
              ,test_participant => participant_id1
              ,test_expected    => get_legal_entity_info_ok);
   END;
   /*get_legal_entity_info input from another Participant test*/
   DECLARE
      get_legal_entity_info_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><LegalEntity>ADMIN03LE01</LegalEntity><Query>ReturnLegalEntityInfo</Query></ParticipantInfoQuery>';
      get_legal_entity_info_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><LegalEntities><LegalEntity><Name>ADMIN03LE01</Name><Status><Error>LegalEntityDoesNotExist</Error></Status></LegalEntity></LegalEntities></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_legal_entity_info input from another Participant'
              ,test_input       => get_legal_entity_info_in
              ,test_participant => participant_id1
              ,test_expected    => get_legal_entity_info_ok);
   END;
   /*get_legal_entity_info input just spaces test*/
   DECLARE
      get_legal_entity_info_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><LegalEntity>   </LegalEntity><Query>ReturnLegalEntityInfo</Query></ParticipantInfoQuery>';
      get_legal_entity_info_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><LegalEntities><LegalEntity><Name>   </Name><Status><Error>LegalEntityDoesNotExist</Error></Status></LegalEntity></LegalEntities></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_legal_entity_info input just spaces'
              ,test_input       => get_legal_entity_info_in
              ,test_participant => participant_id1
              ,test_expected    => get_legal_entity_info_ok);
   END;
   /*get_legal_entity_info input tag missing test*/
   DECLARE
      get_legal_entity_info_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Query>ReturnLegalEntityInfo</Query></ParticipantInfoQuery>';
      get_legal_entity_info_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><LegalEntities><LegalEntity><Name></Name><Status><Error>LegalEntityDoesNotExist</Error></Status></LegalEntity></LegalEntities></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_legal_entity_info input tag missing'
              ,test_input       => get_legal_entity_info_in
              ,test_participant => participant_id1
              ,test_expected    => get_legal_entity_info_ok);
   END;
   /*get_legal_entity_info input leading spaces test*/
   DECLARE
      get_legal_entity_info_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><LegalEntity>   ADMINLE01</LegalEntity><Query>ReturnLegalEntityInfo</Query></ParticipantInfoQuery>';
      get_legal_entity_info_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><LegalEntities><LegalEntity><Name>   ADMINLE01</Name><Status><Error>LegalEntityDoesNotExist</Error></Status></LegalEntity></LegalEntities></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_legal_entity_info input leading spaces'
              ,test_input       => get_legal_entity_info_in
              ,test_participant => participant_id1
              ,test_expected    => get_legal_entity_info_ok);
   END;
   /*get_legal_entity_info input trailing spaces test*/
   DECLARE
      get_legal_entity_info_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><LegalEntity>ADMINLE01   </LegalEntity><Query>ReturnLegalEntityInfo</Query></ParticipantInfoQuery>';
      get_legal_entity_info_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><LegalEntities><LegalEntity><Name>ADMINLE01   </Name><Status><Error>LegalEntityDoesNotExist</Error></Status></LegalEntity></LegalEntities></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_legal_entity_info input trailing spaces'
              ,test_input       => get_legal_entity_info_in
              ,test_participant => participant_id1
              ,test_expected    => get_legal_entity_info_ok);
   END;
   /*get_legal_entity_info More than one input test*/
   DECLARE
      get_legal_entity_info_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><LegalEntity>ADMINLE01</LegalEntity><LegalEntity>ADMINLE02</LegalEntity><Query>ReturnLegalEntityInfo</Query></ParticipantInfoQuery>';
      get_legal_entity_info_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><LegalEntities><LegalEntity><Name>ADMINLE01</Name><Status><IsActive>T</IsActive><IsHidden>F</IsHidden></Status><ShortName>ALE01</ShortName><FullLegalName>ADMIN LEGAL ENTITY 01</FullLegalName><BIC>ADMLE01</BIC><Description>LE 123</Description><ContactName>My name is</ContactName><Telephone>123</Telephone><CountryOfIncorporation>AF</CountryOfIncorporation><DefaultLE>F</DefaultLE></LegalEntity></LegalEntities></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_legal_entity_info More than one input'
              ,test_input       => get_legal_entity_info_in
              ,test_participant => participant_id1
              ,test_expected    => get_legal_entity_info_ok);
   END;
   /*get_legal_entity_info Input disabled legal entity test*/
   DECLARE
      get_legal_entity_info_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><LegalEntity>ADMINLE10</LegalEntity><Query>ReturnLegalEntityInfo</Query></ParticipantInfoQuery>';
      get_legal_entity_info_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><LegalEntities><LegalEntity><Status><Error>LegalEntityDoesNotExist</Error></Status><LegalEntity>ADMINLE10</LegalEntity></LegalEntity></LegalEntities></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_legal_entity_info Input disabled legal entity'
              ,test_input       => get_legal_entity_info_in
              ,test_participant => participant_id1
              ,test_expected    => get_legal_entity_info_ok);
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
