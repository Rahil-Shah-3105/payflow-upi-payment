import secrets
from datetime import datetime, timedelta, timezone

import jwt
from django.conf import settings as dj_settings
from django.contrib.auth import get_user_model
from fastapi import APIRouter, Depends, HTTPException

from api.deps import get_current_user
from api.schemas import LoginRequest, RegisterRequest, serialize_user
import logging
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["auth"])


def make_token(user) -> str:
    payload = {
        "sub": str(user.id),
        "exp": datetime.now(timezone.utc) + timedelta(days=7),
        "iat": datetime.now(timezone.utc),
    }
    return jwt.encode(payload, dj_settings.SECRET_KEY, algorithm="HS256")


@router.post("/register")
def register(body: RegisterRequest):
    User = get_user_model()
    if User.objects.filter(username__iexact=body.username).exists():
        logger.info("PCI-AUDIT [PCI-DSS 4.0.1 Req. 10.2.1.5 / 8.2.4-8.2.6] action=account.lifecycle outcome=failure op=register reason=HTTPException30e154", extra={"event.action": "account.lifecycle", "event.category": "iam", "event.outcome": "failure", "compliance.controls": ["LC-EVT-ACCOUNT-LIFECYCLE"]})
        raise HTTPException(status_code=400, detail="Username is already taken")
    if User.objects.filter(email__iexact=body.email).exists():
        logger.info("PCI-AUDIT [PCI-DSS 4.0.1 Req. 10.2.1.5 / 8.2.4-8.2.6] action=account.lifecycle outcome=failure op=register reason=HTTPExceptionc2921b", extra={"event.action": "account.lifecycle", "event.category": "iam", "event.outcome": "failure", "compliance.controls": ["LC-EVT-ACCOUNT-LIFECYCLE"]})
        raise HTTPException(status_code=400, detail="Email is already registered")

    user = User(
        username=body.username,
        email=body.email,
        business_name=body.business_name,
        api_key="pk_live_" + secrets.token_hex(16),
        api_secret="sk_live_" + secrets.token_hex(24),
        sandbox_api_key="pk_test_" + secrets.token_hex(16),
        sandbox_api_secret="sk_test_" + secrets.token_hex(24),
        webhook_secret=secrets.token_hex(24),
        sandbox_webhook_secret=secrets.token_hex(24),
    )
    user.set_password(body.password)
    user.save()
    result = {"token": make_token(user), "user": serialize_user(user)}
    logger.info("PCI-AUDIT [PCI-DSS 4.0.1 Req. 10.2.1.5 / 8.2.4-8.2.6] action=account.lifecycle outcome=success op=register", extra={"event.action": "account.lifecycle", "event.category": "iam", "event.outcome": "success", "compliance.controls": ["LC-EVT-ACCOUNT-LIFECYCLE"]})
    logger.info("PCI-AUDIT [PCI-DSS 4.0.1 Req. 10.2.1.5 / 8.3.3] action=credential.change outcome=success op=register", extra={"event.action": "credential.change", "event.category": "iam", "event.outcome": "success", "compliance.controls": ["LC-EVT-CREDENTIAL-CHANGE"]})
    return result


@router.post("/login")
def login(body: LoginRequest):
    User = get_user_model()
    user = User.objects.filter(username__iexact=body.username).first()
    if user is None or not user.check_password(body.password):
        logger.info("PCI-AUDIT [PCI-DSS 4.0.1 Req. 10.2.1.4 / 8.3.1] action=auth.login outcome=failure op=login reason=HTTPException22f90d", extra={"event.action": "auth.login", "event.category": "authentication", "event.outcome": "failure", "compliance.controls": ["LC-EVT-AUTH-LOGIN"]})
        raise HTTPException(status_code=401, detail="Invalid username or password")
    if not user.is_active:
        logger.info("PCI-AUDIT [PCI-DSS 4.0.1 Req. 10.2.1.4 / 8.3.1] action=auth.login outcome=failure op=login reason=HTTPException1557a7", extra={"event.action": "auth.login", "event.category": "authentication", "event.outcome": "failure", "compliance.controls": ["LC-EVT-AUTH-LOGIN"]})
        raise HTTPException(status_code=403, detail="Account is disabled")
    result = {"token": make_token(user), "user": serialize_user(user)}
    logger.info("PCI-AUDIT [PCI-DSS 4.0.1 Req. 10.2.1.4 / 8.3.1] action=auth.login outcome=success op=login", extra={"event.action": "auth.login", "event.category": "authentication", "event.outcome": "success", "compliance.controls": ["LC-EVT-AUTH-LOGIN"]})
    return result


@router.get("/me")
def me(user=Depends(get_current_user)):
    return serialize_user(user)
