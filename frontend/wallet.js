// wallet.js - Shared Wallet State

const algodClient = new algosdk.Algodv2('', 'https://testnet-api.algonode.cloud', '');

window.UserWallet = {
    addr: null,
    sk: null,
    isConnected: false
};

const connectBtn = document.getElementById('connect-btn');
const statusSpan = document.getElementById('wallet-status');
const addressSpan = document.getElementById('wallet-address');

connectBtn.addEventListener('click', () => {
    // DEMO MODE BYPASS
    if (window.DEMO_MODE) {
        window.UserWallet.addr = "DEMO-USER-WALLET-ADDRESS-ALGO-TESTNET";
        window.UserWallet.isConnected = true;

        statusSpan.innerText = "Connected (Demo)";
        statusSpan.style.color = "#2ecc71";
        addressSpan.innerText = "DEMO...TESTNET";
        connectBtn.style.display = 'none';

        alert("Wallet Connected (Demo Mode)");
        return;
    }

    // Demo Mnemonic Input for Hackathon
    const mnemonic = prompt("Enter TestNet Mnemonic (25 words):");
    if (!mnemonic) return;

    try {
        const account = algosdk.mnemonicToSecretKey(mnemonic);
        window.UserWallet.addr = account.addr;
        window.UserWallet.sk = account.sk;
        window.UserWallet.isConnected = true;

        statusSpan.innerText = "Connected";
        statusSpan.style.color = "#2ecc71";
        addressSpan.innerText = account.addr;
        connectBtn.style.display = 'none';

        alert("Wallet Connected!");
    } catch (e) {
        alert("Invalid Mnemonic!");
        console.error(e);
    }
});

function checkWallet() {
    if (!window.UserWallet.isConnected) {
        alert("Please connect wallet first!");
        return false;
    }
    return true;
}

// Helper to wait for conf
async function waitForConfirmation(txId) {
    const status = await algosdk.waitForConfirmation(algodClient, txId, 4);
    return status;
}
