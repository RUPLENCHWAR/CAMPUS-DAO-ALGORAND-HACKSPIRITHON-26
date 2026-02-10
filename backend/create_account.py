from algosdk import account, mnemonic

def generate_algorand_keypair():
    private_key, address = account.generate_account()
    passphrase = mnemonic.from_private_key(private_key)
    
    print("---------------------------------------------")
    print("NEW ALGORAND TESTNET ACCOUNT GENERATED")
    print("---------------------------------------------")
    print(f"Address:  {address}")
    print(f"Mnemonic: {passphrase}")
    print("---------------------------------------------")
    print("Step 1: Copy the 'Mnemonic' (25 words) and paste it into:")
    print("        - backend/deploy_contracts.py (CREATOR_MNEMONIC)")
    print("        - backend/create_nft.py (CREATOR_MNEMONIC)")
    print("        - backend/send_payment.py (CREATOR_MNEMONIC)")
    print("\nStep 2: Copy the 'Address' and go to the TestNet Dispenser to get free Algos:")
    print("        https://testnet.algorand.network/dispenser")
    print("        (or search 'Algorand TestNet Dispenser')")
    print("---------------------------------------------")

if __name__ == "__main__":
    generate_algorand_keypair()
