from fastapi import APIRouter, Depends, HTTPException

from api.deps import get_current_user
from api.schemas import AccountCreateRequest, AccountLimitRequest, serialize_account
import logging
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/accounts", tags=["accounts"])


def _get_account(user, account_id: int):
    account = user.payment_accounts.filter(pk=account_id).first()
    if account is None:
        raise HTTPException(status_code=404, detail="Account not found")
    return account


@router.get("")
def list_accounts(user=Depends(get_current_user)):
    accounts = user.payment_accounts.order_by("-is_default", "-created_at")
    return [serialize_account(a) for a in accounts]


@router.post("")
def create_account(body: AccountCreateRequest, user=Depends(get_current_user)):
    is_first = not user.payment_accounts.exists()
    account = user.payment_accounts.create(
        label=body.label,
        upi_id=body.upi_id,
        provider=body.provider,
        daily_limit=body.daily_limit,
        is_default=is_first,
    )
    logger.info("PCI-AUDIT [PCI-DSS 4.0.1 Req. 10.2.1.5 / 8.2.4-8.2.6] action=account.lifecycle outcome=success actor=%s op=create_account", getattr(user, "id", None), extra={"event.action": "account.lifecycle", "event.category": "iam", "event.outcome": "success", "user.id": getattr(user, "id", None), "compliance.controls": ["LC-EVT-ACCOUNT-LIFECYCLE"]})
    logger.info("PCI-AUDIT [PCI-DSS 4.0.1 Req. 10.2.1.1] action=record.write outcome=success actor=%s op=create_account", getattr(user, "id", None), extra={"event.action": "record.write", "event.category": "database", "event.outcome": "success", "user.id": getattr(user, "id", None), "compliance.controls": ["LC-EVT-SENSITIVE-WRITE"]})
    return serialize_account(account)


@router.post("/{account_id}/toggle")
def toggle_account(account_id: int, user=Depends(get_current_user)):
    account = _get_account(user, account_id)
    account.is_active = not account.is_active
    account.save(update_fields=["is_active"])
    return serialize_account(account)


@router.post("/{account_id}/default")
def make_default(account_id: int, user=Depends(get_current_user)):
    account = _get_account(user, account_id)
    user.payment_accounts.update(is_default=False)
    account.is_default = True
    account.save(update_fields=["is_default"])
    logger.info("PCI-AUDIT [PCI-DSS 4.0.1 Req. 10.2.1.1] action=record.write outcome=success actor=%s resource=%s op=make_default", getattr(user, "id", None), account_id, extra={"event.action": "record.write", "event.category": "database", "event.outcome": "success", "user.id": getattr(user, "id", None), "resource.id": account_id, "compliance.controls": ["LC-EVT-SENSITIVE-WRITE"]})
    return serialize_account(account)


@router.post("/{account_id}/limit")
def update_limit(account_id: int, body: AccountLimitRequest, user=Depends(get_current_user)):
    account = _get_account(user, account_id)
    account.daily_limit = body.daily_limit
    account.save(update_fields=["daily_limit"])
    return serialize_account(account)


@router.delete("/{account_id}")
def delete_account(account_id: int, user=Depends(get_current_user)):
    account = _get_account(user, account_id)
    was_default = account.is_default
    account.delete()
    if was_default:
        replacement = user.payment_accounts.filter(is_active=True).first() or user.payment_accounts.first()
        if replacement:
            replacement.is_default = True
            replacement.save(update_fields=["is_default"])
    logger.info("PCI-AUDIT [PCI-DSS 4.0.1 Req. 10.2.1.5 / 8.2.4-8.2.6] action=account.lifecycle outcome=success actor=%s resource=%s op=delete_account", getattr(user, "id", None), account_id, extra={"event.action": "account.lifecycle", "event.category": "iam", "event.outcome": "success", "user.id": getattr(user, "id", None), "resource.id": account_id, "compliance.controls": ["LC-EVT-ACCOUNT-LIFECYCLE"]})
    return {"deleted": True}
