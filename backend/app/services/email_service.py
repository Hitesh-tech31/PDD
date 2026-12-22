from __future__ import annotations

import logging
from typing import Optional

import httpx

from app.core.config import settings

logger = logging.getLogger("rechargeme.email")


async def send_email(to_email: str, subject: str, html_body: str, text_body: Optional[str] = None) -> bool:
    """Send transactional email via Resend if configured; otherwise log safely in dev."""
    if not settings.resend_configured:
        if not settings.is_production:
            logger.info("[DEV EMAIL] To=%s | Subject=%s", to_email, subject)
        else:
            logger.warning("RESEND_API_KEY is not configured; email skipped.")
        return False

    payload = {
        "from": settings.RESEND_FROM_EMAIL,
        "to": [to_email],
        "subject": subject,
        "html": html_body,
    }
    if text_body:
        payload["text"] = text_body

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(
                "https://api.resend.com/emails",
                headers={
                    "Authorization": f"Bearer {settings.RESEND_API_KEY}",
                    "Content-Type": "application/json",
                },
                json=payload,
            )
            if resp.status_code in (200, 201, 202):
                return True
            logger.warning("Resend API returned status %s", resp.status_code)
            return False
    except httpx.HTTPError as exc:
        logger.warning("Resend email delivery error: %s", type(exc).__name__)
        return False


async def send_password_reset_email(to_email: str, reset_url: str) -> bool:
    subject = "Reset your RechargeMe password"
    html = (
        f"<div style='font-family:Inter,Arial,sans-serif;max-width:520px;margin:auto'>"
        f"<h2 style='color:#0F172A'>RechargeMe Password Reset</h2>"
        f"<p>We received a request to reset your password. Click the button below within "
        f"{settings.PASSWORD_RESET_EXPIRE_MINUTES} minutes:</p>"
        f"<p><a href='{reset_url}' style='background:#10B981;color:#fff;padding:12px 20px;"
        f"border-radius:8px;text-decoration:none;display:inline-block;font-weight:600'>"
        f"Reset Password</a></p>"
        f"<p style='color:#64748B;font-size:13px'>If you didn't request this, you can safely ignore this email.</p>"
        f"</div>"
    )
    text = f"Reset your RechargeMe password: {reset_url}"
    sent = await send_email(to_email, subject, html, text)
    if not sent and not settings.is_production:
        logger.info("[DEV PASSWORD RESET LINK] %s -> %s", to_email, reset_url)
    return sent


async def send_request_notification_email(to_email: str, subject: str, message: str) -> bool:
    html = (
        f"<div style='font-family:Inter,Arial,sans-serif;max-width:520px;margin:auto'>"
        f"<h2 style='color:#0F172A'>{subject}</h2>"
        f"<p style='color:#334155'>{message}</p>"
        f"<p><a href='{settings.FRONTEND_URL.rstrip('/')}/requests' "
        f"style='color:#10B981;font-weight:600'>Open RechargeMe Requests →</a></p>"
        f"</div>"
    )
    return await send_email(to_email, subject, html, message)
