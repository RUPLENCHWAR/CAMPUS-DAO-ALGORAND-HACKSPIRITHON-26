// Algorand TestNet Client (AlgoNode)
const algodToken = '';
const algodServer = 'https://testnet-api.algonode.cloud';
const algodPort = '';
const algodClient = new algosdk.Algodv2(algodToken, algodServer, algodPort);

let userAccount = "";

// Simple "Mock" Wallet Connection for Hackathon Demo purposes
// In a production app, integrate PeraConnect or AlgoSigner explicitly.
// Here we simulate the connection flow or ask for a mnemonic for real testing if needed,
// but for "User Actions" we will assume the user has a Mnemonic they can enter 
// IF they want to really sign, OR we can mock the sign if it's just a demo UI.
//
// HOWEVER, the requirement asks for "Real Algorand SDK usage". 
// To keep it simple and runnable without complex wallet plugins, we will ask the user 
// to enter their mnemonic in a prompt for the "Connect" phase, 
// stored only in memory for the session.

document.getElementById('connect-btn').addEventListener('click', async () => {
    // For a real generic wallet, we'd use a WalletConnect standard.
    // For this hackathon demo, we'll use a local account generation/restoration for simplicity.
    const mnemonic = prompt("Enter your 25-word TestNet mnemonic to connect (Local Session):");
    
    if (mnemonic) {
        try {
            const account = algosdk.mnemonicToSecretKey(mnemonic);
            userAccount = account;
            document.getElementById('wallet-status').innerText = "Connected";
            document.getElementById('wallet-status').style.color = "green";
            document.getElementById('account-address').innerText = account.addr;
            document.getElementById('split-btn').disabled = false;
            document.getElementById('connect-btn').style.display = 'none';
            alert("Wallet connected successfully!");
        } catch (e) {
            alert("Invalid mnemonic. Please try again.");
            console.error(e);
        }
    }
});

function waitForConfirmation(algodClient, txId) {
    return algosdk.waitForConfirmation(algodClient, txId, 4);
}

document.getElementById('split-btn').addEventListener('click', async () => {
    const appId = parseInt(document.getElementById('app-id').value);
    const totalAmount = parseInt(document.getElementById('total-amount').value);
    const numMembers = parseInt(document.getElementById('num-members').value);

    if (!appId || !totalAmount || !numMembers) {
        alert("Please fill in all fields.");
        return;
    }

    if (!userAccount) {
        alert("Please connect wallet first.");
        return;
    }

    document.getElementById('split-btn').innerText = "Processing...";
    document.getElementById('split-btn').disabled = true;

    try {
        // Construct Application Call Transaction (NoOp)
        const params = await algodClient.getTransactionParams().do();
        
        // Arguments: [TotalAmount, NumMembers] - matching the PyTeal contract
        // We need to convert integers to Uint8Array for arguments
        const appArgs = [
            algosdk.encodeUint64(totalAmount),
            algosdk.encodeUint64(numMembers)
        ];

        const txn = algosdk.makeApplicationNoOpTxn(
            userAccount.addr,
            params,
            appId,
            appArgs
        );

        // Sign Transaction
        const signedTxn = txn.signTxn(userAccount.sk);
        const txId = txn.txID().toString();

        console.log("Signed transaction with txID: %s", txId);

        // Submit Transaction
        await algodClient.sendRawTransaction(signedTxn).do();

        // Wait for confirmation
        const confirmedTxn = await waitForConfirmation(algodClient, txId);
        
        console.log("Transaction " + txId + " confirmed in round " + confirmedTxn["confirmed-round"]);
        
        // Get the log to see the calculated share
        if(confirmedTxn["logs"] && confirmedTxn["logs"].length > 0) {
            const logBytes = confirmedTxn["logs"][0];
            // Decode log (it was an 8-byte integer)
            // algosdk decodes logs as Uint8Arrays.
            // basic decoding for 64-bit int
            const view = new DataView(logBytes.buffer);
            // Note: This depends on endianness logged by Itob (Big Endian)
            // Itob in PyTeal produces Big Endian 8-byte
            // JS DataView defaults to Big Endian
            // But logBytes might be just the array.
            
            // Let's rely on the math local calculation for display, 
            // but confirm the blockchain transaction succeeded.
            // The user wanted transparency, so the log proves it recorded on chain.
            
            // To properly decode uint64 from bytes in JS:
            // const share = algosdk.decodeUint64(logBytes); // IF it exists in simpler SDK versions or manual:
            // Manual:
            let value = BigInt(0);
            for (const byte of logBytes) {
                value = (value << BigInt(8)) + BigInt(byte);
            }
            
            const share = Number(value);
            
            document.getElementById('result-message').innerHTML = `
                <strong>Success!</strong><br>
                Total: ${totalAmount}<br>
                Members: ${numMembers}<br>
                <strong>Calculated Share per Person: ${share} MicroAlgos</strong><br>
                <em>Logged on Algorand TestNet!</em>
            `;
            document.getElementById('tx-link').href = `https://testnet.explorer.perawallet.app/tx/${txId}`;
            document.getElementById('result').style.display = 'block';
        } else {
             document.getElementById('result-message').innerText = "Transaction confirmed, but no logs found.";
             document.getElementById('result').style.display = 'block';
        }

    } catch (error) {
        console.error(error);
        alert("Error: " + error.message);
    } finally {
        document.getElementById('split-btn').innerText = "Calculate Share on Blockchain";
        document.getElementById('split-btn').disabled = false;
    }
});
