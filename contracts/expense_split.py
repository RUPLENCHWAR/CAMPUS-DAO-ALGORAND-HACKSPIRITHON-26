from pyteal import *

def approval_program():
    """
    Smart contract to calculate per-person share of an expense.
    Args:
        0: Total Amount (Int)
        1: Number of Members (Int)
    """
    
    # Read arguments
    total_amount = Btoi(Txn.application_args[0])
    num_members = Btoi(Txn.application_args[1])
    
    # Calculate share
    # We use basic integer division. PyTeal handles this safely.
    share = total_amount / num_members
    
    # Logic for handling application calls
    handle_noop = Seq([
        # Assert that we have exactly 2 arguments
        Assert(Txn.application_args.length() == Int(2)),
        
        # Assert number of members is greater than 0 to avoid division by zero
        Assert(num_members > Int(0)),
        
        # Log the calculated share to the blockchain
        # We convert the integer share to bytes using Itob for logging
        Log(Itob(share)),
        
        # Approve the transaction
        Return(Int(1))
    ])

    handle_creation = Return(Int(1))
    handle_optin = Return(Int(1))
    handle_closeout = Return(Int(1))
    handle_update = Return(Int(1))
    handle_delete = Return(Int(1))

    program = Cond(
        [Txn.application_id() == Int(0), handle_creation],
        [Txn.on_completion() == OnComplete.NoOp, handle_noop],
        [Txn.on_completion() == OnComplete.OptIn, handle_optin],
        [Txn.on_completion() == OnComplete.CloseOut, handle_closeout],
        [Txn.on_completion() == OnComplete.UpdateApplication, handle_update],
        [Txn.on_completion() == OnComplete.DeleteApplication, handle_delete]
    )

    return compileTeal(program, Mode.Application, version=6)

def clear_state_program():
    return compileTeal(Return(Int(1)), Mode.Application, version=6)

if __name__ == "__main__":
    # Compile the programs
    with open("expense_approval.teal", "w") as f:
        f.write(approval_program())
    with open("expense_clear.teal", "w") as f:
        f.write(clear_state_program())
