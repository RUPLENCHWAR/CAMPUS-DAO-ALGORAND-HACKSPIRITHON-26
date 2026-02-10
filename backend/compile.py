import os

# Ensure contracts directory is in path or handled
# We will just execute the python files directly which write the TEAL files

def compile_all():
    contracts = [
        "contracts/expense_split.py",
        "contracts/fund_lock.py",
        "contracts/nft_ticket.py"
    ]
    
    print("Compiling Contracts...")
    for contract in contracts:
        print(f" -> {contract}")
        # Execute the script
        result = os.system(f"python {contract}")
        if result != 0:
            print(f"Error compiling {contract}")
            exit(1)
    
    print("All contracts compiled successfully to .teal files.")

if __name__ == "__main__":
    compile_all()
