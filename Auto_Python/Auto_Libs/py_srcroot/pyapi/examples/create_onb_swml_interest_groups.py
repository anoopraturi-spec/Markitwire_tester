import db_ops

db_ops.change_db('dev')

for igName, igShortName, participant, users in \
  (('swml otc summary sender',       'ONBBKIGSSOS', 'ONBbankA', 'onb_swdml_send_otc_summary_%s'),

   ('swml broker receiver A', 'ONBBKIGSABR', 'ONBbankB', 'swbml_recv_%sA'),
   ('swml broker receiver B', 'ONBBKIGSBBR', 'ONBbankC', 'swbml_recv_%sB'),
   ('swml normal receiver',          'ONBBKIGSRNL', 'ONBbankB', 'onb_swdml_rcv_%s'),
   ('swml novate receiver',          'ONBBKIGSRNV', 'ONBbankB', 'onb_swdml_rcv_full_nov_%s'),
   ('swml primebroker receiver',     'ONBBKIGSRPB', 'ONBenduserA', 'onb_swdml_recv_pb_%s'),
   ('swml backload novate receiver', 'ONBBKIGSRBN', 'ONBbankB', 'onb_swdml_rcv_full_nov_backload_%s'),
   ('swml otc summary receiver',     'ONBBKIGSROS', 'ONBbankB', 'onb_swdml_rcv_otc_summary_%s'),

   ('swml novate incoming',          'ONBBKIGSINV', 'ONBbankC', 'onb_swdml_ds_%s'),
   ('swml backload novate incoming', 'ONBBKIGSIBN', 'ONBbankC', 'onb_swdml_ds_backload_%s'),
   ('swml otc summary incoming',     'ONBBKIGSIOS', 'ONBbankC', 'onb_swdml_ds_summary_%s'),

   ('swml primebroker intermediary', 'ONBBKIGSIPB', 'ONBbankC', 'onb_swdml_ds_pb_%s'),
  ):
    # ??? db_ops.CreateIG(igName, igShortName, participant)
    db_ops.CreateIG(participant, igName, igShortName)
    for i in xrange(1,1000):
        try:
            db_ops.GrantIG(igName, users%i)
        except:
            break

        # ORA-01403: no data found
        # db_ops.SubscribeIG(igName, users%i)
    db_ops.database.cursor().execute('commit')
    print i-1, 'users added to', igShortName
