import httpx
import random

class OdooAuthError(Exception):
    pass

async def odoo_jsonrpc_call(url, service, method, args):
    payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "service": service,
            "method": method,
            "args": args
        },
        "id": random.randint(0, 1000000000)
    }
    headers = {"Content-Type": "application/json"}
    async with httpx.AsyncClient() as client:
        response = await client.post(url, json=payload, headers=headers)
        response.raise_for_status()  # Raise an exception for HTTP errors
        return response.json()


async def odoo_http_call_controller(base_url: str, db: str, login: str, password: str,
                                    route_path: str, json_body: dict):
    """Login to Odoo web session, then call a JSON http.route controller.

    - base_url: e.g. http://localhost:8069
    - route_path: e.g. /api/balance_sheet/by_company
    - json_body: payload expected by the controller (NOT JSON-RPC envelope)
    """
    async with httpx.AsyncClient(base_url=base_url, follow_redirects=True) as client:
        auth_payload = {
            "jsonrpc": "2.0",
            "params": {
                "db": db,
                "login": login,
                "password": password,
            },
        }
        auth_resp = await client.post("/web/session/authenticate", json=auth_payload)
        auth_resp.raise_for_status()
        auth_json = auth_resp.json()
        # Odoo returns {"jsonrpc":"2.0","id":...,"result":{...}}
        if not isinstance(auth_json, dict) or "result" not in auth_json:
            raise OdooAuthError("Odoo authentication failed")

        # Now call the controller route with provided JSON
        ctrl_resp = await client.post(route_path, json=json_body)
        ctrl_resp.raise_for_status()
        return ctrl_resp.json()
