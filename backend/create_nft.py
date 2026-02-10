from algosdk.v2client import algod
from algosdk import account, mnemonic
from algosdk.transaction import AssetConfigTxn
import json

# --- CONFIGURATION ---
CREATOR_MNEMONIC = "split identify sure token asset vintage ritual diamond toss find subway agent educate choice style prison drink inflict ill disease sentence liberty ill ability carry"
ALGOD_ADDRESS = "https://testnet-api.algonode.cloud"
ALGOD_TOKEN = ""

def get_client():
    return algod.AlgodClient(ALGOD_TOKEN, ALGOD_ADDRESS)

def wait_for_confirmation(client, txid):
    last_round = client.status().get('last-round')
    txinfo = client.pending_transaction_info(txid)
    while not (txinfo.get('confirmed-round') and txinfo.get('confirmed-round') > 0):
        print("Waiting for confirmation...")
        last_round += 1
        client.status_after_block(last_round)
        txinfo = client.pending_transaction_info(txid)
    return txinfo

def main():
    try:
        creator_sk = mnemonic.to_private_key(CREATOR_MNEMONIC)
        creator_addr = account.address_from_private_key(creator_sk)
    except:
        print("Invalid Mnemonic")
        return

    client = get_client()
    params = client.suggested_params()

    print(f"Minting NFT Ticket from {creator_addr}...")

    # Create Asset: "Campus Party Ticket"
    txn = AssetConfigTxn(
        sender=creator_addr,
        sp=params,
        total=1000,           # 1000 Tickets
        default_frozen=False,
        unit_name="CPTKT",
        asset_name="Campus Party Ticket 2024",
        manager=creator_addr,
        reserve=creator_addr,
        freeze=creator_addr,
        clawback=creator_addr,
        url="https://campuspay.dao/ticket.json", # Demo URL
        decimals=0            # NFT/Ticket is indivisible
    )

    signed_txn = txn.sign(creator_sk)
    tx_id = signed_txn.transaction_id
    
    client.send_transaction(signed_txn)
    wait_for_confirmation(client, tx_id)

    response = client.pending_transaction_info(tx_id)
    asset_id = response['asset-index']
    
    print(f"SUCCESS! Asset Created. ID: {asset_id}")
    
    # Update config.json if exists
    try:
        with open("frontend/config.json", "r") as f:
            config = json.load(f)
    except:
        config = {}
    
    config['nft_asset_id'] = asset_id
    
    with open("frontend/config.json", "w") as f:
        json.dump(config, f)
    print("Updated frontend/config.json")

if __name__ == "__main__":
    main()
