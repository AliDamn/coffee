"""Adapter pattern — one ``PaymentGateway`` interface over incompatible SDKs.

Target:   ``PaymentGateway.pay(order_ref, amount_kzt) -> PaymentResult``
Adaptees: ``KaspiQRClient`` (tiyn, dict results) and ``CardAcquirerClient``
          (Decimal + currency, exceptions on decline).
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal

from app.core.errors import ValidationFailed
from app.services.payments.providers import CardAcquirerClient, CardDeclined, KaspiQRClient


@dataclass(frozen=True)
class PaymentResult:
    success: bool
    external_id: str | None = None
    message: str = ""


class PaymentGateway(ABC):
    provider: str

    @abstractmethod
    def pay(self, order_ref: str, amount_kzt: int) -> PaymentResult: ...

    @abstractmethod
    def refund(self, external_id: str) -> PaymentResult: ...


class KaspiQRAdapter(PaymentGateway):
    provider = "kaspi"
    _REASONS = {"LIMIT_EXCEEDED": "Превышен лимит платежа", "INVALID_AMOUNT": "Неверная сумма"}

    def __init__(self, client: KaspiQRClient | None = None) -> None:
        self._client = client or KaspiQRClient()

    def pay(self, order_ref: str, amount_kzt: int) -> PaymentResult:
        response = self._client.create_payment(order_ref, amount_kzt * 100)
        if response.get("status") == "APPROVED":
            return PaymentResult(True, response["txn_id"])
        reason = response.get("reason", "")
        return PaymentResult(False, None, self._REASONS.get(reason, "Платёж отклонён"))

    def refund(self, external_id: str) -> PaymentResult:
        response = self._client.reverse_payment(external_id)
        ok = response.get("status") == "REVERSED"
        return PaymentResult(ok, external_id, "" if ok else "Возврат не выполнен")


class CardAcquirerAdapter(PaymentGateway):
    provider = "card"

    def __init__(self, client: CardAcquirerClient | None = None) -> None:
        self._client = client or CardAcquirerClient()

    def pay(self, order_ref: str, amount_kzt: int) -> PaymentResult:
        try:
            charge_id = self._client.charge(Decimal(amount_kzt), "KZT", order_ref)
        except CardDeclined as exc:
            return PaymentResult(False, None, f"Карта отклонена: {exc}")
        return PaymentResult(True, charge_id)

    def refund(self, external_id: str) -> PaymentResult:
        ok = self._client.refund(external_id)
        return PaymentResult(ok, external_id, "" if ok else "Возврат не выполнен")


_GATEWAYS: dict[str, type[PaymentGateway]] = {
    KaspiQRAdapter.provider: KaspiQRAdapter,
    CardAcquirerAdapter.provider: CardAcquirerAdapter,
}


def gateway_for(method: str) -> PaymentGateway:
    try:
        return _GATEWAYS[method]()
    except KeyError:
        raise ValidationFailed(f"Способ оплаты не поддерживается: {method}") from None
