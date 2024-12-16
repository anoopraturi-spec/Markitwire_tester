-- Create all the admin stuff for dodd frank RCP
-- input:
--   1 - legal entity name (e.g. NFT001bklegalentityA1)
--   2 - Classification (SD/MSP)
--   3 - Generate USI (T/F) - optional (default T)

set serverout on size unlimited
set feed off verify off

-- this bit sets the default for parameter 3
set termout off
col p3 new_value 3
select null p3 from dual where 1=2;
select nvl('&3','T') p3 from dual;
set termout on


declare
  l_count number;
  l_gro_name swref_owner.groups.name%type;
  l_rgr_class_code swref_owner.rgr_classifications.code%type;
  l_le_id swref_owner.groups.id%type;
  l_usi_name varchar2(10);

  l_usa_id swref_owner.countries.id%type;
  l_pg_id swref_owner.product_groups.id%type;
  l_rpt_id swref_owner.report_types.id%type;
  l_temp_type swref_owner.gro_reporting_agreements.template_type%type;
  l_trade_type swref_owner.gro_reporting_agreements.trade_type%type;
  l_rrd_id swref_owner.gro_reporting_agreements.rrd_id%type;
  l_rtt_id swref_owner.gro_reporting_agreements.rtt_id%type;
  l_rdm_id swref_owner.report_delivery_methods.id%type;
  l_rgr_id swref_owner.regulatory_regimes.id%type;
  l_rrc_id swref_owner.rgr_classifications.id%type;
  l_rrg_id swref_owner.regulatory_regimes.id%type;

  l_gro_id swref_owner.groups.id%type;
  l_lii_id swref_owner.lei_issuers.id%type;
  l_lid_id swref_owner.le_identifiers.id%type;
  l_le_identifier swref_owner.le_identifiers.le_identifier%type;
  n number;
  l_grc_id swref_owner.gro_rgr_classifications.id%type;
  l_gpp_id swref_owner.gro_rgr_pg_preferences.id%type;
  
  type rpt_tab_t is table of varchar2(40);
  rpt_tab rpt_tab_t := rpt_tab_t('RT','PET','CONF','PTE');

  type prod_tab_t is table of varchar2(50);
  prod_tab prod_tab_t := prod_tab_t('Interest Rate Products', 'Equity Derivatives', 'Credit Derivatives');


begin
  -- id for LE
  l_gro_name := '&1';
  select id into l_le_id from swref_owner.groups where name=l_gro_name;

  l_rgr_class_code := '&2';
  if l_rgr_class_code = 'SD'
  then
    l_usi_name := '101TESTNFT';
  else
    l_usi_name := '102TESTNFT';
  end if;
    
  
  -- USI namespace
  select id into l_usa_id from swref_owner.countries where code='USA';
  SWREF_OWNER.swrobot.set_attr(l_gro_name, 'USINamespace', l_usi_name);
  
  -- Attribute setup for credits 
 --SWREF_OWNER.swrobot.set_attr(l_gro_name, 'CreditDetermineRCP', 'T');

  -- Country=USA
  select count(1) into l_count from swref_owner.group_countries where gro_id=l_le_id and cou_id=l_usa_id;
  if l_count = 0 
  then
    swref_owner.swgcu.ins(gcu_id_in => sys_guid()
                         ,gcu_cou_id_in => l_usa_id
                         ,gcu_gro_id_in => l_le_id);
  end if;

