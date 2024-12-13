/*swapi_admin_ops.get_product_lists_for_groid input/output tests*/
DECLARE
   participant_id1 groups.id%TYPE := 'E40F4C0E27162122E0436803150ADB5C'; -- ADMINAPIBANK01
   participant_id2 groups.id%TYPE := 'E40F4C0E272F2122E0436803150ADB5C'; -- ADMINAPIBANK02
   failed_list     VARCHAR2(1000) := '';
   error_log       CLOB := 'Error Log' || chr(13) || chr(10);
   failed_flag     VARCHAR2(1) := 'F';
   test_source     VARCHAR2(100) := 'DB_API_TEST';

   c_procname CONSTANT VARCHAR(30) := 'get_product_lists_for_groid';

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
   /*get_product_lists_for_groid test*/
   DECLARE
      get_product_lists_fr_groid_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Query>ReturnProductLists</Query></ParticipantInfoQuery>';
      get_product_lists_fr_groid_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><ProductLists><ProductList>Product List 01</ProductList><ProductList>Product List 02</ProductList><ProductList>Product List 03</ProductList><ProductList>Product List 04</ProductList><ProductList>Product List 05</ProductList><ProductList>Product List 06</ProductList><ProductList>Product List 07</ProductList><ProductList>Product List 08</ProductList><ProductList>Product List 09</ProductList><ProductList>Product List 10</ProductList></ProductLists></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_product_lists_for_groid'
              ,test_input       => get_product_lists_fr_groid_in
              ,test_participant => participant_id1
              ,test_expected    => get_product_lists_fr_groid_ok);
   END;
   /*get_product_lists_for_groid test with participant that has no product lists test*/
   DECLARE
      get_product_lists_fr_groid_in CLOB := '<?xml version = "1.0"?><ParticipantInfoQuery><Query>ReturnProductLists</Query></ParticipantInfoQuery>';
      get_product_lists_fr_groid_ok CLOB := '<?xml version = "1.0"?><ParticipantInfoData><ProductLists></ProductLists></ParticipantInfoData>';
   BEGIN
      run_test(test_name        => 'get_product_lists_for_groid test with participant that has no product lists'
              ,test_input       => get_product_lists_fr_groid_in
              ,test_participant => participant_id2
              ,test_expected    => get_product_lists_fr_groid_ok);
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
