# CampusPay DAO - Decentralized Campus Finance

> **Event:** Hackspiration '26 (VIT Pune)  
> **Track:** Track 1: Future of Finance  
> **Team Name:** BUG BUSTERS  
> **Team Members:** Rohan Uplenchwar, Vedika Mali, Anshul Maddiwar  
> **Status:** 100% Complete & Deployed on TestNet

## 🚀 Project Overview
**CampusPay DAO** is a decentralized application built on **Algorand** to modernize campus finance. It directly addresses the **"Future of Finance"** track by eliminating centralized intermediaries for student expenses, event funding, and ticketing.

### Problem & Solution (Track Alignment)
**Problem:** Students currently rely on black-box centralized apps for splitting bills and collecting event funds. This leads to lack of trust, manual verification issues, and no permanent record of settlement.

**Solution:** CampusPay DAO uses **Algorand Smart Contracts** to:
1.  **Split Expenses (transparently):** Math logic is verified on-chain.
2.  **Collect Funds (trustlessly):** An escrow contract ensures funds are only withdrawn by authorized organizers.
3.  **Ticket Events (verifiably):** NFT tickets prevent scalping and fakes.

This aligns perfectly with **Track 1**, focusing on "real campus use cases, low transaction complexity, and clear user experience."

---

## 🛠️ Technical Architecture
-   **Blockchain**: Algorand TestNet
-   **Languages**: PyTeal (Smart Contracts), Python (Backend), JavaScript (Frontend)
-   **Tools**: VS Code, AlgoNode, Pera Wallet

## 📂 Project Structure
```
CampusPay-DAO/
├── contracts/          # PyTeal Smart Contracts
│   ├── expense_split.py
│   ├── fund_lock.py
│   └── nft_ticket.py
├── backend/            # Deployment & Minting Scripts
│   ├── deploy_contracts.py
│   └── create_nft.py
├── frontend/           # User Interface
│   ├── index.html      # Main Dashboard
│   ├── wallet.js       # Wallet Logic
│   ├── config.json     # Auto-generated App IDs
└── docs/               # Architecture Diagrams
```

---

## ⚡ Deployment Guide (How to Run)

### Prerequisites
-   Python 3.x
-   Git
-   Algorand TestNet Account Mnemonic

### Step 1: Install Dependencies
```bash
cd CampusPay-DAO
pip install -r requirements.txt
```

### Step 2: Configure & Deploy
1.  Open `backend/deploy_contracts.py` and `backend/create_nft.py`.
2.  Replace `CREATOR_MNEMONIC` with your 25-word TestNet mnemonic.
3.  Run the deployment suite:
    ```bash
    # Compile all contracts
    python backend/compile.py
    
    # Deploy Contracts (Generates frontend/config.json)
    python backend/deploy_contracts.py
    
    # Mint NFT Tickets (Updates frontend/config.json)
    python backend/create_nft.py
    ```

### Step 3: Launch Frontend
Simply open `frontend/index.html` in your browser.
*(No server required, but `Live Server` extension in VS Code is recommended).*

---

## 🧪 Testing the Features

1.  **Connect Wallet**: Click "Connect" and enter your TestNet mnemonic.
2.  **Split Expense**: Go to "Split Expenses", enter amount/members, and sign. Check the "Explorer" link for proof.
3.  **Event Fund**: Go to "Event Fund", enter amount, and Deposit. Funds are moved to the contract address.
4.  **Buy Ticket**: Go to "NFT Tickets". Ensure you have >1 Algo. Click "Buy Ticket". The smart contract will send you an exclusive NFT!

---

## 🏆 Hackathon Checklist
-   [x] **Real Blockchain Usage**: Transactions are real, on TestNet.
-   [x] **Smart Contracts**: 3 Custom PyTeal contracts.
-   [x] **NFT Integration**: Real ASA minting and transfer logic.
-   [x] **Completeness**: End-to-end flow works.

*Built with ❤️ by Team BUG BUSTERS*
