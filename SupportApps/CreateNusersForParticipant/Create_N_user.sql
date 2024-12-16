set serverout on size unlimited
-- add a trader user to a participant
-- input - 1 participant shortname
--         2 username
--         3 user full name

-- this code taken from swref_owner.swcommunity package and amended so swrobot can run
-- (e.g. adding schema owner to tables etc)

declare

   c_fpl_trader_1            CONSTANT swref_owner.object_sets.NAME%TYPE := 'Trader1';
   c_fpl_sat_name            CONSTANT swref_owner.system_attribute_types.NAME%TYPE := 'CommunityFPLName';
   c_default_password_expiry_date CONSTANT DATE := to_date('31/12/9999'
                                                          ,'DD/MM/YYYY');

   TYPE fpl_tab_type IS TABLE OF swref_owner.object_sets.id%TYPE INDEX BY swref_owner.object_sets.NAME%TYPE;
   pv_fpl_tab fpl_tab_type;

    v_username swref_owner.system_users.username%type;
    v_fullname swref_owner.system_users.full_name%type;
    v_username_shortcode varchar(5000);
    v_userlongname_shortcode varchar(5000);
    v_party_name varchar(5000);
    type v_fpermissionarray is table of varchar2(5000);
    v_fpermissionlist v_fpermissionarray;
    v_total integer;
	v_usercount integer;
	--v_existinguser swref_owner.groups.name%type;
	v_existinguser integer;
    v_gro_name swref_owner.groups.name%type;
    v_gro_id swref_owner.groups.id%type;
    v_su_id swref_owner.system_users.id%type;

--------------------------------------------------------------------------------
   PROCEDURE get_common_ids IS
      PROCEDURE fpl_add(sav_fpl_name_in IN swref_owner.object_sets.NAME%TYPE) IS
         v_fpl_rec swref_owner.object_sets%ROWTYPE;
      BEGIN
         swref_owner.swos.get_one_row_for_uk1(os_gro_id_in => NULL
                                 ,os_name_in   => 'ROBOT' ||
                                                  swref_owner.swsav_ops.get_global_name_attr_value(sat_name_in => c_fpl_sat_name
                                                                                      ,sav_name_in => sav_fpl_name_in)
                                 ,os_ot_id_in  => swref_owner.swot_ops.get_functional_permissions_id
                                 ,os_rec_out   => v_fpl_rec);
      
         pv_fpl_tab(sav_fpl_name_in) := v_fpl_rec.id;
      END fpl_add;
   
   BEGIN
      fpl_add(sav_fpl_name_in => c_fpl_trader_1);
   END get_common_ids;
--------------------------------------------------------------------------------
   PROCEDURE create_permission_su_ple 
   (
      part_gro_id_in IN swref_owner.groups.id%TYPE
     ,username_in    IN swref_owner.system_users.username%TYPE
   ) IS
      CURSOR c_le IS
         SELECT gro.id
               ,rownum
           FROM swref_owner.groups            gro
               ,swref_owner.group_type_groups gtg
               ,swref_owner.group_types       gt
          WHERE gro.gro_id = part_gro_id_in
            AND gro.id = gtg.gro_id
            AND gt.id = gtg.gt_id
            AND gt.short_name = swgt_ops.c_sn_le;
   
      v_su_rec     swref_owner.system_users%ROWTYPE;
      v_so_removed BOOLEAN;
      v_success    swboolean.boolean_chr_type;
      v_mt_rec     swref_owner.swmt_ops.mt_rec_type;
      v_message    swtype.sw_long_string;
   BEGIN
      swref_owner.swsu.get_one_row_for_uk1(su_username_in => username_in
                              ,su_rec_out     => v_su_rec);
   
      IF v_su_rec.id IS NOT NULL
      THEN
         swref_owner.swso_sos_ops.clear_temp_tabs;
      
         FOR r_le IN c_le
         LOOP
            swref_owner.swso_ops.ins_soi(soi_rec_num_in   => r_le.rownum
                            ,soi_su_id_in     => v_su_rec.id
                            ,soi_object_id_in => r_le.id
                            ,soi_so_id_in     => NULL);
         END LOOP;
      
         swref_owner.swso_sos_ops.bulk_apply(content_level_in => swref_owner.swso_sos_ops.get_so_only_content
                                ,action_in        => swref_owner.swieu.get_action_upload
                                ,mode_in          => swref_owner.swieu.get_mode_merge
                                ,ot_id_in         => swref_owner.swot_ops.get_legal_entities_id
                                ,so_removed_out   => v_so_removed
                                ,success_ind_out  => v_success
                                ,mt_rec_out       => v_mt_rec);
         --
         IF v_success != swboolean.c_bln_true
         THEN
            --
            swref_owner.swmt_ops.get_message_text(mt_number_in           => v_mt_rec.mt_number
                                     ,substitution_values_in => v_mt_rec.subst_vals
                                     ,message_text_out       => v_message);
            raise_application_error(-20001
                                   ,v_message);
            --
         END IF;
         swref_owner.swso_sos_ops.clear_temp_tabs;
      END IF;
   END create_permission_su_ple;
