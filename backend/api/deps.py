import jwt
from django.conf import settings as dj_settings
from django.contrib.auth import get_user_model
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import logging
logger = logging.getLogger(__name__)

bearer = HTTPBearer(auto_error=False)


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer)):
    if credentials is None:
        logger.warning("PCI-AUDIT [PCI-DSS 4.0.1 Req. 10.2.1.4 / 7.2.1 / 7.2.2] action=access.decision outcome=failure op=get_current_user reason=HTTPException0217ac", extra={"event.action": "access.decision", "event.category": "iam", "event.outcome": "failure", "compliance.controls": ["LC-EVT-AUTHZ-DECISION"]})
        raise HTTPException(status_code=401, detail="Not authenticated")
    try:
        payload = jwt.decode(credentials.credentials, dj_settings.SECRET_KEY, algorithms=["HS256"])
    except jwt.PyJWTError:
        logger.warning("PCI-AUDIT [PCI-DSS 4.0.1 Req. 10.2.1.4 / 7.2.1 / 7.2.2] action=access.decision outcome=failure op=get_current_user reason=PyJWTError", extra={"event.action": "access.decision", "event.category": "iam", "event.outcome": "failure", "compliance.controls": ["LC-EVT-AUTHZ-DECISION"]})
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    User = get_user_model()
    try:
        user = User.objects.get(pk=int(payload["sub"]))
    except (User.DoesNotExist, KeyError, ValueError):
        logger.warning("PCI-AUDIT [PCI-DSS 4.0.1 Req. 10.2.1.4 / 7.2.1 / 7.2.2] action=access.decision outcome=failure op=get_current_user reason=DoesNotExist", extra={"event.action": "access.decision", "event.category": "iam", "event.outcome": "failure", "compliance.controls": ["LC-EVT-AUTHZ-DECISION"]})
        raise HTTPException(status_code=401, detail="User not found")
    if not user.is_active:
        logger.warning("PCI-AUDIT [PCI-DSS 4.0.1 Req. 10.2.1.4 / 7.2.1 / 7.2.2] action=access.decision outcome=failure op=get_current_user reason=HTTPException1557a7", extra={"event.action": "access.decision", "event.category": "iam", "event.outcome": "failure", "compliance.controls": ["LC-EVT-AUTHZ-DECISION"]})
        raise HTTPException(status_code=403, detail="Account is disabled")
    return user