-- LE: Reporting Agreements/Preferences
  select id into l_rdm_id from swref_owner.report_delivery_methods where name='DTCCSDR';
  
  l_trade_type:= NULL;	-- Not set so that both DSD and SSD apply
	
  l_temp_type:= NULL;  -- Not set template type - any template type includes Generic

  
  select id into l_rgr_id from swref_owner.regulatory_regimes where name='DF';

  -- loop product groups
  for j in prod_tab.first..prod_tab.last
  loop
      -- loop report types
      for i in rpt_tab.first..rpt_tab.last
      loop
            select id into l_pg_id from swref_owner.product_groups where name=prod_tab(j);  -- product groups
            --select id into l_rpt_id from swref_owner.report_types where name=rpt_tab(i);  -- the report type (RT, PET CONF etc)
			select id into l_rpt_id from swref_owner.report_types where name=rpt_tab(i) and rgr_id=l_rgr_id;
            select id into l_rrd_id from swref_owner.rt_delivery_methods where rdm_id=l_rdm_id
                                                                         and rpt_id=l_rpt_id;
            select id into l_rtt_id from swref_owner.report_agreement_types where description='Yes if RCP' 
                                                                            and pg_id=l_pg_id
                                                                            and rpt_id=l_rpt_id;
            select count(1) into l_count from swref_owner.gro_reporting_agreements 
                                        where gro_id=l_le_id 
                                        and pg_id=l_pg_id
                                        and rpt_id=l_rpt_id								
										and nvl(template_type,'NULL')=nvl(l_temp_type,'NULL') --this value is now null
										and nvl(trade_type,'NULL')=nvl(l_trade_type,'NULL') -- this value is now null 
										and rgr_id=l_rgr_id;
			
            if l_count = 0 
            then
              swref_owner.swgrg.ins(
                  grg_id_in => sys_guid()
                 ,grg_early_brk_submit_ind_in => 'F'  
				 ,grg_template_type_in => l_temp_type
                 ,grg_trade_type_in => l_trade_type				 
                 ,grg_gro_id_in => l_le_id
                 ,grg_pg_id_in => l_pg_id
                 ,grg_rpt_id_in => l_rpt_id
                 ,grg_rrd_id_in => l_rrd_id
                 ,grg_rtt_id_in => l_rtt_id
                 ,grg_early_cpty_submit_ind_in => 'F'
                 ,grg_submit_unverified_ind_in => 'F'
                 ,grg_rgr_id_in => l_rgr_id);
				
            end if;

            select count(1) into l_count from swref_owner.gro_rgr_pg_preferences
                                        where gro_id=l_le_id 
                                        and pg_id=l_pg_id
                                        and rgr_id=l_rgr_id;
            if l_count = 0 
            then
              swref_owner.swgpp.ins(
                  gpp_id_in => sys_guid()
                 ,gpp_generate_usi_ind_in => '&3'
                 ,gpp_gro_id_in  => l_le_id
                 ,gpp_pg_id_in => l_pg_id
                 ,gpp_rgr_id_in => l_rgr_id);
            else
                select id into l_gpp_id from swref_owner.gro_rgr_pg_preferences
                                            where gro_id=l_le_id 
                                            and pg_id=l_pg_id
                                            and rgr_id=l_rgr_id;
                swref_owner.swgpp.upd(
                  gpp_id_in => l_gpp_id
                 ,gpp_generate_usi_ind_in => '&3'
                 ,gpp_gro_id_in  => l_le_id
                 ,gpp_pg_id_in => l_pg_id
                 ,gpp_rgr_id_in => l_rgr_id
                 ,gpp_rowcount_out => l_count);
            end if;

        end loop;
    end loop;

-- LE: Reporting Classifications
  -- loop product groups
	for j in prod_tab.first..prod_tab.last
	loop
  
	  select id into l_rgr_id from swref_owner.regulatory_regimes where name='DF';
	  select id into l_rrc_id from swref_owner.rgr_classifications where code=l_rgr_class_code;
	  select id into l_pg_id from swref_owner.product_groups where name=prod_tab(j);  -- product groups
	  
	  select count(1) into l_count from swref_owner.gro_rgr_classifications
									where gro_id=l_le_id 
									and pg_id=l_pg_id
									and rgr_id=l_rgr_id;
		if l_count = 0 
		then
		  swref_owner.swgrc.ins(
			  grc_id_in => sys_guid()
			 ,grc_clearing_exempt_ind_in => 'F'
			 ,grc_gro_id_in => l_le_id
			 ,grc_pg_id_in => l_pg_id
			 ,grc_rgr_id_in => l_rgr_id
			 ,grc_rrc_id_in => l_rrc_id);
        else
            -- update
            select id into l_grc_id from swref_owner.gro_rgr_classifications
                                       where gro_id=l_le_id 
                                       and pg_id=l_pg_id
                                       and rgr_id=l_rgr_id;
            swref_owner.swgrc.upd(
              grc_id_in => l_grc_id
             ,grc_clearing_exempt_ind_in => 'F'
             ,grc_gro_id_in => l_le_id
             ,grc_pg_id_in => l_pg_id
             ,grc_rgr_id_in => l_rgr_id
             ,grc_rrc_id_in => l_rrc_id
             ,grc_rowcount_out => l_count);

		end if;
	
	end loop;

-- Set up LE identifiers - auto generate USI - These are all valid DDRL's  0000Z376,0000Z377,0000Z378,0000Z390,0000Z391,0000Z392,0000Z393,0000Z394,0000Z395,0000Z396,0000Z397,0000Z398
    select id into l_gro_id from swref_owner.groups where name=l_gro_name;
	select id into l_lii_id from swref_owner.lei_issuers where name='DDRL';
	select count(*) into n from swref_owner.le_identifiers where gro_id=l_gro_id and lii_id=l_lii_id;
	l_le_identifier:='0000Z377';
	if n=0
	then
		select sys_guid into l_lid_id from dual;
		swref_owner.swlid.ins(lid_id_in=>l_lid_id, 
							  lid_le_identifier_in=>l_le_identifier,
							  lid_gro_id_in=>l_gro_id,
							  lid_lii_id_in=>l_lii_id
							 );
	end if;
	
  commit;

end;
/
exit
