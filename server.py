import time
import lighter
from fastapi import FastAPI
from fastapi.responses import JSONResponse

BASE_URL = "https://mainnet.zklighter.elliot.ai"

API_KEY_PRIVATE_KEY = "你的privatekey"
ACCOUNT_INDEX = 303788
API_KEY_INDEX = 222

app = FastAPI()


async def get_auth_token():

    signer = lighter.SignerClient(
        url=BASE_URL,
        api_private_keys={API_KEY_INDEX: API_KEY_PRIVATE_KEY},
        account_index=ACCOUNT_INDEX
    )

    deadline = int(time.time()) + 600

    auth_token, err = signer.create_auth_token_with_expiry(
        deadline=deadline
    )

    await signer.close()

    if err:
        raise Exception(err)

    return auth_token


@app.get("/account")
async def account():

    try:

        token = await get_auth_token()

        client = lighter.ApiClient(
            configuration=lighter.Configuration(
                host=BASE_URL,
                access_token=token
            )
        )

        account_api = lighter.AccountApi(client)

        detailed_accounts = await account_api.account(
            by="index",
            value=str(ACCOUNT_INDEX)
        )

        await client.close()

        if not detailed_accounts.accounts:
            return {"pnl": 0}

        acc = detailed_accounts.accounts[0]

        total_pnl = 0

        if acc.positions:
            for pos in acc.positions:

                unreal = float(pos.unrealized_pnl or 0)
                real = float(pos.realized_pnl or 0)

                total_pnl += unreal + real

        return {"pnl": total_pnl}

    except Exception as e:

        return JSONResponse(
            {"error": str(e)},
            status_code=500
        )