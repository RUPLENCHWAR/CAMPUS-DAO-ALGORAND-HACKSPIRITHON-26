import base64
import os
import sys

# Ensure we can import algosdk
try:
    from algosdk import account, mnemonic
    from algosdk.v2client import algod
    from algosdk.transaction import ApplicationCreateTxn, StateSchema, OnComplete
except ImportError:
    print("Please install algosdk: pip install py-algorand-sdk")
    sys.exit(1)

# --- CONFIGURATION ---
# Replace with your 25-word mnemonic for the TestNet account
# WARNING: Never commit real mnemonics to version control.
CREATOR_MNEMONIC = "YOUR 25 WORD MNEMONIC GOES HERE"

# Algorand TestNet (AlgoNode)
ALGOD_ADDRESS = "https://testnet-api.algonode.cloud"
ALGOD_TOKEN = ""
# ---------------------

def get_algod_client():
    return algod.AlgodClient(ALGOD_TOKEN, ALGOD_ADDRESS)

def compile_program(client, source_code):
    compile_response = client.compile(source_code)
    return base64.b64decode(compile_response['result'])

def wait_for_confirmation(client, txid):
    last_round = client.status().get('last-round')
    txinfo = client.pending_transaction_info(txid)
    while not (txinfo.get('confirmed-round') and txinfo.get('confirmed-round') > 0):
        print("Waiting for confirmation...")
        last_round += 1
        client.status_after_block(last_round)
        txinfo = client.pending_transaction_info(txid)
    print("Transaction confirmed in round", txinfo.get('confirmed-round'))

def deploy_app():
    print("Connecting to Algorand TestNet...")
    client = get_algod_client()

    # 1. Read Compiled TEAL files
    # Requires running `python contracts/expense_split.py` first
    approval_path = os.path.join(os.path.dirname(__file__), "../contracts/expense_approval.teal")
    clear_path = os.path.join(os.path.dirname(__file__), "../contracts/expense_clear.teal")

    if not os.path.exists(approval_path) or not os.path.exists(clear_path):
        print("Error: TEAL files not found.")
        print("Please run the PyTeal contract script first using: python contracts/expense_split.py")
        # For convenience, we could try to run it here, but let's keep it simple
        return

    with open(approval_path, "r") as f:
        approval_source = f.read()
    with open(clear_path, "r") as f:
        clear_source = f.read()

    print("Compiling TEAL...")
    approval_program = compile_program(client, approval_source)
    clear_program = compile_program(client, clear_source)

    # 2. Recover Account
    try:
        creator_private_key = mnemonic.to_private_key(CREATOR_MNEMONIC)
        creator_address = account.address_from_private_key(creator_private_key)
        print(f"Deploying from account: {creator_address}")
    except Exception as e:
        print("Invalid Mnemonic. Please update CREATOR_MNEMONIC in backend/deploy.py")
        print(e)
        return

    # 3. Create Application
    # We define schema (0 ints, 0 bytes global/local as we only use Logs)
    global_schema = StateSchema(num_uints=0, num_byte_slices=0)
    local_schema = StateSchema(num_uints=0, num_byte_slices=0)

    params = client.suggested_params()

    txn = ApplicationCreateTxn(
        sender=creator_address,
        sp=params,
        on_complete=OnComplete.NoOpOC,
        approval_program=approval_program,
        clear_program=clear_program,
        global_schema=global_schema,
        local_schema=local_schema
    )

    # Sign and Send
    signed_txn = txn.sign(creator_private_key)
    tx_id = signed_txn.transaction_id

    print(f"Sending Transaction... ID: {tx_id}")
    client.send_transaction(signed_txn)

    wait_for_confirmation(client, tx_id)

    # Get App ID
    transaction_response = client.pending_transaction_info(tx_id)
    app_id = transaction_response['application-index']
    print(f"SUCCESS! CampusPay DAO Application Deployed.")
    print(f"App ID: {app_id}")
    print("Keep this App ID for the frontend!")
    return app_id

if __name__ == "__main__":
    deploy_app()