--------------------------------------------------------------------------------
   PROCEDURE create_permission_sngp
   (
      part_gro_id_in IN swref_owner.groups.id%TYPE
     ,su_id_in       IN swref_owner.system_users.id%TYPE
   ) IS
      CURSOR c_ngp(classification_in swref_owner.named_entity_types.classification%TYPE) IS
         SELECT ngp.id
               ,net.id net_id
               ,rownum
           FROM swref_owner.net_gro_permissions ngp
               ,swref_owner.named_entity_types  net
          WHERE ngp.gro_id = part_gro_id_in
            AND net.id = ngp.net_id;
   
      v_so_removed BOOLEAN;
      v_sngp_id    swref_owner.su_net_gro_permissions.id%TYPE;
      v_success    swboolean.boolean_chr_type;
      v_mt_rec     swref_owner.swmt_ops.mt_rec_type;
      v_message    swtype.sw_long_string;
   BEGIN
      -- process BLK
      FOR r_ngp IN c_ngp('BLK')
      LOOP
         swref_owner.swsngp.ins(sngp_ngp_id_in => r_ngp.id
                   ,sngp_su_id_in  => su_id_in
                   ,sngp_id_out    => v_sngp_id);
      END LOOP;
   
      -- process PRO
      swref_owner.swso_sos_ops.clear_temp_tabs;
   
      FOR r_ngp IN c_ngp('PRO')
      LOOP
         swref_owner.swso_ops.ins_soi(soi_rec_num_in   => r_ngp.rownum
                         ,soi_su_id_in     => su_id_in
                         ,soi_object_id_in => r_ngp.net_id
                         ,soi_so_id_in     => NULL);
      END LOOP;
   
      swref_owner.swso_sos_ops.bulk_apply(content_level_in => swref_owner.swso_sos_ops.get_so_only_content
                             ,action_in        => swref_owner.swieu.get_action_upload
                             ,mode_in          => swref_owner.swieu.get_mode_merge
                             ,ot_id_in         => swref_owner.swot_ops.get_products_id
                             ,so_removed_out   => v_so_removed
                             ,success_ind_out  => v_success
                             ,mt_rec_out       => v_mt_rec);
      --
      IF v_success != swboolean.c_bln_true
      THEN
         --
         swref_owner.swmt_ops.get_message_text(mt_number_in           => v_mt_rec.mt_number
                                  ,substitution_values_in => v_mt_rec.subst_vals
                                  ,message_text_out       => v_message);
         raise_application_error(-20001
                                ,v_message);
         --
      END IF;
      swref_owner.swso_sos_ops.clear_temp_tabs;
   END create_permission_sngp;
--------------------------------------------------------------------------------
   PROCEDURE create_permission_ig
   (
      gro_id_in  IN swref_owner.groups.id%TYPE
     ,su_id_in   IN swref_owner.system_users.id%TYPE
     ,ugm_id_out OUT swref_owner.user_group_members.id%TYPE
   ) IS
      v_ugm_id_out swref_owner.user_group_members.id%TYPE;
   BEGIN
      swref_owner.swugm.ins(ugm_gro_id_in => gro_id_in
               ,ugm_su_id_in  => su_id_in
               ,ugm_id_out    => v_ugm_id_out);
      ugm_id_out := v_ugm_id_out;
   END create_permission_ig;
