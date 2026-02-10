// event.js
document.getElementById('deposit-btn').addEventListener('click', async () => {
    if (!checkWallet()) return;
    const appId = window.AppConfig.fund_app_id;
    const appAddress = algosdk.getApplicationAddress(appId);

    const amount = parseInt(document.getElementById('fund-amount').value);

    try {
        if (window.DEMO_MODE) {
            document.getElementById('fund-log').innerText = `Processing Demo Deposit...`;
            document.getElementById('fund-log').style.display = 'block';
            setTimeout(() => {
                document.getElementById('fund-log').innerHTML = `<strong>Deposit Successful! (Demo)</strong> Funds locked in contract.`;
            }, 1500);
            return;
        }

        const params = await algodClient.getTransactionParams().do();

        // Simple Payment to App Address
        // We can just send Algos, or call the app with a NoOp to "record" it more explicitly using our contract logic if we want.
        // Our contract doesn't explicitly look for a deposit method, it just holds funds.
        // BUT, strict ASC1 usually requires an App Call to verify or update state?
        // Actually, anyone can pay an address.
        // Let's make an App Call with the payment to be "Smart".

        const payTxn = algosdk.makePaymentTxnWithSuggestedParamsFromObject({
            from: window.UserWallet.addr,
            to: appAddress,
            amount: amount,
            suggestedParams: params
        });

        // Group with an App Call (Optional but good practice for "Deposit" event)
        const appTxn = algosdk.makeApplicationNoOpTxn(
            window.UserWallet.addr,
            params,
            appId,
            [new Uint8Array(Buffer.from("deposit"))] // Just a dummy arg or specific method if defined
        );

        algosdk.assignGroupID([payTxn, appTxn]);

        const signedPay = payTxn.signTxn(window.UserWallet.sk);
        const signedApp = appTxn.signTxn(window.UserWallet.sk);

        const { txId } = await algodClient.sendRawTransaction([signedPay, signedApp]).do();

        document.getElementById('fund-log').innerText = `Depositing... Tx: ${txId}`;
        document.getElementById('fund-log').style.display = 'block';

        await waitForConfirmation(txId);
        document.getElementById('fund-log').innerHTML = `<strong>Deposit Successful!</strong> Funds locked in contract.`;

    } catch (e) {
        console.error(e);
        alert("Deposit Failed: " + e.message);
    }
});

document.getElementById('withdraw-btn').addEventListener('click', async () => {
    if (!checkWallet()) return;
    const appId = window.AppConfig.fund_app_id;
    const amount = parseInt(document.getElementById('withdraw-amount').value);

    try {
        const params = await algodClient.getTransactionParams().do();
        // Inner transaction fee needs to be covered. We can increase fee here.
        params.fee = 2000;
        params.flatFee = true;

        const txn = algosdk.makeApplicationNoOpTxn(
            window.UserWallet.addr,
            params,
            appId,
            [new Uint8Array(Buffer.from("withdraw")), algosdk.encodeUint64(amount)]
        );

        const signedTxn = txn.signTxn(window.UserWallet.sk);
        const { txId } = await algodClient.sendRawTransaction(signedTxn).do();

        document.getElementById('fund-log').innerText = `Withdrawing... Tx: ${txId}`;
        document.getElementById('fund-log').style.display = 'block';

        await waitForConfirmation(txId);
        document.getElementById('fund-log').innerHTML = `<strong>Withdrawal Successful!</strong> Funds sent to creator.`;

    } catch (e) {
        console.error(e);
        alert("Withdraw Failed (Are you the creator?): " + e.message);
    }
});
