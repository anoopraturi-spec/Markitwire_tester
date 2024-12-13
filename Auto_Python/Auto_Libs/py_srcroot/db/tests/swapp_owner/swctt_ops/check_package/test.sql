DECLARE

   TYPE results_tabtyp IS TABLE OF swlvp_ops.lvp_details_record;

   TYPE cred_trans_type_tabtyp IS TABLE OF credit_transaction_types.api_transaction_type%TYPE;

   c_rtg_mixed CONSTANT VARCHAR2(5) := 'Mixed';

   gv_suite_status VARCHAR2(1);
   gv_dump_output  BOOLEAN := TRUE;

   gc_failure CONSTANT VARCHAR2(1) := 'F';
   gc_success CONSTANT VARCHAR2(1) := 'S';

   PROCEDURE log_test_status
   (
      test_nos IN NUMBER
     ,status   IN VARCHAR2
     ,msg      IN VARCHAR2
     ,msg2     IN VARCHAR2 := NULL
   ) IS
   
   BEGIN
   
      dbms_output.put_line(rpad('*', 120, '*'));
      IF status = gc_failure
      THEN
         dbms_output.put_line(rpad('* FAILURE - test ' || test_nos
                                  ,119) || '*');
         gv_suite_status := gc_failure;
      ELSE
         dbms_output.put_line(rpad('* SUCCESS - test ' || test_nos
                                  ,119) || '*');
      END IF;
   
      dbms_output.put_line(rpad('* ' || upper(msg), 119) || '*');
   
      IF msg2 IS NOT NULL
      THEN
         dbms_output.put_line(rpad('* ' || upper(msg2), 119) || '*');
      END IF;
      dbms_output.put_line(rpad('*', 120, '*'));
      dbms_output.put_line(' ');
   END;

   PROCEDURE initialise IS
   BEGIN
      NULL;
   END;

   PROCEDURE teardown IS
   BEGIN
      NULL;
   END teardown;

   FUNCTION nos_list_entries(list_in IN VARCHAR2) RETURN NUMBER IS
      v_entry_count             NUMBER := 0;
      v_start_pos               NUMBER;
      v_next_list_seperator_pos NUMBER;
   BEGIN
      IF list_in IS NOT NULL
      THEN
         v_entry_count             := v_entry_count + 1;
         v_start_pos               := 1;
         v_next_list_seperator_pos := instr(substr(list_in
                                                  ,v_start_pos)
                                           ,';');
         WHILE v_next_list_seperator_pos > 0
               AND v_entry_count < 100
         LOOP
            v_start_pos               := v_start_pos +
                                         v_next_list_seperator_pos + 1;
            v_entry_count             := v_entry_count + 1;
            v_next_list_seperator_pos := instr(substr(list_in
                                                     ,v_start_pos)
                                              ,';');
         END LOOP;
      END IF;
   
      RETURN v_entry_count;
   END;

   PROCEDURE chk_data_values
   (
      v_results_tab_in IN results_tabtyp
     ,v_reg_type_in    IN credit_transaction_types.api_transaction_type%TYPE
   ) IS
      v_found_entry BOOLEAN := FALSE;
      v_idx         NUMBER;
      v_list_cnt    NUMBER := 0;
   
      v_nos_of_entries NUMBER;
   
      v_return BOOLEAN := FALSE;
      
      CURSOR get_values(api_transaction_type_in credit_transaction_types.api_transaction_type%TYPE) IS
         SELECT net.NAME  data_val
           FROM credit_transaction_types ctt
           JOIN ctt_net_applicability ctn ON ctn.ctt_id = ctt.id
           JOIN named_entity_types net ON net.id = ctn.net_id
          WHERE ctt.api_transaction_type = api_transaction_type_in
          ORDER BY net.NAME;
   
   BEGIN
   
      IF v_results_tab_in.COUNT = 0
      THEN
      
         log_test_status(test_nos => 100
                        ,status   => gc_failure
                        ,msg      => 'Didn''t find expected data records for : ' ||
                                     v_reg_type_in);
      
      ELSE
      
         v_idx := v_results_tab_in.FIRST;
         WHILE v_idx <= v_results_tab_in.COUNT
               AND NOT v_found_entry
         LOOP
            IF v_results_tab_in(v_idx)
             .lv_name = v_reg_type_in
                AND v_results_tab_in(v_idx).lvp_name = 'data'
            THEN
               v_found_entry := TRUE;
            ELSE
               v_idx := v_idx + 1;
            END IF;
         END LOOP;
      
         IF NOT v_found_entry
         THEN
            log_test_status(test_nos => 110
                           ,status   => gc_failure
                           ,msg      => 'Didn''t find expected data record for : ' ||
                                        v_reg_type_in);
         ELSE
            FOR values_rec IN get_values(v_reg_type_in)
            LOOP
               v_list_cnt := v_list_cnt + 1;
            
               IF v_results_tab_in(v_idx)
                .lvp_data_value = values_rec.data_val -- Only one value
                   OR v_results_tab_in(v_idx)
                  .lvp_data_value LIKE values_rec.data_val || ';%' -- Value is first entry
                   OR instr(v_results_tab_in(v_idx).lvp_data_value
                           ,';' || values_rec.data_val || ';') > 0 -- Value is in middle of list
                   OR v_results_tab_in(v_idx)
                  .lvp_data_value LIKE '%;' || values_rec.data_val -- Value is at end of list
               THEN
                  NULL;
               ELSE
               
                  log_test_status(test_nos => 101
                                 ,status   => gc_failure
                                 ,msg      => 'Didn''t find expected data value : ' ||
                                              values_rec.data_val ||
                                              ' for ' ||
                                              v_reg_type_in);
               END IF;
            END LOOP;
         
            -- determine the total number of entries in the list
            v_nos_of_entries := nos_list_entries(v_results_tab_in(v_idx)
                                                 .lvp_data_value);
         
            IF v_list_cnt <> v_nos_of_entries
            THEN
            
               log_test_status(test_nos => 102
                              ,status   => gc_failure
                              ,msg      => 'Got ' || v_nos_of_entries ||
                                           ' entries for ' ||
                                           v_reg_type_in ||
                                           ' expected ' || v_list_cnt
                              ,msg2     => 'List contains ' || v_results_tab_in(v_idx)
                                          .lvp_data_value);
            ELSE
               log_test_status(test_nos => 102
                              ,status   => gc_success
                              ,msg      => 'Got ' || v_nos_of_entries ||
                                           ' entries for ' ||
                                           v_reg_type_in ||
                                           ' expected ' || v_list_cnt
                              ,msg2     => 'List contains ' || v_results_tab_in(v_idx)
                                          .lvp_data_value);
            END IF;
         
         END IF;
      END IF;
   
   END;

   FUNCTION chk_cred_trans_type_present
   (
      v_results_tab_in     IN results_tabtyp
     ,v_cred_trans_type_in IN credit_transaction_types.api_transaction_type%TYPE
     ,v_lvp_name_in        IN VARCHAR2
   )
   
    RETURN BOOLEAN IS
      v_return BOOLEAN := FALSE;
      v_idx    NUMBER;
   BEGIN
   
      IF v_results_tab_in.COUNT > 0
      THEN
         v_idx := v_results_tab_in.FIRST;
         WHILE v_idx <= v_results_tab_in.COUNT
               AND NOT v_return
         LOOP
            IF v_results_tab_in(v_idx)
             .lv_name = v_cred_trans_type_in
                AND v_results_tab_in(v_idx).lvp_name = v_lvp_name_in
            THEN
               v_return := TRUE;
            END IF;
            v_idx := v_idx + 1;
         END LOOP;
      
      END IF;
      RETURN v_return;
   END;

   PROCEDURE setup IS
   BEGIN
      -- Note, planning to use existing data from database hence nothing to do, routine retained for consistency 
      teardown;
   END setup;

   PROCEDURE a001_open_trans_type_prod_cur IS
   
      v_cred_trans_type_tab cred_trans_type_tabtyp;
   
      v_results_tab results_tabtyp;
   
      v_lis_id       lists.id%TYPE;
      trans_types_cv swlvp_ops.lvp_details_type;
   
      CURSOR get_ctt_dets IS
         SELECT api_transaction_type FROM credit_transaction_types;
   
   BEGIN
      swctt_ops.open_trans_type_products_cur(lis_id_in            => v_lis_id
                                            ,trans_types_cv_inout => trans_types_cv);
      FETCH trans_types_cv BULK COLLECT
         INTO v_results_tab;
      CLOSE trans_types_cv;
   
      IF gv_dump_output
      THEN
      
         FOR v_idx IN v_results_tab.FIRST .. v_results_tab.LAST
         LOOP
            dbms_output.put_line(':' || v_results_tab(v_idx).lv_id || ':' || v_results_tab(v_idx)
                                 .lv_name || ':' || v_results_tab(v_idx)
                                 .lvp_name || ':' || v_results_tab(v_idx)
                                 .lvp_data_value || ':');
         END LOOP;
      
      END IF;
   
      OPEN get_ctt_dets;
      FETCH get_ctt_dets BULK COLLECT
         INTO v_cred_trans_type_tab;
      CLOSE get_ctt_dets;
   
      FOR v_idx IN v_cred_trans_type_tab.FIRST .. v_cred_trans_type_tab.LAST
      LOOP
         IF chk_cred_trans_type_present(v_results_tab_in     => v_results_tab
                                       ,v_cred_trans_type_in => v_cred_trans_type_tab(v_idx)
                                       ,v_lvp_name_in        => 'data')
         THEN
            log_test_status(test_nos => 1
                           ,status   => gc_success
                           ,msg      => 'Regulator Type description ' ||
                                        v_cred_trans_type_tab(v_idx) ||
                                        ' is detailed in results set.');
         ELSE
            log_test_status(test_nos => 1
                           ,status   => gc_failure
                           ,msg      => 'Regulator Type description ' ||
                                        v_cred_trans_type_tab(v_idx) ||
                                        ' was NOT detailed in results set.');
         END IF;
      END LOOP;
   
      FOR v_idx IN v_cred_trans_type_tab.FIRST .. v_cred_trans_type_tab.LAST
      LOOP
         chk_data_values(v_results_tab_in => v_results_tab
                        ,v_reg_type_in    => v_cred_trans_type_tab(v_idx));
      END LOOP;
   
      IF v_results_tab.COUNT = v_cred_trans_type_tab.COUNT
      THEN
         log_test_status(test_nos => 3
                        ,status   => gc_success
                        ,msg      => 'No records in results set : ' ||
                                     v_results_tab.COUNT ||
                                     ' expected ' ||
                                     v_cred_trans_type_tab.COUNT);
      ELSE
         log_test_status(test_nos => 3
                        ,status   => gc_failure
                        ,msg      => 'No records in results set : ' ||
                                     v_results_tab.COUNT ||
                                     ' expected ' ||
                                     v_cred_trans_type_tab.COUNT);
      
      END IF;
   
   END a001_open_trans_type_prod_cur;

BEGIN
   gv_suite_status := gc_success;
   initialise;
   setup;
   a001_open_trans_type_prod_cur;
   teardown;

   commit;
   
   IF gv_suite_status = gc_success
   THEN
      log_test_status(test_nos => 999
                     ,status   => gc_success
                     ,msg      => 'All Tests have succeeded');
   ELSE
      log_test_status(test_nos => 999
                     ,status   => gc_failure
                     ,msg      => 'Some tests have failed');
      raise_application_error(-20001
                             ,'At least one test in the suite has failed - see log');
   END IF;

END;