--------------------------------------------------------------------------------
   PROCEDURE create_subscription_ig(ugm_id_in IN swref_owner.user_group_members.id%TYPE) IS
      ugmh_id_out swref_owner.user_group_member_history.id%TYPE;
   BEGIN
      swref_owner.swugmh.ins(ugmh_joined_date_time_in => SYSDATE
                ,ugmh_left_date_time_in   => NULL
                ,ugmh_ugm_id_in           => ugm_id_in
                ,ugmh_id_out              => ugmh_id_out);
   END create_subscription_ig;

--------------------------------------------------------------------------------
   PROCEDURE create_a_user
   (
      username_in                 IN swref_owner.system_users.username%TYPE
     ,full_name_in                IN swref_owner.system_users.full_name%TYPE
     ,fpl_id_in                   IN swref_owner.object_sets.id%TYPE
     ,num_brokercodes_in          IN NUMBER
     ,num_books_in                IN NUMBER
     ,create_default_books_ind_in IN swtype.sw_boolean_type DEFAULT swboolean.c_bln_true
     ,part_gro_id_in              IN swref_owner.groups.id%TYPE
     ,ts_name_in                  IN swref_owner.trade_sources.NAME%TYPE
     ,default_ss_ind_in           IN swtype.sw_boolean_type DEFAULT swboolean.c_bln_false
     ,hide_name_ind_in            IN swtype.sw_boolean_type DEFAULT swboolean.c_bln_false
     ,su_id_out                   OUT swref_owner.system_users.id%TYPE
   ) IS
      CURSOR c_int IS
         SELECT gro.id
           FROM swref_owner.groups            gro
               ,swref_owner.group_type_groups gtg
               ,swref_owner.group_types       gt
          WHERE gro.gro_id = part_gro_id_in
            AND gro.id = gtg.gro_id
            AND gt.id = gtg.gt_id
            AND gt.short_name = swref_owner.swgt_ops.c_sn_int_group;
   
      v_spg_id     swref_owner.su_participant_groups.id%TYPE;
      v_ugm_id     swref_owner.user_group_members.id%TYPE;
      v_so_removed BOOLEAN;
      v_sad_rec    swref_owner.su_auth_data%ROWTYPE;
   BEGIN
      swref_owner.swsu.ins(su_username_in                => username_in
              ,su_full_name_in               => full_name_in
              ,su_activated_ind_in           => swboolean.c_bln_true
              ,su_enabled_ind_in             => swboolean.c_bln_true
              ,su_description_in             => 'Auto-created by SWcommunity - ' ||
                                                to_char(SYSDATE
                                                       ,'DD-MON-YYYY HH24:MI:SS')
              ,su_auth_data_exp_date_time_in => c_default_password_expiry_date
              ,su_locked_until_date_time_in  => to_date('01/01/2000'
                                                       ,'DD/MM/YYYY')
              ,su_auth_failed_count_in       => 0
              ,su_trade_input_type_in        => 'PI'
              ,su_default_ss_user_ind_in     => default_ss_ind_in
              ,su_hide_name_ind_in           => hide_name_ind_in
              ,su_id_out                     => su_id_out);
   
      --su password
      v_sad_rec.su_id                    := su_id_out;
      v_sad_rec.authentication_data_type := 430;
      v_sad_rec.authentication_data      := swref_owner.swsec.pbkdf2_hash(string_in        => swref_owner.swsec.hash(string_in => username_in)
                                                             ,iterations_inout => v_sad_rec.iterations
                                                             ,salt_inout       => v_sad_rec.salt);
      swref_owner.swsad.ins(sad_rec_in => v_sad_rec, id_out => v_sad_rec.id);


      swref_owner.swspg.ins(spg_gro_id_in => part_gro_id_in
               ,spg_su_id_in  => su_id_out
               ,spg_id_out    => v_spg_id);
      swref_owner.swugm.ins(ugm_gro_id_in => part_gro_id_in
               ,ugm_su_id_in  => su_id_out
               ,ugm_id_out    => v_ugm_id);
      swref_owner.swso_sos_ops.single_su_os_action(su_id_in       => su_id_out
                                      ,os_id_in       => fpl_id_in
                                      ,ot_id_in       => swref_owner.swot_ops.get_functional_permissions_id
                                      ,so_removed_out => v_so_removed);
   
      FOR sw_l IN 1 .. num_brokercodes_in
      LOOP
         swref_owner.swgbr_ops.grant_brokercode(grantee_name_in => username_in
                                   ,gbr_code_in     => 'BrokerCode' || sw_l);
      END LOOP;
   
      FOR sw_l IN 1 .. num_books_in
      LOOP
         swref_owner.swrobot.grant_book_to_user(username_in => username_in
                                   ,book_id_in  => 'Book' || sw_l);
      
         IF sw_l = 1
            AND create_default_books_ind_in = swboolean.c_bln_true
         THEN
            swref_owner.swsdb_ops.insert_su_by_name_def_books(sdb_su_username_in => username_in
                                                 ,sdb_book_name_in   => 'Book' || sw_l);
         END IF;
      END LOOP;
   
      create_permission_su_ple(username_in    => username_in
                              ,part_gro_id_in => part_gro_id_in);
      create_permission_sngp(su_id_in       => su_id_out
                            ,part_gro_id_in => part_gro_id_in);
      swref_owner.swrobot.grant_ts_to_user(username_in => username_in
                              ,ts_name_in  => ts_name_in);
   
      BEGIN
         FOR r_int IN c_int
         LOOP
            create_permission_ig(gro_id_in  => r_int.id
                                ,su_id_in   => su_id_out
                                ,ugm_id_out => v_ugm_id);
            create_subscription_ig(ugm_id_in => v_ugm_id);
         END LOOP;
      END;
   END create_a_user;
