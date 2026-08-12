# ERP Sales & Inventory Analytics (SAP B1-Style Schema)

## Project Overview
Built a relational ERP-style dataset (customers, items, warehouses, sales
orders, order lines, inventory) modeled on **SAP Business One's table
structure** — the same entity relationships used in real SAP B1 reporting
(Business Partners / Items / Sales Orders / Inventory) — and wrote
multi-table SQL analysis to answer sales performance, inventory risk,
and fulfillment questions.

## Important — read this before using it on your resume
This project uses a **self-generated dataset structured like SAP Business
One's schema**, not a live SAP HANA/B1 system — real SAP licenses aren't
freely accessible. This is a legitimate and common way for freshers to
demonstrate ERP-adjacent SQL skills, but be upfront about it if asked:
say you built a relational dataset modeled on SAP B1's table structure to
practice multi-table joins and business reporting, since you didn't have
access to a live SAP instance. That is a normal, respected answer.
Do NOT claim this was a client engagement or that you worked with SAP
software directly — you'd be misrepresenting the experience.

**If you want the real thing later:** SAP HANA Express Edition is free
to download and run locally, and SAP offers free Learning Hub trial
content — you could rebuild this project against an actual HANA instance
and then legitimately say you have hands-on SAP HANA experience.

## What I did
1. **Designed a relational schema** mirroring SAP B1: `customers` (OCRD),
   `items` (OITM), `warehouses` (OWHS), `orders`/`order_lines`
   (ORDR/RDR1), `inventory` (OITW) — 4,200 sales orders, 12,800+ order
   lines, 60 items, 120 customers.
2. **Cleaned and prepped the data** across multiple related tables:
   standardized region text, removed 127 duplicate order lines,
   re-derived 84 missing warehouse codes from customer region, and
   validated referential integrity between orders and items.
3. **Wrote 7 multi-table SQL queries** (JOINs across up to 3 tables,
   CTEs, window functions, ABC/Pareto classification, date functions)
   — see `analysis.sql`.
4. **Built a 4-panel dashboard** covering revenue trend, ABC item
   classification, regional performance, and low-stock alerts.

## Key findings (from actual query output)
- **13 items (22% of the catalog) drive 70% of total revenue** — a
  textbook ABC/Pareto pattern, with the remaining 47 items contributing
  just 30%, most of them Industrial Pumps.
- **West region generates the highest revenue** (~₹65M) despite not
  having the most orders — driven by a higher average order value from
  Wholesale customers.
- Multiple **Spare Parts SKUs are consistently understocked** across
  warehouses, with some East DC items running 40+ units below reorder level.
- Average order fulfillment lag is stable across warehouses (~3.0–3.3 days),
  suggesting fulfillment speed isn't the main lever — inventory
  availability is.
- Retail customers have the highest order cancellation rate (9.05%)
  versus Distributors (6.76%).

## Files
- `raw_*.csv` — original raw master/transaction data (with intentional
  data quality issues)
- `clean_data.py` — cleaning/prep script across all 6 tables
- `*_clean.csv` — cleaned tables
- `analysis.sql` — all 7 SQL queries (multi-table JOINs, CTEs, window
  functions, ABC classification, date functions)
- `run_sql.py` — loads all tables into SQLite and runs the analysis
- `dashboard.py` — builds the dashboard
- `dashboard.png` — final dashboard

## Resume bullets (copy-paste ready — numbers are real, pulled from this project)

**ERP Sales & Inventory Analytics — SQL, Python, Data Modeling**
- Designed a relational dataset modeled on SAP Business One's schema
  (Business Partners, Items, Sales Orders, Inventory) with 4,200+ orders
  and 12,800+ order lines across 5 regional warehouses
- Wrote multi-table SQL queries (JOINs, CTEs, window functions) to
  perform ABC/Pareto revenue analysis, identifying that 22% of items
  drove 70% of total revenue
- Built a low-stock alerting query joining inventory and item master
  data, surfacing 15+ SKUs below reorder threshold across warehouses
- Analyzed regional sales performance and fulfillment lag, finding the
  West region led revenue despite average fulfillment times, pointing
  to inventory availability — not delivery speed — as the key constraint

## Notes for the interview
- Be ready to say clearly: this is a self-built dataset modeled on SAP
  B1's schema, used to practice ERP-style multi-table SQL — not a live
  SAP HANA system. This is a completely normal thing for a fresher
  project and interviewers respect the honesty.
- Know what ABC/Pareto analysis is and why it matters for inventory
  strategy (focus attention on high-revenue, low-count items).
- Be ready to walk through the JOIN logic in at least 2 queries live.
