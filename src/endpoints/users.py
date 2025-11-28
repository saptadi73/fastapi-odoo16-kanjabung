from fastapi import APIRouter, HTTPException, Request, Depends
from fastapi.security import HTTPAuthorizationCredentials
from src.models.partner import PartnerModel,PartnerResponse
from src.utils.auth import get_current_user, decode_credentials
from src.utils.odoo_rpc import odoo_jsonrpc_call
from config.odooconnect import Settings
import xmlrpc.client
import logging.config
logging.config.fileConfig('config/logging.conf')
logger = logging.getLogger(__name__)
import base64

# APIRouter creates path operations for item module
router = APIRouter(
    prefix="/api/user",
    tags=["Users"],
    responses={404: {"description": "Not found"}},
)

@router.get("/profile", response_model=PartnerResponse, summary="Get profile users")
async def partner_list(current_user: dict = Depends(get_current_user)):
    logger.info('begin ------')
    config = Settings()
    logger.info(config)
    if current_user is None:
        raise HTTPException(status_code=401, detail="Authorization header is missing")
    password = decode_credentials(current_user['plain_password'])

    domain = [["id", "=", current_user['userid']]]
    params = [
        config.ODATABASE, current_user['userid'], password,
        'res.users', 'search_read',
        [domain],
        {"fields": ["name", "partner_id"]}
    ]

    # Memanggil JSON-RPC
    resusers_results = await odoo_jsonrpc_call(config.ENDPOINT, "object", 'execute_kw', params)
    partner_id = resusers_results['result'][0]['partner_id'][0]

    domain = [["id", "=", partner_id]]
    params = [
        config.ODATABASE, current_user['userid'], decode_credentials(current_user['plain_password']),
        'res.partner', 'search_read',
        [domain],
        {"fields": ["name","ilo_associate_code","street","kelurahan","kecamatan","kabupaten_id","state_id","country_id","family_members","image_1920_url"]}
    ]
    results = await odoo_jsonrpc_call(config.ENDPOINT, "object", 'execute_kw', params)
    if results and 'result' in results and results.get('result'):
        # logic
        response = PartnerResponse(
            status="success",
            description="Successfully.",
            data=results.get('result')
        )
    else:
        response = PartnerResponse(
            status="failed",
            description="Internal Error.",
            data=None
        )
    return response