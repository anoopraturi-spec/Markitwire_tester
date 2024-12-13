/*swapi_admin_ops.get_legal_entities_for_users input/output tests*/
DECLARE
   participant_id1 groups.id%TYPE := 'E40F4C0E27162122E0436803150ADB5C'; -- ADMINAPIBANK01
   participant_id2 groups.id%TYPE := 'E40F4C0E272F2122E0436803150ADB5C'; -- ADMINAPIBANK02
   failed_list     VARCHAR2(1000) := '';
   error_log       CLOB := 'Error Log' || chr(13) || chr(10);
   failed_flag     VARCHAR2(1) := 'F';
   test_source     VARCHAR2(100) := 'DB_API_TEST';

   c_procname CONSTANT VARCHAR(30) := 'get_legal_entities_for_users';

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
   /*get_legal_entities_for_users test*/
   DECLARE
      get_legalentities_forusers_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>FULLUSR05</User><User>FULLUSR04</User></Users><Query>ReturnLegalEntitiesForUsers</Query></ParticipantInfoQuery>';
      get_legalentities_forusers_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><Users><User><Name>FULLUSR05</Name><Status><IsActive>True</IsActive><IsHidden>True</IsHidden></Status><LegalEntities><LegalEntity>ADMINLE01</LegalEntity><LegalEntity>ADMINLE02</LegalEntity><LegalEntity>ADMINLE03</LegalEntity><LegalEntity>ADMINLE04</LegalEntity><LegalEntity>ADMINLE05</LegalEntity></LegalEntities></User><User><Name>FULLUSR04</Name><Status><IsActive>True</IsActive><IsHidden>True</IsHidden></Status><LegalEntities><LegalEntity>ADMINLE01</LegalEntity><LegalEntity>ADMINLE03</LegalEntity><LegalEntity>ADMINLE05</LegalEntity></LegalEntities></User></Users></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_legal_entities_for_users'
              ,test_input       => get_legalentities_forusers_in
              ,test_participant => participant_id1
              ,test_expected    => get_legalentities_forusers_ok);
   END;
   /*get_legal_entities_for_users input blank (for the first user) test*/
   DECLARE
      get_legalentities_forusers_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User></User><User>FULLUSR03</User></Users><Query>ReturnLegalEntitiesForUsers</Query></ParticipantInfoQuery>';
      get_legalentities_forusers_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><Users><User><Name>FULLUSR03</Name><Status><IsActive>True</IsActive><IsHidden>True</IsHidden></Status><LegalEntities><LegalEntity>ADMINLE03</LegalEntity></LegalEntities></User></Users></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_legal_entities_for_users input blank (for the first user)'
              ,test_input       => get_legalentities_forusers_in
              ,test_participant => participant_id1
              ,test_expected    => get_legalentities_forusers_ok);
   END;
   /*get_legal_entities_for_users input blank (for all users) test*/
   DECLARE
      get_legalentities_forusers_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User></User><User></User></Users><Query>ReturnLegalEntitiesForUsers</Query></ParticipantInfoQuery>';
      get_legalentities_forusers_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><Status><Error>NoUsersFoundInXML</Error></Status><Users></Users></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_legal_entities_for_users input blank (for all users)'
              ,test_input       => get_legalentities_forusers_in
              ,test_participant => participant_id1
              ,test_expected    => get_legalentities_forusers_ok);
   END;
   /*get_legal_entities_for_users input too long (over 240) test*/
   DECLARE
      get_legalentities_forusers_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012</User><User>FULLUSR03</User></Users><Query>ReturnLegalEntitiesForUsers</Query></ParticipantInfoQuery>';
      get_legalentities_forusers_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><Users><User><Name>FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012FULLUSR012</Name><Status><Error>UserDoesNotExist</Error></Status></User><User><Name>FULLUSR03</Name><Status><IsActive>True</IsActive><IsHidden>True</IsHidden></Status><LegalEntities><LegalEntity>ADMINLE03</LegalEntity></LegalEntities></User></Users></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_legal_entities_for_users input too long (over 240)'
              ,test_input       => get_legalentities_forusers_in
              ,test_participant => participant_id1
              ,test_expected    => get_legalentities_forusers_ok);
   END;
   /*get_legal_entities_for_users input does not exist test*/
   DECLARE
      get_legalentities_forusers_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>NOTEXIST01</User><User>FULLUSR03</User></Users><Query>ReturnLegalEntitiesForUsers</Query></ParticipantInfoQuery>';
      get_legalentities_forusers_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><Users><User><Name>NOTEXIST01</Name><Status><Error>UserDoesNotExist</Error></Status></User><User><Name>FULLUSR03</Name><Status><IsActive>True</IsActive><IsHidden>True</IsHidden></Status><LegalEntities><LegalEntity>ADMINLE03</LegalEntity></LegalEntities></User></Users></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_legal_entities_for_users input does not exist'
              ,test_input       => get_legalentities_forusers_in
              ,test_participant => participant_id1
              ,test_expected    => get_legalentities_forusers_ok);
   END;
   /*get_legal_entities_for_users input from another Participant test*/
   DECLARE
      get_legalentities_forusers_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>ADMINAPIUser01</User><User>FULLUSR03</User></Users><Query>ReturnLegalEntitiesForUsers</Query></ParticipantInfoQuery>';
      get_legalentities_forusers_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><Users><User><Name>ADMINAPIUser01</Name><Status><Error>UserDoesNotExist</Error></Status></User><User><Name>FULLUSR03</Name><Status><IsActive>True</IsActive><IsHidden>True</IsHidden></Status><LegalEntities><LegalEntity>ADMINLE03</LegalEntity></LegalEntities></User></Users></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_legal_entities_for_users input from another Participant'
              ,test_input       => get_legalentities_forusers_in
              ,test_participant => participant_id1
              ,test_expected    => get_legalentities_forusers_ok);
   END;
   /*get_legal_entities_for_users input just spaces test*/
   DECLARE
      get_legalentities_forusers_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>   </User><User>   </User></Users><Query>ReturnLegalEntitiesForUsers</Query></ParticipantInfoQuery>';
      get_legalentities_forusers_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><Users><User><Name>   </Name><Status><Error>UserDoesNotExist</Error></Status></User><User><Name>   </Name><Status><Error>UserDoesNotExist</Error></Status></User></Users></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_legal_entities_for_users input just spaces'
              ,test_input       => get_legalentities_forusers_in
              ,test_participant => participant_id1
              ,test_expected    => get_legalentities_forusers_ok);
   END;
   /*get_legal_entities_for_users input tag missing test*/
   DECLARE
      get_legalentities_forusers_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users></Users><Query>ReturnLegalEntitiesForUsers</Query></ParticipantInfoQuery>';
      get_legalentities_forusers_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><Status><Error>NoUsersFoundInXML</Error></Status><Users></Users></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_legal_entities_for_users input tag missing'
              ,test_input       => get_legalentities_forusers_in
              ,test_participant => participant_id1
              ,test_expected    => get_legalentities_forusers_ok);
   END;
   /*get_legal_entities_for_users input leading spaces test*/
   DECLARE
      get_legalentities_forusers_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>   FULLUSR01</User><User>FULLUSR03</User></Users><Query>ReturnLegalEntitiesForUsers</Query></ParticipantInfoQuery>';
      get_legalentities_forusers_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><Users><User><Name>   FULLUSR01</Name><Status><Error>UserDoesNotExist</Error></Status></User><User><Name>FULLUSR03</Name><Status><IsActive>True</IsActive><IsHidden>True</IsHidden></Status><LegalEntities><LegalEntity>ADMINLE03</LegalEntity></LegalEntities></User></Users></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_legal_entities_for_users input leading spaces'
              ,test_input       => get_legalentities_forusers_in
              ,test_participant => participant_id1
              ,test_expected    => get_legalentities_forusers_ok);
   END;
   /*get_legal_entities_for_users input trailing spaces test*/
   DECLARE
      get_legalentities_forusers_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>FULLUSR01   </User><User>FULLUSR03</User></Users><Query>ReturnLegalEntitiesForUsers</Query></ParticipantInfoQuery>';
      get_legalentities_forusers_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><Users><User><Name>FULLUSR01   </Name><Status><Error>UserDoesNotExist</Error></Status></User><User><Name>FULLUSR03</Name><Status><IsActive>True</IsActive><IsHidden>True</IsHidden></Status><LegalEntities><LegalEntity>ADMINLE03</LegalEntity></LegalEntities></User></Users></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_legal_entities_for_users input trailing spaces'
              ,test_input       => get_legalentities_forusers_in
              ,test_participant => participant_id1
              ,test_expected    => get_legalentities_forusers_ok);
   END;
   /*get_legal_entities_for_users input that should return no results test*/
   DECLARE
      get_legalentities_forusers_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>USR01</User><User>FULLUSR03</User></Users><Query>ReturnLegalEntitiesForUsers</Query></ParticipantInfoQuery>';
      get_legalentities_forusers_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><Users><User><Name>USR01</Name><Status><IsActive>True</IsActive><IsHidden>True</IsHidden></Status><LegalEntities></LegalEntities></User><User><Name>FULLUSR03</Name><Status><IsActive>True</IsActive><IsHidden>True</IsHidden></Status><LegalEntities><LegalEntity>ADMINLE03</LegalEntity></LegalEntities></User></Users></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_legal_entities_for_users input that should return no results'
              ,test_input       => get_legalentities_forusers_in
              ,test_participant => participant_id1
              ,test_expected    => get_legalentities_forusers_ok);
   END;
   /*get_legal_entities_for_users input that should return no results for all users test*/
   DECLARE
      get_legalentities_forusers_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>USR01</User><User>USR02</User></Users><Query>ReturnLegalEntitiesForUsers</Query></ParticipantInfoQuery>';
      get_legalentities_forusers_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><Users><User><Name>USR01</Name><Status><IsActive>True</IsActive><IsHidden>True</IsHidden></Status><LegalEntities></LegalEntities></User><User><Name>USR02</Name><Status><IsActive>True</IsActive><IsHidden>True</IsHidden></Status><LegalEntities></LegalEntities></User></Users></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_legal_entities_for_users input that should return no results for all users'
              ,test_input       => get_legalentities_forusers_in
              ,test_participant => participant_id1
              ,test_expected    => get_legalentities_forusers_ok);
   END;
   /*get_legal_entities_for_users System default user input test*/
   DECLARE
      get_legalentities_forusers_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Users><User>ADMINAPIBK01_SYSTEM_DEFAULT_USER</User></Users><Query>ReturnLegalEntitiesForUsers</Query></ParticipantInfoQuery>';
      get_legalentities_forusers_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><Users><User><Name>ADMINAPIBK01_SYSTEM_DEFAULT_USER</Name><Status><Error>UserDoesNotExist</Error></Status></User></Users></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_legal_entities_for_users System default user input'
              ,test_input       => get_legalentities_forusers_in
              ,test_participant => participant_id1
              ,test_expected    => get_legalentities_forusers_ok);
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
