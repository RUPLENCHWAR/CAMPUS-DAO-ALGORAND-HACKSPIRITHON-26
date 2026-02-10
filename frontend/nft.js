// nft.js
document.getElementById('buy-ticket-btn').addEventListener('click', async () => {
    if (!checkWallet()) return;
    const appId = window.AppConfig.nft_app_id;
    const assetId = window.AppConfig.nft_asset_id;
    const appAddress = algosdk.getApplicationAddress(appId);

    if (!assetId) { alert("Asset ID missing"); return; }

    try {
        if (window.DEMO_MODE) {
            document.getElementById('nft-log').innerText = "Processing Demo Purchase...";
            document.getElementById('nft-log').style.display = 'block';
            setTimeout(() => {
                document.getElementById('nft-log').innerHTML = `
                    <strong>Ticket Purchased! (Demo)</strong><br>
                    You now own 1 CPTKT.<br>
                    <em>NFT minted in simulation.</em>
                `;
            }, 2000);
            return;
        }

        const params = await algodClient.getTransactionParams().do();
        params.fee = 2000; // Cover inner txn
        params.flatFee = true;

        // 1. Opt-In to Asset (User must opt-in to receive ASA)
        // We'll check via indexer ideally, but for now just try to opt-in or skip?
        // Let's assume user needs to opt-in first in a separate TX or we group it.
        // Group: [OptInAsset, Payment, AppCall]

        const optInTxn = algosdk.makeAssetTransferTxnWithSuggestedParamsFromObject({
            from: window.UserWallet.addr,
            to: window.UserWallet.addr,
            assetIndex: assetId,
            amount: 0,
            suggestedParams: params
        });

        // 2. Payment (1 Algo)
        const payTxn = algosdk.makePaymentTxnWithSuggestedParamsFromObject({
            from: window.UserWallet.addr,
            to: appAddress,
            amount: 1000000, // 1 ALGO
            suggestedParams: params
        });

        // 3. App Call ("buy")
        // We must pass the asset ID in foreign assets
        const appTxn = algosdk.makeApplicationNoOpTxn(
            window.UserWallet.addr,
            params,
            appId,
            [new Uint8Array(Buffer.from("buy")), algosdk.encodeUint64(assetId)],
            undefined,
            undefined,
            [assetId] // Foreign Assets
        );

        algosdk.assignGroupID([optInTxn, payTxn, appTxn]);

        const signedOptIn = optInTxn.signTxn(window.UserWallet.sk);
        const signedPay = payTxn.signTxn(window.UserWallet.sk);
        const signedApp = appTxn.signTxn(window.UserWallet.sk);

        document.getElementById('nft-log').innerText = "Processing Purchase...";
        document.getElementById('nft-log').style.display = 'block';

        const { txId } = await algodClient.sendRawTransaction([signedOptIn, signedPay, signedApp]).do();

        await waitForConfirmation(txId);

        document.getElementById('nft-log').innerHTML = `
            <strong>Ticket Purchased!</strong><br>
            You now own 1 CPTKT.<br>
            <a href='https://testnet.explorer.perawallet.app/tx/${txId}' target='_blank'>View Tx</a>
        `;

    } catch (e) {
        // If opt-in fails (already opted in), we might want to retry without it.
        // For hackathon simplicity, we just show error.
        console.error(e);
        alert("Purchase Failed (Did you already opt-in?): " + e.message);
    }
});
