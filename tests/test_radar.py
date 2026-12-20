# SPDX-License-Identifier: MIT
import json

import pytest

from return_reason_radar import analyze, classify, parse_csv
from return_reason_radar.cli import main
from return_reason_radar.report import to_dict, to_markdown, to_text

SAMPLE = """order_id,date,status,reason,product,courier,district,delivery_charge,return_charge,packaging_cost,ad_cost
1,2026-12-01,delivered,,Shoes,Pathao,Dhaka,70,0,20,50
2,2026-12-01,returned,phone dhore nai,Shoes,Pathao,Dhaka,70,35,20,50
3,2026-12-02,returned,phone bondho,Shoes,Pathao,Khulna,130,65,20,50
4,2026-12-02,delivered,,Bag,RedX,Dhaka,65,0,15,40
5,2026-12-03,returned,lagbe na,Bag,RedX,Dhaka,65,0,15,40
6,2026-12-03,pending,,Bag,RedX,Dhaka,65,0,15,40
"""


@pytest.mark.parametrize("reason,key", [
    ("phone dhore nai", "unreachable_phone"),
    ("ফোন বন্ধ ছিল", "unreachable_phone"),
    ("delivery charge beshi", "delivery_charge_surprise"),
    ("chobir moto na", "product_mismatch"),
    ("size mile nai, tight hoy", "size_fit"),
    ("vanga product esheche", "quality_damage"),
    ("ভুল ঠিকানা", "wrong_address"),
    ("ami order kori nai", "fake_or_no_intent"),
    ("onek deri hoyeche", "late_delivery"),
    ("taka chilo na tokhon", "cash_unavailable"),
    ("duplicate order chilo", "duplicate_order"),
    ("dam beshi, discount chaay", "price_dispute"),
    ("lagbe na ekhon", "changed_mind"),
    ("rider ashe nai", "courier_issue"),
    ("", "unknown"),
    ("something entirely else", "unknown"),
])
def test_classify(reason, key):
    assert classify(reason).key == key


def test_specific_beats_generic():
    # Damaged + changed mind in one remark: the specific cause wins.
    assert classify("vanga chilo, lagbe na").key == "quality_damage"
    assert classify("delivery charge beshi, nite chaay na").key == (
        "delivery_charge_surprise")


def test_analyze_totals_and_loss():
    report = analyze(parse_csv(SAMPLE), min_sample=2)
    assert (report.total, report.delivered, report.returned, report.other) == (6, 2, 3, 1)
    assert report.return_rate == pytest.approx(0.6)
    # losses: 175 + 265 + 120
    assert report.total_loss == 560.0
    assert report.loss_per_return == pytest.approx(560 / 3)
    assert report.reasons[0].category.key == "unreachable_phone"
    assert report.reasons[0].count == 2
    assert report.reasons[-1].cumulative_share == pytest.approx(1.0)
    # changed_mind is not preventable; the two unreachable are.
    assert report.preventable_count == 2
    assert report.preventable_loss == 440.0


def test_slices_and_weekly():
    report = analyze(parse_csv(SAMPLE), min_sample=2)
    assert report.by_product[0].name == "Shoes"
    assert report.by_product[0].return_rate == pytest.approx(2 / 3)
    assert report.by_courier[0].name == "Pathao"
    assert report.weekly and report.weekly[0][1] == 5  # decided orders only


def test_header_aliases_and_money_parsing():
    text = ("parcel_id,delivery_status,remark,sku,delivery_partner,zone,"
            "courier_charge\nX1,returned,phone off,Shoes,Pathao,Dhaka,\"Tk 130\"\n")
    orders = parse_csv(text)
    assert orders[0].order_id == "X1"
    assert orders[0].delivery_charge == 130.0
    assert classify(orders[0].reason).key == "unreachable_phone"


def test_empty_and_bad_csv():
    with pytest.raises(ValueError):
        parse_csv("")
    report = analyze(parse_csv("status,reason\n"))
    assert report.total == 0 and report.return_rate == 0.0
    assert "Return rate: 0.0%" in to_text(report)


def test_reports_render():
    report = analyze(parse_csv(SAMPLE), min_sample=2)
    data = to_dict(report)
    json.dumps(data, ensure_ascii=False)
    assert data["reasons"][0]["action_bn"]
    assert "ফেরতের হার" in to_text(report, "bn")
    assert "| Reason |" in to_markdown(report)


def test_cli_analyze_and_strict(tmp_path, capsys):
    path = tmp_path / "orders.csv"
    path.write_text(SAMPLE, encoding="utf-8")
    assert main(["analyze", str(path), "--min-sample", "2"]) == 0
    assert "Return rate: 60.0%" in capsys.readouterr().out
    assert main(["analyze", str(path), "--format", "json"]) == 0
    assert json.loads(capsys.readouterr().out)["returned"] == 3
    assert main(["analyze", str(path), "--strict-return-rate", "0.25"]) == 2


def test_cli_classify(capsys):
    assert main(["classify", "delivery charge beshi"]) == 0
    assert "delivery_charge_surprise" in capsys.readouterr().out
