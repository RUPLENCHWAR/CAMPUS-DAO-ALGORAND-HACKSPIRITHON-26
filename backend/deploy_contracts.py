import base64
import os
import sys
import json
from algosdk import account, mnemonic
from algosdk.v2client import algod
from algosdk.transaction import ApplicationCreateTxn, StateSchema, OnComplete

# --- CONFIGURATION ---
CREATOR_MNEMONIC = "split identify sure token asset vintage ritual diamond toss find subway agent educate choice style prison drink inflict ill disease sentence liberty ill ability carry"
ALGOD_ADDRESS = "https://testnet-api.algonode.cloud"
ALGOD_TOKEN = ""

def get_client():
    return algod.AlgodClient(ALGOD_TOKEN, ALGOD_ADDRESS)

def compile_program(client, source_path):
    with open(source_path, "r") as f:
        source = f.read()
    compile_response = client.compile(source)
    return base64.b64decode(compile_response['result'])

def wait_for_confirmation(client, txid):
    last_round = client.status().get('last-round')
    txinfo = client.pending_transaction_info(txid)
    while not (txinfo.get('confirmed-round') and txinfo.get('confirmed-round') > 0):
        print("Waiting for confirmation...")
        last_round += 1
        client.status_after_block(last_round)
        txinfo = client.pending_transaction_info(txid)
    return txinfo

def deploy(client, creator_sk, creator_addr, approval_path, clear_path, name):
    print(f"Deploying {name}...")
    
    approval_program = compile_program(client, approval_path)
    clear_program = compile_program(client, clear_path)
    
    # Schema defaults (can be adjusted per app if needed)
    global_schema = StateSchema(num_uints=1, num_byte_slices=1)
    local_schema = StateSchema(num_uints=0, num_byte_slices=0)
    
    params = client.suggested_params()
    
    txn = ApplicationCreateTxn(
        sender=creator_addr,
        sp=params,
        on_complete=OnComplete.NoOpOC,
        approval_program=approval_program,
        clear_program=clear_program,
        global_schema=global_schema,
        local_schema=local_schema
    )
    
    signed_txn = txn.sign(creator_sk)
    tx_id = signed_txn.transaction_id
    
    client.send_transaction(signed_txn)
    wait_for_confirmation(client, tx_id)
    
    response = client.pending_transaction_info(tx_id)
    app_id = response['application-index']
    print(f" -> {name} Deployed: App ID {app_id}")
    return app_id

def main():
    try:
        creator_sk = mnemonic.to_private_key(CREATOR_MNEMONIC)
        creator_addr = account.address_from_private_key(creator_sk)
    except:
        print("Invalid Mnemonic in backend/deploy_contracts.py")
        return

    client = get_client()
    
    apps = {}
    
    # 1. Expense Split
    apps['expense_app_id'] = deploy(client, creator_sk, creator_addr, 
                                    "contracts/expense_approval.teal", "contracts/expense_clear.teal", "ExpenseApp")

    # 2. Fund Lock
    apps['fund_app_id'] = deploy(client, creator_sk, creator_addr, 
                                 "contracts/fund_lock.teal", "contracts/fund_clear.teal", "FundLockApp")

    # 3. NFT Ticket
    apps['nft_app_id'] = deploy(client, creator_sk, creator_addr, 
                                "contracts/nft_ticket.teal", "contracts/nft_clear.teal", "NFTTicketApp")
    
    print("\n--- DEPLOYMENT COMPLETE ---")
    print(json.dumps(apps, indent=2))
    
    # Save to file for frontend to read (optional, but good for dev)
    with open("frontend/config.json", "w") as f:
        json.dump(apps, f)
    print("Saved to frontend/config.json")

if __name__ == "__main__":
    main()
