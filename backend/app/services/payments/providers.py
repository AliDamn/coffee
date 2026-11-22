"""Simulated third-party payment SDKs.

These classes stand in for vendor libraries we cannot modify. Their interfaces are
deliberately *incompatible* with each other and with our code (different units,
return types and error styles) — that is what ``adapters.py`` solves.
No real money moves and no network calls are made.
"""
from __future__ import annotations

import secrets
from decimal import Decimal


class KaspiQRClient:
    """QR-payment SDK: amounts in tiyn (1 ₸ = 100 tiyn), results as dicts."""

    LIMIT_TIYN = 50_000_000  # 500 000 ₸ per payment

    def create_payment(self, merchant_order: str, amount_tiyn: int) -> dict[str, str]:
        if amount_tiyn <= 0:
            return {"status": "DECLINED", "reason": "INVALID_AMOUNT"}
        if amount_tiyn > self.LIMIT_TIYN:
            return {"status": "DECLINED", "reason": "LIMIT_EXCEEDED"}
        return {"status": "APPROVED", "txn_id": f"KQR-{secrets.token_hex(8)}", "order": merchant_order}

    def reverse_payment(self, txn_id: str) -> dict[str, str]:
        if not txn_id.startswith("KQR-"):
            return {"status": "ERROR", "reason": "UNKNOWN_TXN"}
        return {"status": "REVERSED", "txn_id": txn_id}


class CardDeclined(Exception):
    pass


class CardAcquirerClient:
    """Card acquiring SDK: Decimal amounts + currency, raises on decline."""

    LIMIT = Decimal("300000")

    def charge(self, amount: Decimal, currency: str, reference: str) -> str:
        if currency != "KZT":
            raise CardDeclined("UNSUPPORTED_CURRENCY")
        if amount > self.LIMIT:
            raise CardDeclined("AMOUNT_OVER_LIMIT")
        return f"ch_{secrets.token_hex(10)}"

    def refund(self, charge_id: str) -> bool:
        return charge_id.startswith("ch_")