--------------------------------------------------------------------------------

BEGIN
    get_common_ids;

    v_party_name := '&1';
    select id into v_gro_id from swref_owner.groups where name=v_party_name;
    v_username_shortcode := '&2';
    v_userlongname_shortcode := '&3';
	v_usercount:='&4';

    For i IN 1..v_usercount LOOP
    
      v_username := v_party_name || v_username_shortcode || to_char(i);
      
      v_fullname := v_party_name || v_userlongname_shortcode || to_char(i);
	  
      select count(su.username) into v_existinguser from swref_owner.system_users su 
                                                  where su.username=v_username;
	
      IF v_existinguser = 0 THEN
      
        create_a_user(username_in        => v_username
           ,full_name_in       => v_fullname
           ,fpl_id_in          => pv_fpl_tab(c_fpl_trader_1)
           ,num_brokercodes_in => 5
           ,num_books_in       => 5
           ,part_gro_id_in     => v_gro_id
           ,ts_name_in         => 'Voice'
           ,su_id_out          => v_su_id);
           
        Commit;
        
        ---permission list
        v_fpermissionlist := v_fpermissionarray('CanGetParticipantInfo','BreakOverride.Enter',
                'NonDeliverable','OneStepPhysicalExercise','PreSendTransfer',
                'PreSendTransfer.Affirm','ReceivePrimeBrokered','ReportingASICTab.Nothing',
                'ReportingCANTab.NoJurisdiction','ReportingCANTab.NoReportingPreference',
                'ReportingESMATab.NoJurisdiction','ReportingESMATab.NoReportingPreference',
                'ReportingHKMATab.NoJurisdiction','ReportingHKMATab.NoReportingPreference',
                'ReportingMASTab.Nothing','TrackerViewer.Use','Trade.CapFloorStraddle',
                'Trade.Exercise','Trade.Novate','Trade.PartialNovate',
                'Trade.PrimeBroker','Trade.ZeroCouponIRS','Trades.AmendBilateralData',
                'Trades.AmendUnilateralData','Trades.Cancel','Trades.Initiate','Transfer',
                'Transfer.Receive','Transfer.SetDefaultBook','Transfer.ToLoggedOffUsers',
                'ViewPrimeBrokered','ViewTrades');
  
        v_total := v_fpermissionlist.count;
  
        FOR j IN 1..v_total LOOP
        swref_owner.swrobot.grant_fpt_to_user(v_username,v_fpermissionlist(j));
        END LOOP;
        Commit;
        
        dbms_output.put_line(v_username || '-Completed');
		  
      ELSE
        dbms_output.put_line(v_username || '- User Already Exists - Skipped');
      END IF;
      
    END LOOP;

END;
/
exit
