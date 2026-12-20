# SPDX-License-Identifier: MIT
"""Classify COD return reasons and aggregate root-cause economics."""
from __future__ import annotations

import csv
import io
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date

from .taxonomy import BY_KEY, CATEGORIES, UNKNOWN, Category

RETURNED_STATUSES = {"returned", "return", "refused", "cancelled", "canceled",
                     "failed", "rto", "ফেরত", "বাতিল"}
DELIVERED_STATUSES = {"delivered", "success", "completed", "ডেলিভারি"}

ALIASES = {
    "order_id": ("order_id", "id", "parcel_id", "invoice", "order"),
    "status": ("status", "delivery_status", "state"),
    "reason": ("reason", "return_reason", "remark", "remarks", "note", "cause"),
    "product": ("product", "sku", "item", "product_name"),
    "courier": ("courier", "courier_name", "delivery_partner"),
    "district": ("district", "area", "zone", "city"),
    "date": ("date", "order_date", "dispatch_date", "created_at"),
    "delivery_charge": ("delivery_charge", "delivery_cost", "courier_charge"),
    "return_charge": ("return_charge", "return_cost"),
    "packaging_cost": ("packaging_cost", "packaging"),
    "ad_cost": ("ad_cost", "ad_spend_per_order", "marketing_cost"),
}


def normalise(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip().lower())


def classify(reason: str) -> Category:
    """Return the first matching category in priority order, else UNKNOWN."""
    text = normalise(reason)
    if not text:
        return UNKNOWN
    for category in CATEGORIES:
        if any(keyword in text for keyword in category.keywords):
            return category
    return UNKNOWN


@dataclass
class Order:
    order_id: str = ""
    status: str = ""
    reason: str = ""
    product: str = ""
    courier: str = ""
    district: str = ""
    day: date | None = None
    delivery_charge: float = 0.0
    return_charge: float = 0.0
    packaging_cost: float = 0.0
    ad_cost: float = 0.0

    @property
    def is_returned(self) -> bool:
        return normalise(self.status) in RETURNED_STATUSES

    @property
    def is_delivered(self) -> bool:
        return normalise(self.status) in DELIVERED_STATUSES

    @property
    def return_loss(self) -> float:
        """Money that does not come back when this parcel returns."""
        return (self.delivery_charge + self.return_charge
                + self.packaging_cost + self.ad_cost)


def _pick(row: dict, field_name: str) -> str:
    lowered = {normalise(k).replace(" ", "_"): (v or "") for k, v in row.items() if k}
    for alias in ALIASES[field_name]:
        if alias in lowered and str(lowered[alias]).strip():
            return str(lowered[alias]).strip()
    return ""


def _money(value: str) -> float:
    cleaned = re.sub(r"[^0-9.\-]", "", value or "")
    try:
        return float(cleaned) if cleaned not in ("", "-", ".") else 0.0
    except ValueError:
        return 0.0


def _parse_date(value: str) -> date | None:
    value = (value or "").strip()[:10]
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def parse_csv(text: str) -> list[Order]:
    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames is None:
        raise ValueError("CSV has no header row")
    orders = []
    for row in reader:
        if not any((v or "").strip() for v in row.values() if v):
            continue
        orders.append(Order(
            order_id=_pick(row, "order_id"), status=_pick(row, "status"),
            reason=_pick(row, "reason"), product=_pick(row, "product"),
            courier=_pick(row, "courier"), district=_pick(row, "district"),
            day=_parse_date(_pick(row, "date")),
            delivery_charge=_money(_pick(row, "delivery_charge")),
            return_charge=_money(_pick(row, "return_charge")),
            packaging_cost=_money(_pick(row, "packaging_cost")),
            ad_cost=_money(_pick(row, "ad_cost")),
        ))
    return orders


@dataclass
class ReasonStat:
    category: Category
    count: int
    loss: float
    share: float = 0.0
    cumulative_share: float = 0.0


@dataclass
class SliceStat:
    name: str
    total: int
    returned: int

    @property
    def return_rate(self) -> float:
        return self.returned / self.total if self.total else 0.0


@dataclass
class Report:
    total: int
    delivered: int
    returned: int
    other: int
    total_loss: float
    preventable_count: int
    preventable_loss: float
    reasons: list[ReasonStat] = field(default_factory=list)
    by_product: list[SliceStat] = field(default_factory=list)
    by_courier: list[SliceStat] = field(default_factory=list)
    by_district: list[SliceStat] = field(default_factory=list)
    weekly: list[tuple[str, int, int]] = field(default_factory=list)  # week,total,returned

    @property
    def return_rate(self) -> float:
        decided = self.delivered + self.returned
        return self.returned / decided if decided else 0.0

    @property
    def loss_per_return(self) -> float:
        return self.total_loss / self.returned if self.returned else 0.0

    @property
    def preventable_share(self) -> float:
        return self.preventable_count / self.returned if self.returned else 0.0

    def top_actions(self, limit: int = 3) -> list[ReasonStat]:
        return [r for r in self.reasons if r.category.preventable][:limit]


def _slices(orders: list[Order], attr: str, min_sample: int) -> list[SliceStat]:
    totals: Counter = Counter()
    returned: Counter = Counter()
    for order in orders:
        name = getattr(order, attr).strip()
        if not name or not (order.is_delivered or order.is_returned):
            continue
        totals[name] += 1
        if order.is_returned:
            returned[name] += 1
    stats = [SliceStat(n, t, returned[n]) for n, t in totals.items() if t >= min_sample]
    return sorted(stats, key=lambda s: (-s.return_rate, -s.total, s.name))


def analyze(orders: list[Order], min_sample: int = 5) -> Report:
    delivered = sum(1 for o in orders if o.is_delivered)
    returns = [o for o in orders if o.is_returned]
    counts: Counter = Counter()
    losses: defaultdict = defaultdict(float)
    for order in returns:
        category = classify(order.reason)
        counts[category.key] += 1
        losses[category.key] += order.return_loss
    reasons = [ReasonStat(BY_KEY[key], count, round(losses[key], 2))
               for key, count in counts.items()]
    reasons.sort(key=lambda r: (-r.count, -r.loss, r.category.key))
    cumulative = 0.0
    for stat in reasons:
        stat.share = stat.count / len(returns) if returns else 0.0
        cumulative += stat.share
        stat.cumulative_share = cumulative
    weekly_totals: Counter = Counter()
    weekly_returned: Counter = Counter()
    for order in orders:
        if order.day is None or not (order.is_delivered or order.is_returned):
            continue
        iso = order.day.isocalendar()
        week = f"{iso[0]}-W{iso[1]:02d}"
        weekly_totals[week] += 1
        if order.is_returned:
            weekly_returned[week] += 1
    return Report(
        total=len(orders), delivered=delivered, returned=len(returns),
        other=len(orders) - delivered - len(returns),
        total_loss=round(sum(o.return_loss for o in returns), 2),
        preventable_count=sum(r.count for r in reasons if r.category.preventable),
        preventable_loss=round(sum(r.loss for r in reasons if r.category.preventable), 2),
        reasons=reasons,
        by_product=_slices(orders, "product", min_sample),
        by_courier=_slices(orders, "courier", min_sample),
        by_district=_slices(orders, "district", min_sample),
        weekly=[(w, weekly_totals[w], weekly_returned[w]) for w in sorted(weekly_totals)],
    )
