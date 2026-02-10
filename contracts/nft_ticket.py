from pyteal import *

def approval_program():
    """
    NFT Ticket Sales Contract
    - Creator deploys contract.
    - Creator funds contract with NFT Assets.
    - User Opts-In to App.
    - User calls "buy" and sends Algos (price).
    - Contract sends NFT to User.
    """
    
    # Configuration
    TICKET_PRICE = Int(1000000) # 1 Algo
    
    # Arguments
    # 0: "buy"
    # 1: asset_id (to verify which asset to request/send)
    
    method = Txn.application_args[0]
    asset_id_arg = Btoi(Txn.application_args[1])
    
    # Verify Payment transaction accompanies this call
    # We assume the payment is in the atomic group at index -1 (previous)
    
    # But for simplicity, we can just look at ANY payment to the contract in the group?
    # Better: User calls App, and ITXN logic handles it.
    # To check payment: Gtxn[index].type_enum == Payment
    
    # Let's keep it simple: Use "buy" method.
    # We require a payment transaction to the App Account in the group.
    
    valid_payment = Assert(
        And(
            Gtxn[0].type_enum() == TxnType.Payment,
            Gtxn[0].receiver() == Global.current_application_address(),
            Gtxn[0].amount() >= TICKET_PRICE
        )
    )
    
    # Logic to dispense asset
    dispense_ticket = Seq([
        valid_payment,
        Assert(Txn.assets[0] == asset_id_arg), # Verify asset is in foreign assets
        
        # Inner Transaction: Asset Transfer
        InnerTxnBuilder.Begin(),
        InnerTxnBuilder.SetFields({
            TxnField.type_enum: TxnType.AssetTransfer,
            TxnField.xfer_asset: Txn.assets[0],
            TxnField.asset_receiver: Txn.sender(),
            TxnField.asset_amount: Int(1),
            TxnField.fee: Int(0) # Caller covers fees
        }),
        InnerTxnBuilder.Submit(),
        Approve()
    ])
    
    # Creator claiming logic (to get funds out)
    withdraw_funds = Seq([
        Assert(Txn.sender() == Global.creator_address()),
        InnerTxnBuilder.Begin(),
        InnerTxnBuilder.SetFields({
            TxnField.type_enum: TxnType.Payment,
            TxnField.receiver: Txn.sender(),
            TxnField.amount: Int(0), # Close remainder
            TxnField.close_remainder_to: Txn.sender()
        }),
        InnerTxnBuilder.Submit(),
        Approve()
    ])
    
    # Contract Setup (Opt-In to Asset)
    # The contract must opt-in to the asset to hold it.
    # Trigger by Creator passing "optin_asset"
    optin_asset = Seq([
        Assert(Txn.sender() == Global.creator_address()),
        InnerTxnBuilder.Begin(),
        InnerTxnBuilder.SetFields({
            TxnField.type_enum: TxnType.AssetTransfer,
            TxnField.xfer_asset: Txn.assets[0],
            TxnField.asset_receiver: Global.current_application_address(),
            TxnField.asset_amount: Int(0)
        }),
        InnerTxnBuilder.Submit(),
        Approve()
    ])

    program = Cond(
        [Txn.application_id() == Int(0), Approve()],
        [Txn.on_completion() == OnComplete.DeleteApplication, Return(Int(0))],
        [Txn.on_completion() == OnComplete.UpdateApplication, Return(Int(1))],
        [Txn.on_completion() == OnComplete.OptIn, Approve()],
        [Txn.on_completion() == OnComplete.CloseOut, Approve()],
        [Txn.on_completion() == OnComplete.NoOp, Cond(
            [method == Bytes("buy"), dispense_ticket],
            [method == Bytes("withdraw"), withdraw_funds],
            [method == Bytes("setup"), optin_asset]
        )]
    )

    return compileTeal(program, Mode.Application, version=6)

def clear_state_program():
    return compileTeal(Return(Int(1)), Mode.Application, version=6)

if __name__ == "__main__":
    with open("contracts/nft_ticket.teal", "w") as f:
        f.write(approval_program())
    with open("contracts/nft_clear.teal", "w") as f:
        f.write(clear_state_program())
