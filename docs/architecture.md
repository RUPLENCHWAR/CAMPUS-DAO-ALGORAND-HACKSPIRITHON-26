# CampusPay DAO Architecture

## System Overview
CampusPay DAO is a decentralized application built on the Algorand Blockchain (TestNet).

## Components

### 1. Smart Contracts (PyTeal)
- **Expense Split (`expense_split.py`)**: Stateless logic (or simple state) to log shared expenses.
- **Fund Lock (`fund_lock.py`)**: Stateful contract acting as an escrow. Receives funds from users, allows withdrawal only by the creator.
- **NFT Ticket (`nft_ticket.py`)**: Smart contract that acts as a vending machine. Uses Inner Transactions to transfer an ASA (Ticket) when a payment is received.

### 2. Backend Scripts (Python/AlgoSDK)
- `compile.py`: Compiles PyTeal to TEAL.
- `deploy_contracts.py`: Deploys contracts and saves App IDs to `frontend/config.json`.
- `create_nft.py`: Mints the Ticket ASA and saves Asset ID to `frontend/config.json`.

### 3. Frontend (Vanilla JS)
- `index.html`: Single Page Application (SPA) structure.
- `wallet.js`: Manages Pera/Algorand wallet connection (or demo mnemonic).
- `config.json`: Auto-generated file containing App IDs and Asset IDs.

## Data Flow
1. **User Connects Wallet**: Frontend initializes `algosdk`.
2. **User Splits Expense**: Frontend calls `ExpenseApp` -> Contract Logs Share -> Frontend displays log.
3. **User Deposits Fund**: Frontend sends Algo Payment to `FundLockApp` address. Contract holds funds.
4. **User Buys Ticket**: 
   - User Opts-In to Ticket ASA.
   - User sends 1 Algo to `NFTTicketApp`.
   - `NFTTicketApp` verifies payment and sends Inner Transaction (AssetTransfer) to User.
