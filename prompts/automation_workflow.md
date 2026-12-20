# Automation workflow — weekly return review

1. Export last week's orders (status, reason/remark, product, courier,
   district, delivery/return/packaging/ad costs) to CSV.
2. Run:
   `return-reason-radar analyze orders.csv --format json --strict-return-rate 0.25 > report.json`
   Exit code 2 means the return rate breached your threshold — alert the owner.
3. Feed `report.json` to an agent using `prompts/system_agent.md`.
4. Post the top-3 fixes to the team chat; assign one owner per fix.
5. Next week, compare `weekly` trend and the same reason's share before
   claiming a fix worked. One week is noise; two moving together is signal.
