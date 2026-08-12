-- =========================================================
-- ERP Sales & Inventory Analytics (SAP B1-style schema)
-- Tables: customers, items, warehouses, orders, order_lines, inventory
-- =========================================================

-- 1. Revenue by region and customer group (multi-table join + CTE)
WITH order_revenue AS (
    SELECT o.DocEntry, o.CardCode, o.WhsCode, o.Status,
           SUM(ol.LineTotal) AS order_total
    FROM orders o
    JOIN order_lines ol ON o.DocEntry = ol.DocEntry
    WHERE o.Status = 'Closed'
    GROUP BY o.DocEntry
)
SELECT
    c.Region,
    c.CustomerGroup,
    COUNT(DISTINCT r.DocEntry) AS closed_orders,
    ROUND(SUM(r.order_total), 2) AS total_revenue,
    ROUND(AVG(r.order_total), 2) AS avg_order_value
FROM order_revenue r
JOIN customers c ON r.CardCode = c.CardCode
GROUP BY c.Region, c.CustomerGroup
ORDER BY total_revenue DESC;


-- 2. Top 10 items by revenue, with category (join + window function for rank)
WITH item_revenue AS (
    SELECT i.ItemCode, i.ItemName, i.Category, SUM(ol.LineTotal) AS revenue
    FROM order_lines ol
    JOIN items i ON ol.ItemCode = i.ItemCode
    JOIN orders o ON ol.DocEntry = o.DocEntry
    WHERE o.Status = 'Closed'
    GROUP BY i.ItemCode
)
SELECT
    ItemCode, ItemName, Category, ROUND(revenue,2) AS revenue,
    RANK() OVER (ORDER BY revenue DESC) AS revenue_rank
FROM item_revenue
ORDER BY revenue_rank
LIMIT 10;


-- 3. ABC analysis (Pareto): cumulative revenue share by item (window function)
WITH item_revenue AS (
    SELECT i.ItemCode, SUM(ol.LineTotal) AS revenue
    FROM order_lines ol
    JOIN items i ON ol.ItemCode = i.ItemCode
    JOIN orders o ON ol.DocEntry = o.DocEntry
    WHERE o.Status = 'Closed'
    GROUP BY i.ItemCode
),
ranked AS (
    SELECT ItemCode, revenue,
           SUM(revenue) OVER (ORDER BY revenue DESC) AS running_total,
           SUM(revenue) OVER () AS grand_total
    FROM item_revenue
)
SELECT
    ItemCode, ROUND(revenue,2) AS revenue,
    ROUND(100.0 * running_total / grand_total, 2) AS cumulative_pct,
    CASE WHEN 100.0 * running_total / grand_total <= 70 THEN 'A'
         WHEN 100.0 * running_total / grand_total <= 90 THEN 'B'
         ELSE 'C' END AS abc_class
FROM ranked
ORDER BY revenue DESC;


-- 4. Low-stock alert: items below reorder level, by warehouse (join + subquery)
SELECT
    inv.WhsCode, w.WhsName, inv.ItemCode, i.ItemName,
    inv.OnHandQty, inv.ReorderLevel,
    (inv.ReorderLevel - inv.OnHandQty) AS units_short
FROM inventory inv
JOIN items i ON inv.ItemCode = i.ItemCode
JOIN warehouses w ON inv.WhsCode = w.WhsCode
WHERE inv.OnHandQty < inv.ReorderLevel
ORDER BY units_short DESC
LIMIT 15;


-- 5. Average order fulfillment lag by warehouse (join + aggregation)
SELECT
    w.WhsName,
    COUNT(*) AS closed_orders,
    ROUND(AVG(o.FulfillmentLagDays), 2) AS avg_fulfillment_days,
    MAX(o.FulfillmentLagDays) AS max_fulfillment_days
FROM orders o
JOIN warehouses w ON o.WhsCode = w.WhsCode
WHERE o.Status = 'Closed'
GROUP BY w.WhsName
ORDER BY avg_fulfillment_days DESC;


-- 6. Monthly revenue trend (date functions + CTE)
WITH monthly AS (
    SELECT strftime('%Y-%m', o.DocDate) AS order_month, SUM(ol.LineTotal) AS revenue
    FROM orders o
    JOIN order_lines ol ON o.DocEntry = ol.DocEntry
    WHERE o.Status = 'Closed'
    GROUP BY order_month
)
SELECT order_month, ROUND(revenue,2) AS revenue,
       ROUND(revenue - LAG(revenue) OVER (ORDER BY order_month), 2) AS month_over_month_change
FROM monthly
ORDER BY order_month;


-- 7. Cancellation rate by customer group (join + conditional aggregation)
SELECT
    c.CustomerGroup,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN o.Status = 'Cancelled' THEN 1 ELSE 0 END) AS cancelled_orders,
    ROUND(100.0 * SUM(CASE WHEN o.Status = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(*), 2) AS cancel_rate_pct
FROM orders o
JOIN customers c ON o.CardCode = c.CardCode
GROUP BY c.CustomerGroup
ORDER BY cancel_rate_pct DESC;
