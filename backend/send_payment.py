# Simple utility to send funds manually (optional helper)
from algosdk import account, mnemonic
from algosdk.v2client import algod
from algosdk.transaction import PaymentTxn

CREATOR_MNEMONIC = "split identify sure token asset vintage ritual diamond toss find subway agent educate choice style prison drink inflict ill disease sentence liberty ill ability carry"
ALGOD_ADDRESS = "https://testnet-api.algonode.cloud"
ALGOD_TOKEN = ""

def main():
    try:
        sk = mnemonic.to_private_key(CREATOR_MNEMONIC)
        addr = account.address_from_private_key(sk)
    except:
        return

    client = algod.AlgodClient(ALGOD_TOKEN, ALGOD_ADDRESS)
    params = client.suggested_params()
    
    receiver = input("Receiver Address: ")
    amount = int(input("Amount (MicroAlgos): "))
    
    txn = PaymentTxn(addr, params, receiver, amount)
    signed = txn.sign(sk)
    
    txid = client.send_transaction(signed)
    print(f"Sent: {txid}")

if __name__ == "__main__":
    main()
