# SPDX-License-Identifier: MIT
"""Render a Report as text (EN/BN), Markdown or a JSON-ready dict."""
from __future__ import annotations

from .analyze import Report

LABELS = {
    "en": dict(title="COD Return Reason Radar", orders="Orders", delivered="Delivered",
               returned="Returned", rate="Return rate", loss="Return loss",
               per_return="Loss per return", preventable="Preventable returns",
               pareto="Reasons (Pareto)", actions="Fix first",
               product="Worst products", courier="By courier", district="Worst districts",
               weekly="Weekly trend"),
    "bn": dict(title="COD রিটার্ন কারণ রাডার", orders="অর্ডার", delivered="ডেলিভারি",
               returned="ফেরত", rate="ফেরতের হার", loss="ফেরতের ক্ষতি",
               per_return="প্রতি ফেরতে ক্ষতি", preventable="প্রতিরোধযোগ্য ফেরত",
               pareto="কারণসমূহ (Pareto)", actions="আগে ঠিক করুন",
               product="সবচেয়ে খারাপ পণ্য", courier="কুরিয়ার অনুযায়ী",
               district="সবচেয়ে খারাপ জেলা", weekly="সাপ্তাহিক ট্রেন্ড"),
}


def _pct(value: float) -> str:
    return f"{value * 100:.1f}%"


def to_dict(report: Report) -> dict:
    return {
        "total": report.total, "delivered": report.delivered,
        "returned": report.returned, "other": report.other,
        "return_rate": round(report.return_rate, 4),
        "total_loss": report.total_loss,
        "loss_per_return": round(report.loss_per_return, 2),
        "preventable_count": report.preventable_count,
        "preventable_share": round(report.preventable_share, 4),
        "preventable_loss": report.preventable_loss,
        "reasons": [{
            "key": r.category.key, "label_en": r.category.label_en,
            "label_bn": r.category.label_bn, "owner": r.category.owner,
            "preventable": r.category.preventable, "count": r.count,
            "share": round(r.share, 4),
            "cumulative_share": round(r.cumulative_share, 4),
            "loss": r.loss, "action_en": r.category.action_en,
            "action_bn": r.category.action_bn,
        } for r in report.reasons],
        "by_product": [_slice(s) for s in report.by_product],
        "by_courier": [_slice(s) for s in report.by_courier],
        "by_district": [_slice(s) for s in report.by_district],
        "weekly": [{"week": w, "total": t, "returned": r,
                    "return_rate": round(r / t, 4) if t else 0.0}
                   for w, t, r in report.weekly],
    }


def _slice(stat) -> dict:
    return {"name": stat.name, "total": stat.total, "returned": stat.returned,
            "return_rate": round(stat.return_rate, 4)}


def to_text(report: Report, lang: str = "en") -> str:
    t = LABELS.get(lang, LABELS["en"])
    lines = [
        t["title"], "=" * len(t["title"]),
        f"{t['orders']}: {report.total} | {t['delivered']}: {report.delivered} | "
        f"{t['returned']}: {report.returned} | {t['rate']}: {_pct(report.return_rate)}",
        f"{t['loss']}: Tk {report.total_loss:,.2f} | {t['per_return']}: "
        f"Tk {report.loss_per_return:,.2f}",
        f"{t['preventable']}: {report.preventable_count}/{report.returned} "
        f"({_pct(report.preventable_share)}), Tk {report.preventable_loss:,.2f}",
        "", t["pareto"] + ":",
    ]
    for stat in report.reasons:
        label = stat.category.label_bn if lang == "bn" else stat.category.label_en
        lines.append(
            f"  {label:<38} {stat.count:>4}  {_pct(stat.share):>6}  "
            f"cum {_pct(stat.cumulative_share):>6}  Tk {stat.loss:,.2f}  "
            f"[{stat.category.owner}]")
    for title, slices in ((t["product"], report.by_product),
                          (t["courier"], report.by_courier),
                          (t["district"], report.by_district)):
        if slices:
            lines += ["", title + ":"]
            lines += [f"  {s.name:<28} {s.returned}/{s.total}  {_pct(s.return_rate)}"
                      for s in slices[:5]]
    if report.weekly:
        lines += ["", t["weekly"] + ":"]
        lines += [f"  {w}  {r}/{total}  {_pct(r / total if total else 0)}"
                  for w, total, r in report.weekly]
    actions = report.top_actions()
    if actions:
        lines += ["", t["actions"] + ":"]
        for i, stat in enumerate(actions, 1):
            label = stat.category.label_bn if lang == "bn" else stat.category.label_en
            action = stat.category.action_bn if lang == "bn" else stat.category.action_en
            lines.append(f"  {i}. {label} ({stat.count}) — {action}")
    return "\n".join(lines) + "\n"


def to_markdown(report: Report, lang: str = "en") -> str:
    data = to_dict(report)
    lines = [f"# {LABELS.get(lang, LABELS['en'])['title']}", "",
             f"- Return rate: **{_pct(report.return_rate)}** "
             f"({report.returned}/{report.delivered + report.returned} decided orders)",
             f"- Return loss: **Tk {report.total_loss:,.2f}** "
             f"(Tk {report.loss_per_return:,.2f} per return)",
             f"- Preventable: **{report.preventable_count}** "
             f"({_pct(report.preventable_share)}), Tk {report.preventable_loss:,.2f}",
             "", "| Reason | Count | Share | Cumulative | Loss (Tk) | Owner |",
             "|---|---:|---:|---:|---:|---|"]
    for reason in data["reasons"]:
        lines.append(f"| {reason['label_en']} | {reason['count']} | "
                     f"{_pct(reason['share'])} | {_pct(reason['cumulative_share'])} | "
                     f"{reason['loss']:,.2f} | {reason['owner']} |")
    return "\n".join(lines) + "\n"
