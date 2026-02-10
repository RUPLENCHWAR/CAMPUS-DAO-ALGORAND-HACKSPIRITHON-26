// expense.js
document.getElementById('split-btn').addEventListener('click', async () => {
    if (!checkWallet()) return;

    const appId = window.AppConfig.expense_app_id;
    if (!appId) { alert("App ID not found in config.json"); return; }

    const amount = parseInt(document.getElementById('expense-amount').value);
    const members = parseInt(document.getElementById('expense-members').value);

    // Call Application
    try {
        if (window.DEMO_MODE) {
            // SIMULATED SUCCESS
            document.getElementById('expense-log').innerText = `Processing Demo Transaction...`;
            document.getElementById('expense-log').style.display = 'block';

            setTimeout(() => {
                document.getElementById('expense-log').innerHTML =
                    `<strong>Success! (Demo)</strong><br>Share per person: ${amount / members} MicroAlgos<br>` +
                    `<em>Transaction recorded on local demo state.</em>`;
            }, 1500);
            return;
        }

        const params = await algodClient.getTransactionParams().do();
        const args = [algosdk.encodeUint64(amount), algosdk.encodeUint64(members)];

        const txn = algosdk.makeApplicationNoOpTxn(
            window.UserWallet.addr,
            params,
            appId,
            args
        );

        const signedTxn = txn.signTxn(window.UserWallet.sk);
        const { txId } = await algodClient.sendRawTransaction(signedTxn).do();

        document.getElementById('expense-log').innerText = `Processing Tx: ${txId}...`;
        document.getElementById('expense-log').style.display = 'block';

        const result = await waitForConfirmation(txId);

        // Parse Log
        if (result.logs && result.logs.length > 0) {
            // Log is the share
            const logBytes = result.logs[0];
            let value = BigInt(0);
            for (const byte of logBytes) {
                value = (value << BigInt(8)) + BigInt(byte);
            }
            document.getElementById('expense-log').innerHTML =
                `<strong>Success!</strong><br>Share per person: ${Number(value)} MicroAlgos<br>` +
                `<a href='https://testnet.explorer.perawallet.app/tx/${txId}' target='_blank'>View on Explorer</a>`;
        }
    } catch (e) {
        console.error(e);
        alert("Transaction Failed: " + e.message);
    }
});
