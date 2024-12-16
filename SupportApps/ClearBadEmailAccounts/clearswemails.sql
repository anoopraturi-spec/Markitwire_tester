begin
for x in (
      select su.username,sgat.name,
            sgav.data_value
      from 
      SWREF_OWNER.system_users su, 
        SWREF_OWNER.su_gro_attribute_values sgav, SWREF_OWNER.su_gro_attribute_types sgat
      where sgav.su_gro_id=su.id
      and sgat.id=sgav.sgat_id
      and sgat.name='EmailAddress'
      and sgav.data_value like '%swapswire.com'
      )
loop
  SWREF_OWNER.swrobot.set_user_attr(x.username, 'EmailAddress', '');
end loop;
end;
/
exit