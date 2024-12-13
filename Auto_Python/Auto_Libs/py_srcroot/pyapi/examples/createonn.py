"""Script creating ONNC* participants+users
(Python port of ir_createonn.rec from Ian)"""

import db_ops
from db_ops import CreateCommunity, Grant2WayLEPermissions,\
    GrantPermissions, GrantProductsToUser, EnableGroups, GrantBooks


def main():
    for i in xrange(26):
        ### ONNC[x]:
        c = "ONNL%s" % chr(65+i)
        CreateCommunity(c)
        users = []
        bics = []
        for j in xrange(5):
            ### ONNC[x]bank[y]:
            b = '%sbank%s' % (c, chr(65+j))
            # SCAppend p$, b$   <--   p$ unused?
            for k in xrange(1, 6):
                ### ONNC[x]bank[y]dapi[i]
                users.append(b + "dapi" + str(k))
                ### ONNC[x]BKLE[y][i]
                bics.append(c + "BKLE" + chr(65+j) + str(k))
            ### ONNC[x]BRLE[y]1
            bics.append(c + "BRLE" + chr(65+j) + '1')
        ### ONNC[x]CHLEA1
        bics.append(c + "CHLEA1")
        Grant2WayLEPermissions(bics, bics)
        GrantPermissions(users, ["ViewPrimeBrokered","ViewNonPickedUpTrades","Trade.PrimeBroker","Trade.PartialNovate","Trade.Novate","ReceivePrimeBrokered"])
            # ,"DealSink.UpdateDeal"])   <---   seems to be absent from DB - what about it? UseDealsinkAPI?
        GrantPermissions(users, ["ReceiveAllocation","Trade.Allocate","ViewAllocation"])
        GrantPermissions(users, ["Clear"])

        #GrantProductsToUser([b], ["Single Currency Interest Rate Swap"]) # just the last bank for ONNC[x] - like in ir_createonn.rec
        GrantProductsToUser(users, ["Single Currency Interest Rate Swap"])
        EnableGroups([b]) # 'b' - as above
        GrantBooks(users, ["Book1"])

        # TODO: implement TU_GetAllUserNames
        #ActivateUsers(TU_GetAllUserNames())

        db_ops.database.cursor().execute('commit')

if __name__ == '__main__':
    main()

