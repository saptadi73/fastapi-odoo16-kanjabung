from fastapi import APIRouter, HTTPException
import httpx
from pydantic import ValidationError
from config.odooconnect import Settings
from src.utils.odoo_rpc import odoo_http_call_controller
from src.models.balance_sheet import (
    BalanceSheetFilterCombined, 
    BalanceSheetRequest, 
    BalanceSheetResponse, 
    CompanyRequest,
    CombinedAnalyticResponse,
    FinancialCombinedRequest,
    MultiCompanyRequest,
    EliminationRequest,
    AccountsListRequest,
    AccountsListResponse
    , CompaniesListResponse
)

router = APIRouter(
    prefix="/api/balance_sheet",
    tags=["BalanceSheet"],
)

@router.post("/by_company", response_model=BalanceSheetResponse)
async def get_balance_sheet_by_company(body: BalanceSheetRequest):
    config = Settings()
    # Call the Odoo http.route controller using a session-authenticated request
    # Controller expects payload inside a 'params' wrapper
    payload = {
        "company_id": body.company_id,
        "date_from": body.date_from,
        "date_to": body.date_to,
    }
    try:
        resp = await odoo_http_call_controller(
            base_url=config.OURL,
            db=config.ODATABASE,
            login=config.OUSERNAME,
            password=config.OPASSWORD,
            route_path="/api/balance_sheet/by_company",
            json_body={"params": payload},
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Odoo request failed: {e}")

    # Debug: log response type and size
    try:
        resp_type = type(resp).__name__
        resp_size = len(resp) if hasattr(resp, "__len__") else None
        print(f"[BALANCE_SHEET] Controller response type={resp_type}, size={resp_size}")
        if isinstance(resp, dict):
            sample_keys = list(resp.keys())[:5]
            print(f"[BALANCE_SHEET] Keys(sample)={sample_keys}")
    except Exception:
        pass

    # Unwrap JSON-RPC envelope if present
    data = resp.get("result") if isinstance(resp, dict) and "result" in resp else resp

    # If controller signals error, propagate as 400 with message
    if isinstance(data, dict) and data.get("status") == "error":
        msg = data.get("message") or "Odoo controller returned error"
        raise HTTPException(status_code=400, detail=msg)

    # Validate against response model; raise clear error on mismatch to avoid 500 due to response_model
    if not isinstance(data, dict):
        raise HTTPException(status_code=502, detail="Controller returned non-dict payload")
    try:
        return BalanceSheetResponse(**data)
    except ValidationError as ve:
        raise HTTPException(status_code=502, detail=f"Schema mismatch: {ve}")

@router.get("/companies", response_model=CompaniesListResponse)
async def get_companies():
    config = Settings()
    try:
        async with httpx.AsyncClient(base_url=config.OURL, follow_redirects=True) as client:
            auth_payload = {
                "jsonrpc": "2.0",
                "params": {
                    "db": config.ODATABASE,
                    "login": config.OUSERNAME,
                    "password": config.OPASSWORD,
                },
            }
            auth_resp = await client.post("/web/session/authenticate", json=auth_payload)
            auth_resp.raise_for_status()
            auth_json = auth_resp.json()
            if "result" not in auth_json:
                raise HTTPException(status_code=502, detail="Authentication failed")
            ctrl_resp = await client.get("/api/balance_sheet/companies")
            ctrl_resp.raise_for_status()
            raw = ctrl_resp.json()
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Odoo request failed: {e}")

    data = raw.get("result") if isinstance(raw, dict) and "result" in raw else raw
    if isinstance(data, dict) and data.get("status") == "error":
        msg = data.get("message") or "Odoo controller returned error"
        raise HTTPException(status_code=400, detail=msg)
    if not isinstance(data, dict):
        raise HTTPException(status_code=502, detail="Unexpected payload from Odoo")
    companies = data.get("companies", [])
    try:
        return CompaniesListResponse(status=data.get("status", "success"), companies=companies)
    except ValidationError as ve:
        raise HTTPException(status_code=502, detail=f"Schema mismatch: {ve}")

@router.post("/accounts/list", response_model=AccountsListResponse)
async def get_accounts_list(body: AccountsListRequest):
    config = Settings()
    # Build payload per new controller: optional company_id, search, limit
    payload = {
        "company_id": body.company_id,
        "search": body.search,
        "limit": body.limit,
    }
    try:
        resp = await odoo_http_call_controller(
            base_url=config.OURL,
            db=config.ODATABASE,
            login=config.OUSERNAME,
            password=config.OPASSWORD,
            route_path="/api/accounts/list",
            json_body={"params": payload},
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Odoo request failed: {e}")

    data = resp.get("result") if isinstance(resp, dict) and "result" in resp else resp
    if isinstance(data, dict) and data.get("status") == "error":
        msg = data.get("message") or "Odoo controller returned error"
        raise HTTPException(status_code=400, detail=msg)
    # Ensure required top-level keys exist; adapt shape if Odoo returns raw list
    if isinstance(data, list):
        # Odoo returned just a list of accounts
        try:
            return AccountsListResponse(status="success", total=len(data), accounts=data, company=None)
        except ValidationError as ve:
            raise HTTPException(status_code=502, detail=f"Schema mismatch: {ve}")
    if not isinstance(data, dict):
        raise HTTPException(status_code=502, detail="Unexpected payload type from Odoo")
    try:
        return AccountsListResponse(status=data.get("status","success"), total=data.get("total", len(data.get("accounts", []))), accounts=data.get("accounts", []), company=data.get("company"))
    except ValidationError as ve:
        raise HTTPException(status_code=502, detail=f"Schema mismatch: {ve}")


@router.post("/export/all_move_lines")
async def export_all_move_lines(body: BalanceSheetRequest):
    config = Settings()
    payload = {
        "company_id": body.company_id,
        "date_from": body.date_from,
        "date_to": body.date_to,
    }
    try:
        resp = await odoo_http_call_controller(
            base_url=config.OURL,
            db=config.ODATABASE,
            login=config.OUSERNAME,
            password=config.OPASSWORD,
            route_path="/api/export/all_move_lines",
            json_body={"params": payload},
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Odoo request failed: {e}")
    return resp.get("result") if isinstance(resp, dict) and "result" in resp else resp

@router.post("/export/aggregated_by_account")
async def export_aggregated_by_account(body: BalanceSheetRequest):
    config = Settings()
    payload = {
        "company_id": body.company_id,
        "date_from": body.date_from,
        "date_to": body.date_to,
    }
    try:
        resp = await odoo_http_call_controller(
            base_url=config.OURL,
            db=config.ODATABASE,
            login=config.OUSERNAME,
            password=config.OPASSWORD,
            route_path="/api/export/aggregated_by_account",
            json_body={"params": payload},
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Odoo request failed: {e}")
    return resp.get("result") if isinstance(resp, dict) and "result" in resp else resp

@router.post("/export/income_expense_detail")
async def export_income_expense_detail(body: BalanceSheetRequest):
    config = Settings()
    payload = {
        "company_id": body.company_id,
        "date_from": body.date_from,
        "date_to": body.date_to,
    }
    try:
        resp = await odoo_http_call_controller(
            base_url=config.OURL,
            db=config.ODATABASE,
            login=config.OUSERNAME,
            password=config.OPASSWORD,
            route_path="/api/export/income_expense_detail",
            json_body={"params": payload},
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Odoo request failed: {e}")
    return resp.get("result") if isinstance(resp, dict) and "result" in resp else resp

@router.post("/export/assets_report")
async def asset_report(body: BalanceSheetRequest):
    config = Settings()
    payload = {
        "company_id": body.company_id,
        "date_from": body.date_from,
        "date_to": body.date_to,
    }
    try:
        resp = await odoo_http_call_controller(
            base_url=config.OURL,
            db=config.ODATABASE,
            login=config.OUSERNAME,
            password=config.OPASSWORD,
            route_path="/api/asset/detail_group",
            json_body={"params": payload},
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Odoo request failed: {e}")
    return resp.get("result") if isinstance(resp, dict) and "result" in resp else resp

@router.post("/export/liability_report")
async def export_liability_report(body: BalanceSheetRequest):
    config = Settings()
    payload = {
        "company_id": body.company_id,
        "date_from": body.date_from,
        "date_to": body.date_to,
    }
    try:
        resp = await odoo_http_call_controller(
            base_url=config.OURL,
            db=config.ODATABASE,
            login=config.OUSERNAME,
            password=config.OPASSWORD,
            route_path="/api/liability/liability_group",
            json_body={"params": payload},
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Odoo request failed: {e}")
    return resp.get("result") if isinstance(resp, dict) and "result" in resp else resp

@router.post("/export/equity_report")
async def export_assets_report(body: BalanceSheetRequest):
    config = Settings()
    payload = {
        "company_id": body.company_id,
        "date_from": body.date_from,
        "date_to": body.date_to,
    }
    try:
        resp = await odoo_http_call_controller(
            base_url=config.OURL,
            db=config.ODATABASE,
            login=config.OUSERNAME,
            password=config.OPASSWORD,
            route_path="/api/equity/detail_group",
            json_body={"params": payload},
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Odoo request failed: {e}")
    return resp.get("result") if isinstance(resp, dict) and "result" in resp else resp

@router.post("/export/pl_report")
async def pl_report(body: BalanceSheetRequest):
    config = Settings()
    payload = {
        "company_id": body.company_id,
        "date_from": body.date_from,
        "date_to": body.date_to,
    }
    try:
        resp = await odoo_http_call_controller(
            base_url=config.OURL,
            db=config.ODATABASE,
            login=config.OUSERNAME,
            password=config.OPASSWORD,
            route_path="/api/pl/detail_group'",
            json_body={"params": payload},
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Odoo request failed: {e}")
    return resp.get("result") if isinstance(resp, dict) and "result" in resp else resp

@router.post("/export/bs_report")
async def bs_report(body: BalanceSheetRequest):
    config = Settings()
    payload = {
        "company_id": body.company_id,
        "date_from": body.date_from,
        "date_to": body.date_to,
    }
    try:
        resp = await odoo_http_call_controller(
            base_url=config.OURL,
            db=config.ODATABASE,
            login=config.OUSERNAME,
            password=config.OPASSWORD,
            route_path="/api/financial/combined",
            json_body={"params": payload},
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Odoo request failed: {e}")
    return resp.get("result") if isinstance(resp, dict) and "result" in resp else resp

@router.post("/analytic/by_company")
async def filter_companies(body: CompanyRequest):
    config = Settings()
    payload = {
        "company_id": body.company_id,
    }
    try:
        resp = await odoo_http_call_controller(
            base_url=config.OURL,
            db=config.ODATABASE,
            login=config.OUSERNAME,
            password=config.OPASSWORD,
            route_path="/api/balance_sheet/analytic_accounts",
            json_body={"params": payload},
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Odoo request failed: {e}")
    return resp.get("result") if isinstance(resp, dict) and "result" in resp else resp

@router.post("/filter_options/by_company")
async def filter_options(body: CompanyRequest):
    config = Settings()
    payload = {
        "company_id": body.company_id,
    }
    try:
        resp = await odoo_http_call_controller(
            base_url=config.OURL,
            db=config.ODATABASE,
            login=config.OUSERNAME,
            password=config.OPASSWORD,
            route_path="/api/balance_sheet/filter_options",
            json_body={"params": payload},
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Odoo request failed: {e}")
    return resp.get("result") if isinstance(resp, dict) and "result" in resp else resp

@router.post("/combined/by_company/analytic")
async def get_balance_sheet_combined_analytic(body: BalanceSheetFilterCombined):
    config = Settings()
    # Normalize analytic account ids (support single or list)
    single_id = getattr(body, "analytic_account_id", None)
    ids = body.analytic_account_ids or ([] if single_id is None else [single_id])
    payload = {
        "company_id": body.company_id,
        "date_from": body.date_from,
        "date_to": body.date_to,
        "analytic_account_ids": ids,
    }
    try:
        resp = await odoo_http_call_controller(
            base_url=config.OURL,
            db=config.ODATABASE,
            login=config.OUSERNAME,
            password=config.OPASSWORD,
            route_path="/api/financial/reports_combined_analytic",
            json_body={"params": payload},
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Odoo request failed: {e}")

    data = resp.get("result") if isinstance(resp, dict) and "result" in resp else resp

    if isinstance(data, dict) and data.get("status") == "error":
        msg = data.get("message") or "Odoo controller returned error"
        raise HTTPException(status_code=400, detail=msg)

    if not isinstance(data, dict):
        raise HTTPException(status_code=502, detail="Controller returned non-dict payload")
    
    try:
        return CombinedAnalyticResponse(**data)
    except ValidationError as ve:
        raise HTTPException(status_code=502, detail=f"Schema mismatch: {ve}")

@router.post("/financial/combined")
async def financial_report_combined(body: FinancialCombinedRequest):
    config = Settings()
    payload = {
        "company_id": body.company_id,
        "date_from": body.date_from,
        "date_to": body.date_to,
    }
    try:
        resp = await odoo_http_call_controller(
            base_url=config.OURL,
            db=config.ODATABASE,
            login=config.OUSERNAME,
            password=config.OPASSWORD,
            route_path="/api/financial/combined",
            json_body={"params": payload},
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Odoo request failed: {e}")
    
    data = resp.get("result") if isinstance(resp, dict) and "result" in resp else resp
    
    if isinstance(data, dict) and data.get("status") == "error":
        msg = data.get("message") or "Odoo controller returned error"
        raise HTTPException(status_code=400, detail=msg)
    
    return data

@router.post("/financial/combined_multi_company")
async def financial_report_combined_multi_company(body: MultiCompanyRequest):
    config = Settings()
    payload = {
        "company_ids": body.company_ids,
        "date_from": body.date_from,
        "date_to": body.date_to,
    }
    try:
        resp = await odoo_http_call_controller(
            base_url=config.OURL,
            db=config.ODATABASE,
            login=config.OUSERNAME,
            password=config.OPASSWORD,
            route_path="/api/financial/combined_multi_company",
            json_body={"params": payload},
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Odoo request failed: {e}")
    
    data = resp.get("result") if isinstance(resp, dict) and "result" in resp else resp
    
    if isinstance(data, dict) and data.get("status") == "error":
        msg = data.get("message") or "Odoo controller returned error"
        raise HTTPException(status_code=400, detail=msg)
    
    return data

@router.post("/financial/with_elimination")
async def financial_report_with_elimination(body: EliminationRequest):
    config = Settings()
    payload = {
        "company_ids": body.company_ids,
        "date_from": body.date_from,
        "date_to": body.date_to,
        "elimination_account_codes": body.elimination_account_codes,
        "elimination_account_ids": body.elimination_account_ids,
    }
    try:
        resp = await odoo_http_call_controller(
            base_url=config.OURL,
            db=config.ODATABASE,
            login=config.OUSERNAME,
            password=config.OPASSWORD,
            route_path="/api/financial/with_elimination",
            json_body={"params": payload},
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Odoo request failed: {e}")
    
    data = resp.get("result") if isinstance(resp, dict) and "result" in resp else resp
    
    if isinstance(data, dict) and data.get("status") == "error":
        msg = data.get("message") or "Odoo controller returned error"
        raise HTTPException(status_code=400, detail=msg)
    
    return data








