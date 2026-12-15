from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from api.deps import get_current_user
import logging
logger = logging.getLogger(__name__)

router = APIRouter(tags=["password"])


class PasswordChangeRequest(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8)


@router.put("/settings/password")
def change_password(body: PasswordChangeRequest, user=Depends(get_current_user)):
    if not user.check_password(body.current_password):
        logger.info("PCI-AUDIT [PCI-DSS 4.0.1 Req. 10.2.1.5 / 8.3.3] action=credential.change outcome=failure actor=%s op=change_password reason=HTTPException", getattr(user, "id", None), extra={"event.action": "credential.change", "event.category": "iam", "event.outcome": "failure", "user.id": getattr(user, "id", None), "compliance.controls": ["LC-EVT-CREDENTIAL-CHANGE"]})
        raise HTTPException(status_code=400, detail="Current password is incorrect")
    user.set_password(body.new_password)
    user.save(update_fields=["password"])
    logger.info("PCI-AUDIT [PCI-DSS 4.0.1 Req. 10.2.1.5 / 8.3.3] action=credential.change outcome=success actor=%s op=change_password", getattr(user, "id", None), extra={"event.action": "credential.change", "event.category": "iam", "event.outcome": "success", "user.id": getattr(user, "id", None), "compliance.controls": ["LC-EVT-CREDENTIAL-CHANGE"]})
    return {"ok": True}
