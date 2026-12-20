<p align="center"><img src="assets/banner.svg" alt="Return Reason Radar" width="100%"></p>

# Return Reason Radar

**Find out why your COD parcels really come back — and what each reason costs you — from the remarks you already have, in Bangla, Banglish and English.**

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-d4af37.svg" alt="License: MIT"></a>
  <a href="https://github.com/abusamet/return-reason-radar/actions/workflows/ci.yml"><img src="https://img.shields.io/badge/CI-GitHub%20Actions-12294d.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/Version-0.1.0-d4af37.svg" alt="Version 0.1.0">
  <img src="https://img.shields.io/badge/Python-3.9%2B-12294d.svg" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/PRs-Welcome-d4af37.svg" alt="PRs Welcome">
</p>

## Why this exists

In Bangladesh COD selling, a returned parcel does not just lose the sale: the
delivery charge, return charge, packaging and ad spend usually do not come
back either. Sellers commonly see one in five to one in three COD parcels
return — yet the *reasons* sit unread in courier remarks like
`phone dhore nai`, `delivery charge beshi` or `ভুল ঠিকানা`.

Return Reason Radar classifies those remarks into 14 root causes, ranks them
Pareto-style, prices the preventable loss in taka, and tells you which fix to
do first and who owns it. No account, no API key, no network: your order
export never leaves your machine.

## Key features

- **Trilingual classifier** — English, Banglish and Bangla-script keywords for
  14 causes: unreachable phone, delivery-charge surprise, product not as
  shown, wrong size, damaged, wrong address, fake/no-intent, late delivery,
  cash unavailable, duplicate, price dispute, courier issue, changed mind,
  unknown. Specific causes beat generic ones in the same remark.
- **Return economics** — return rate on decided orders, total loss and loss
  per return (delivery + return charge + packaging + ad cost).
- **Preventable share** — how much of the loss is actually fixable, in count
  and taka.
- **Slices** — worst products, couriers and districts by return rate
  (minimum-sample guarded), plus an ISO-week trend.
- **Fix-first playbook** — top preventable reasons with a concrete action in
  English and Bangla, and an owner (seller / courier / customer / product).
- **Reports** — text (EN/BN), JSON for agents/automation, Markdown for docs.
- **Strict mode** — exit code 2 when the return rate breaches your threshold,
  for weekly scheduled checks.

## Architecture

<p align="center"><img src="assets/architecture.svg" alt="Architecture" width="100%"></p>

Orders CSV → trilingual classifier → Pareto/loss/slice engine → EN/BN, JSON
or Markdown report with a fix-first playbook. Pure Python standard library.

## Quick start

```bash
git clone https://github.com/abusamet/return-reason-radar.git
cd return-reason-radar
python -m return_reason_radar analyze examples/orders.csv --min-sample 3
```

Output on the bundled fictional sample (20 orders):

```text
COD Return Reason Radar
=======================
Orders: 20 | Delivered: 11 | Returned: 9 | Return rate: 45.0%
Return loss: Tk 2,430.00 | Loss per return: Tk 270.00
Preventable returns: 9/9 (100.0%), Tk 2,430.00

Reasons (Pareto):
  Customer unreachable by phone             2   22.2%  cum  22.2%  Tk 495.00  [customer]
  Product not as shown                      1   11.1%  cum  33.3%  Tk 340.00  [seller]
  ...
```

More commands:

```bash
# Bangla report
python -m return_reason_radar analyze examples/orders.csv --lang bn --min-sample 3

# JSON for an agent / automation, fail the job if returns exceed 25%
python -m return_reason_radar analyze orders.csv --format json --strict-return-rate 0.25

# Classify a single remark
python -m return_reason_radar classify "delivery charge beshi, nite chaay na"
# delivery_charge_surprise: Delivery-charge surprise [owner=seller, preventable=true]
```

Or install it: `pip install .` then use the `return-reason-radar` command.
(Not published to PyPI — install from source.)

### CSV format

Required: `status` (`delivered` / `returned` and common variants) and
`reason` (the courier/seller remark). Optional but recommended:
`order_id, date, product, courier, district, delivery_charge,
return_charge, packaging_cost, ad_cost`. Common header aliases
(`remark`, `sku`, `zone`, `parcel_id`, …) are accepted. See
[`examples/orders.csv`](examples/orders.csv).

### Library use

```python
from return_reason_radar import analyze, classify, parse_csv

print(classify("phone dhore nai").key)          # unreachable_phone
report = analyze(parse_csv(open("orders.csv").read()))
print(report.return_rate, report.preventable_loss)
```

## Agentic prompts & automation

- [`prompts/system_agent.md`](prompts/system_agent.md) — a ready-to-use
  system prompt turning the JSON report into a weekly fix plan, grounded in
  the numbers, in the seller's language.
- [`prompts/automation_workflow.md`](prompts/automation_workflow.md) — the
  weekly export → analyze → alert → assign → verify loop, including the
  strict-rate exit code for schedulers.

## Honest limitations

- Keyword classification is explainable but not magic: sarcasm, heavy typos
  and mixed remarks can land in `unknown`. That bucket is reported, not
  hidden — if it is large, fix your remark recording first.
- Loss figures are only as complete as the cost columns you provide; missing
  costs count as Tk 0.
- Slices need `--min-sample` orders (default 5) before they are shown, to
  avoid chasing noise.
- This tool analyses reasons after the fact. Pre-dispatch risk scoring,
  payout reconciliation and parcel SLA tracking are separate problems.

## Roadmap

- More Banglish spelling variants from community-submitted (fictional) remarks
- Optional per-reason trend (is the top cause shrinking week over week?)
- HTML report export

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). New keywords need a test with a
realistic fictional remark; never commit real customer data.

## License

MIT — Copyright (c) 2026 Abu Samet Ibna Haque. See [LICENSE](LICENSE).
