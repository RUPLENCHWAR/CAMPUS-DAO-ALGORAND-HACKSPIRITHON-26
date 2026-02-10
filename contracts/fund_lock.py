from pyteal import *

def approval_program():
    """
    Event Fund Lock Contract
    - Users can specificy funds to deposit (via simple payment to escrow).
    - Creator can withdraw funds.
    """
    
    # State Keys
    creator_key = Bytes("creator")
    
    # Initialization: access the creator
    handle_creation = Seq([
        App.globalPut(creator_key, Txn.sender()),
        Return(Int(1))
    ])

    # Withdraw logic: Only Creator can call "withdraw"
    # Args: ["withdraw", amount]
    withdraw_amount = Btoi(Txn.application_args[1])
    
    handle_withdraw = Seq([
        Assert(Txn.sender() == App.globalGet(creator_key)),
        InnerTxnBuilder.Begin(),
        InnerTxnBuilder.SetFields({
            TxnField.type_enum: TxnType.Payment,
            TxnField.receiver: Txn.sender(),
            TxnField.amount: withdraw_amount,
            TxnField.fee: Int(0) # Use the caller's fee pooling or settable
        }),
        InnerTxnBuilder.Submit(),
        Approve()
    ])

    # Routing
    method = Txn.application_args[0]
    
    program = Cond(
        [Txn.application_id() == Int(0), handle_creation],
        [Txn.on_completion() == OnComplete.DeleteApplication, Return(Int(0))], # Disallow delete for now
        [Txn.on_completion() == OnComplete.UpdateApplication, Return(Int(1))], # Allow update for hackathon iteration
        [Txn.on_completion() == OnComplete.OptIn, Return(Int(1))],
        [Txn.on_completion() == OnComplete.CloseOut, Return(Int(1))],
        [Txn.on_completion() == OnComplete.NoOp, Cond(
            [method == Bytes("withdraw"), handle_withdraw],
            # Allow generic NoOps (e.g. for simple logging/testing)
            [Int(1), Approve()]
        )]
    )

    return compileTeal(program, Mode.Application, version=6)

def clear_state_program():
    return compileTeal(Return(Int(1)), Mode.Application, version=6)

if __name__ == "__main__":
    with open("contracts/fund_lock.teal", "w") as f:
        f.write(approval_program())
    with open("contracts/fund_clear.teal", "w") as f:
        f.write(clear_state_program())
