import hmac

from fastapi import Header, HTTPException
import logging
logger = logging.getLogger(__name__)


def get_api_merchant(
    x_api_key: str = Header(default="", alias="X-Api-Key"),
    x_api_secret: str = Header(default="", alias="X-Api-Secret"),
):
    from gateway.models import User

    if not x_api_key or not x_api_secret:
        logger.error("PCI-AUDIT [PCI-DSS 4.0.1 Req. 11.5.2 / 10.3.4] action=integrity.check outcome=failure op=get_api_merchant reason=HTTPException60ffc5", extra={"event.action": "integrity.check", "event.category": "file", "event.outcome": "failure", "compliance.controls": ["LC-EVT-INTEGRITY-CHECK"]})
        raise HTTPException(status_code=401, detail="Missing X-Api-Key or X-Api-Secret header")

    user = User.objects.filter(api_key=x_api_key).first()
    environment = "live"
    if user is None:
        user = User.objects.filter(sandbox_api_key=x_api_key).first()
        environment = "sandbox"

    if user is None:
        logger.error("PCI-AUDIT [PCI-DSS 4.0.1 Req. 11.5.2 / 10.3.4] action=integrity.check outcome=failure op=get_api_merchant reason=HTTPException4a4e361", extra={"event.action": "integrity.check", "event.category": "file", "event.outcome": "failure", "compliance.controls": ["LC-EVT-INTEGRITY-CHECK"]})
        raise HTTPException(status_code=401, detail="Invalid API credentials")

    expected = user.api_secret if environment == "live" else user.sandbox_api_secret
    if not expected or not hmac.compare_digest(expected, x_api_secret):
        logger.error("PCI-AUDIT [PCI-DSS 4.0.1 Req. 11.5.2 / 10.3.4] action=integrity.check outcome=failure op=get_api_merchant reason=HTTPException4a4e362", extra={"event.action": "integrity.check", "event.category": "file", "event.outcome": "failure", "compliance.controls": ["LC-EVT-INTEGRITY-CHECK"]})
        raise HTTPException(status_code=401, detail="Invalid API credentials")

    if not user.is_merchant_active:
        logger.error("PCI-AUDIT [PCI-DSS 4.0.1 Req. 11.5.2 / 10.3.4] action=integrity.check outcome=failure op=get_api_merchant reason=HTTPExceptiona37f4d", extra={"event.action": "integrity.check", "event.category": "file", "event.outcome": "failure", "compliance.controls": ["LC-EVT-INTEGRITY-CHECK"]})
        raise HTTPException(status_code=403, detail="Merchant account is disabled")

    return user, environment
