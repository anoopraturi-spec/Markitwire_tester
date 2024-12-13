/*swapi_admin_ops.get_le_le_trade_perms input/output tests*/
DECLARE
   participant_id1 groups.id%TYPE := 'E40F4C0E27162122E0436803150ADB5C'; -- ADMINAPIBANK01
   participant_id2 groups.id%TYPE := 'E40F4C0E272F2122E0436803150ADB5C'; -- ADMINAPIBANK02
   failed_list     VARCHAR2(1000) := '';
   error_log       CLOB := 'Error Log' || chr(13) || chr(10);
   failed_flag     VARCHAR2(1) := 'F';
   test_source     VARCHAR2(100) := 'DB_API_TEST';

   c_procname CONSTANT VARCHAR(30) := 'get_le_le_trade_perms';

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
   /*get_le_le_trade_perms test*/
   DECLARE
      get_le_le_trade_perms_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><LegalEntity>ADMINLE01</LegalEntity><Query>ReturnTradePermsForLE</Query></ParticipantInfoQuery>';
      get_le_le_trade_perms_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><LegalEntities><LegalEntity><Name>Banc of America Securities Ltd</Name></LegalEntity><LegalEntity><Name>Bank of America N.A.</Name></LegalEntity><LegalEntity><Name>Barclays Bank PLC (LE)</Name></LegalEntity><LegalEntity><Name>Barclays Bank Prime Broker</Name></LegalEntity><LegalEntity><Name>Barclays Bank Prime Broker X</Name></LegalEntity><LegalEntity><Name>ONBBbklegalentityANOCH</Name></LegalEntity><LegalEntity><Name>ONBBKLEAZ_RCP</Name></LegalEntity><LegalEntity><Name>SwapsWire Ltd (LE)</Name></LegalEntity></LegalEntities></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_le_le_trade_perms'
              ,test_input       => get_le_le_trade_perms_in
              ,test_participant => participant_id1
              ,test_expected    => get_le_le_trade_perms_ok);
   END;
   /*get_le_le_trade_perms test input blank*/
   DECLARE
      get_le_le_trade_perms_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><LegalEntity></LegalEntity><Query>ReturnTradePermsForLE</Query></ParticipantInfoQuery>';
      get_le_le_trade_perms_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><LegalEntities><LegalEntity><Name></Name><Status><Error>LegalEntityDoesNotExist</Error></Status></LegalEntity></LegalEntities></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_le_le_trade_perms input blank'
              ,test_input       => get_le_le_trade_perms_in
              ,test_participant => participant_id1
              ,test_expected    => get_le_le_trade_perms_ok);
   END;
   /*get_le_le_trade_perms test input too long (over 160)*/
   DECLARE
      get_le_le_trade_perms_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><LegalEntity>ADMINLE011ADMINLE011ADMINLE011ADMINLE011ADMINLE011ADMINLE011ADMINLE011ADMINLE011ADMINLE011ADMINLE011ADMINLE011ADMINLE011ADMINLE011ADMINLE011ADMINLE011ADMINLE011ADMINLE011</LegalEntity><Query>ReturnTradePermsForLE</Query></ParticipantInfoQuery>';
      get_le_le_trade_perms_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><LegalEntities><LegalEntity><Name>ADMINLE011ADMINLE011ADMINLE011ADMINLE011ADMINLE011ADMINLE011ADMINLE011ADMINLE011ADMINLE011ADMINLE011ADMINLE011ADMINLE011ADMINLE011ADMINLE011ADMINLE011ADMINLE011ADMINLE011</Name><Status><Error>LegalEntityTooLong</Error></Status></LegalEntity></LegalEntities></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_le_le_trade_perms input too long (over 160)'
              ,test_input       => get_le_le_trade_perms_in
              ,test_participant => participant_id1
              ,test_expected    => get_le_le_trade_perms_ok);
   END;
   /*get_le_le_trade_perms test input does not exist*/
   DECLARE
      get_le_le_trade_perms_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><LegalEntity>ThisLEIsNotReal23</LegalEntity><Query>ReturnTradePermsForLE</Query></ParticipantInfoQuery>';
      get_le_le_trade_perms_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><LegalEntities><LegalEntity><Name>ThisLEIsNotReal23</Name><Status><Error>LegalEntityDoesNotExist</Error></Status></LegalEntity></LegalEntities></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_le_le_trade_perms input does not exist'
              ,test_input       => get_le_le_trade_perms_in
              ,test_participant => participant_id1
              ,test_expected    => get_le_le_trade_perms_ok);
   END;
   /*get_le_le_trade_perms test input from another Participant*/
   DECLARE
      get_le_le_trade_perms_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><LegalEntity>ADMIN03LE01</LegalEntity><Query>ReturnTradePermsForLE</Query></ParticipantInfoQuery>';
      get_le_le_trade_perms_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><LegalEntities><LegalEntity><Name>ADMIN03LE01</Name><Status><Error>LegalEntityDoesNotExist</Error></Status></LegalEntity></LegalEntities></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_le_le_trade_perms input from another Participant'
              ,test_input       => get_le_le_trade_perms_in
              ,test_participant => participant_id1
              ,test_expected    => get_le_le_trade_perms_ok);
   END;
   /*get_le_le_trade_perms test input just spaces*/
   DECLARE
      get_le_le_trade_perms_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><LegalEntity>    </LegalEntity><Query>ReturnTradePermsForLE</Query></ParticipantInfoQuery>';
      get_le_le_trade_perms_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><LegalEntities><LegalEntity><Name>    </Name><Status><Error>LegalEntityDoesNotExist</Error></Status></LegalEntity></LegalEntities></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_le_le_trade_perms input just spaces'
              ,test_input       => get_le_le_trade_perms_in
              ,test_participant => participant_id1
              ,test_expected    => get_le_le_trade_perms_ok);
   END;
   /*get_le_le_trade_perms test input tag missing*/
   DECLARE
      get_le_le_trade_perms_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Query>ReturnTradePermsForLE</Query></ParticipantInfoQuery>';
      get_le_le_trade_perms_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><LegalEntities><LegalEntity><Name></Name><Status><Error>LegalEntityDoesNotExist</Error></Status></LegalEntity></LegalEntities></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_le_le_trade_perms input tag missing'
              ,test_input       => get_le_le_trade_perms_in
              ,test_participant => participant_id1
              ,test_expected    => get_le_le_trade_perms_ok);
   END;
   /*get_le_le_trade_perms test input leading spaces*/
   DECLARE
      get_le_le_trade_perms_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><LegalEntity>   ADMINLE01</LegalEntity><Query>ReturnTradePermsForLE</Query></ParticipantInfoQuery>';
      get_le_le_trade_perms_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><LegalEntities><LegalEntity><Name>   ADMINLE01</Name><Status><Error>LegalEntityDoesNotExist</Error></Status></LegalEntity></LegalEntities></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_le_le_trade_perms input leading spaces'
              ,test_input       => get_le_le_trade_perms_in
              ,test_participant => participant_id1
              ,test_expected    => get_le_le_trade_perms_ok);
   END;
   /*get_le_le_trade_perms test input trailing spaces*/
   DECLARE
      get_le_le_trade_perms_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><LegalEntity>ADMINLE01   </LegalEntity><Query>ReturnTradePermsForLE</Query></ParticipantInfoQuery>';
      get_le_le_trade_perms_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><LegalEntities><LegalEntity><Name>ADMINLE01   </Name><Status><Error>LegalEntityDoesNotExist</Error></Status></LegalEntity></LegalEntities></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_le_le_trade_perms input trailing spaces'
              ,test_input       => get_le_le_trade_perms_in
              ,test_participant => participant_id1
              ,test_expected    => get_le_le_trade_perms_ok);
   END;
   /*get_le_le_trade_perms test More than one input*/
   DECLARE
      get_le_le_trade_perms_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><LegalEntity>ADMINLE01</LegalEntity><LegalEntity>ADMINLE02</LegalEntity><Query>ReturnTradePermsForLE</Query></ParticipantInfoQuery>';
      get_le_le_trade_perms_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><LegalEntities><LegalEntity><Name>Banc of America Securities Ltd</Name></LegalEntity><LegalEntity><Name>Bank of America N.A.</Name></LegalEntity><LegalEntity><Name>Barclays Bank PLC (LE)</Name></LegalEntity><LegalEntity><Name>Barclays Bank Prime Broker</Name></LegalEntity><LegalEntity><Name>Barclays Bank Prime Broker X</Name></LegalEntity><LegalEntity><Name>ONBBbklegalentityANOCH</Name></LegalEntity><LegalEntity><Name>ONBBKLEAZ_RCP</Name></LegalEntity><LegalEntity><Name>SwapsWire Ltd (LE)</Name></LegalEntity></LegalEntities></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_le_le_trade_perms More than one input'
              ,test_input       => get_le_le_trade_perms_in
              ,test_participant => participant_id1
              ,test_expected    => get_le_le_trade_perms_ok);
   END;
   /*get_le_le_trade_perms test input that should return no results / empty*/
   DECLARE
      get_le_le_trade_perms_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><LegalEntity>ADMINLE02</LegalEntity><Query>ReturnTradePermsForLE</Query></ParticipantInfoQuery>';
      get_le_le_trade_perms_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><LegalEntities></LegalEntities></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_le_le_trade_perms input that should return no results / empty'
              ,test_input       => get_le_le_trade_perms_in
              ,test_participant => participant_id1
              ,test_expected    => get_le_le_trade_perms_ok);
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
