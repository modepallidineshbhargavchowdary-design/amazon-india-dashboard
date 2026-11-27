# Amazon India Sales Dashboard

**Student:** Dinesh Bhargav | **Tool used:** Excel (formula-driven dashboard with filters), plus an interactive web version

## 1. Project overview
Manoj needs one dashboard to give his manager Ravi, who is not from a technical background. It has to show how Amazon India's business is performing on sales, profit, products, order status, payment, fulfilment and states. Ravi should be able to see whether the business is growing and where orders are being lost, and change filters himself without technical help.

## 2. Dataset
- File: `data/Amazon Sales Data India.xlsx` (original, unedited)
- 10,000 rows (one per order) and 13 columns: Order_ID, Order_Date, Category, Product, Quantity, Unit_Price_INR, Discount_Pct, Total_Sales_INR, Profit_INR, Payment_Method, Fulfillment, Order_Status, Ship_State.
- Date range: 1 Jan 2024 to 30 Aug 2026 (32 months). August 2026 is a partial month.
- 5 categories, 25 products, 5 payment methods, 3 fulfilment methods, 4 order statuses and 10 states.
- The brief (`docs/brief.pdf`) asks for four sections. All four are on the dashboard page:
  1. Overall sales and profit with a monthly trend
  2. Category and top-10 product performance
  3. Order status with return and cancellation rates by category
  4. Payment, fulfilment and state performance

## 3. Data preparation
- **Checks done:**
  - Missing values: 0 empty cells.
  - Duplicates: 0 duplicate rows and 0 repeated Order_IDs.
  - Data types: Quantity is always positive. Sales and profit are never negative. Order_Status has only the 4 expected values.
  - Dates are kept exactly as received. The first and last dates (2024-01-01 and 2026-08-30) match the original file.
- **Fields I created** (on the `Data` sheet of the dashboard workbook; the original file is untouched):
  - `Month` = `LEFT(Order_Date, 7)`, for example `2025-07`. Used for the monthly trend.
  - `In_Filter` = 1 if the row matches all five dashboard filters, otherwise 0. Every KPI and chart sums only rows where `In_Filter = 1`.
- **Cancelled and returned orders:**
  - The dataset still records their sales value, but their profit is 0.
  - I keep them in Total Sales as booked sales, so totals reconcile with the source file.
  - I also report them separately as counts, rates and a category chart. Together they are 985 orders worth ₹1.56 Cr, or 10.0% of booked sales.
  - Sales from delivered and shipped orders only come to ₹14.01 Cr. Profit is unaffected, because returned and cancelled orders carry zero profit.
  - Discount is already included in Total_Sales_INR, so it is not subtracted again.

## 4. KPI definitions
All formulas are on the `Calculations` sheet. `F` = rows where `Data[In_Filter] = 1`.
- **Total Sales** = `SUMIFS(Total_Sales_INR, In_Filter, 1)` → ₹15.58 Cr
- **Total Profit** = `SUMIFS(Profit_INR, In_Filter, 1)` → ₹3.32 Cr
- **Total Orders** = `COUNTIFS(In_Filter, 1)` (Order_ID is unique) → 10,000
- **Total Units Sold** = `SUMIFS(Quantity, In_Filter, 1)` → 24,926
- **Average Order Value** = Total Sales ÷ Total Orders → ₹15,579
- **Profit Margin %** = Total Profit ÷ Total Sales → 21.29%
- **Delivered / Shipped / Returned / Cancelled Orders** = `COUNTIFS(In_Filter, 1, Order_Status, "<status>")` → 8,147 / 868 / 485 / 500
- **Return Rate %** = Returned Orders ÷ Total Orders → 4.85%
- **Cancellation Rate %** = Cancelled Orders ÷ Total Orders → 5.00%
- **Category, payment, fulfilment and state values** = the same `SUMIFS`/`COUNTIFS` with an extra condition on that column, shown in ₹ lakh in the charts.
- **Top 10 products** = `LARGE` over the sales of all 25 products, with `INDEX/MATCH` to return the product name.

The KPI cards are linked to these formulas, not typed in. Changing any yellow filter on the dashboard updates every card and chart. I checked every total against pandas sums of the source file, both unfiltered and with filters applied, and they match exactly.

## 5. Dashboard preview
![Dashboard](screenshots/dashboard.png)

PDF export: `screenshots/dashboard.pdf`

## 6. Key findings
1. **Sales are growing slightly, and the margin is steady.** January–August sales were ₹3.89 Cr in 2024 and ₹3.85 Cr in 2025, then rose to ₹4.14 Cr in 2026 (+7.5%). July 2026 was the best month (₹64.4 L). The profit margin stayed between 21.2% and 21.4% every year, so growth is not coming from deeper discounting.
2. **Electronics & Mobiles brings in 79.3% of sales** (₹12.36 Cr) from only 30% of orders. All categories earn a similar margin (20.9–21.6%), so this category leads because its products are expensive, not because it is more profitable per rupee. Five of the top 10 products are electronics, and they are the top five, led by Laptop Backpack (₹2.65 Cr) and Power Bank 20000mAh (₹2.55 Cr).
3. **About 1 in 10 orders is lost.** Returns (4.85%) and cancellations (5.00%) together are 985 orders and ₹1.56 Cr of booked sales, all with zero profit. Electronics has the highest return rate (5.39%, 164 orders). Apparel & Fashion has the highest cancellation rate (5.74%, 148 orders).
4. **UPI and Amazon FBA dominate.** UPI brings in 50.4% of sales and FBA 69.0%. FBA orders have the lowest loss rate: 9.31% are returned or cancelled, against 11.24% for Seller Flex. By payment method, Credit/Debit Card orders have the highest loss rate (11.04%) and Amazon Pay Later the lowest (7.63%).
5. **Three states bring in almost half of sales.** Maharashtra (₹2.96 Cr), Karnataka (₹2.44 Cr) and Delhi (₹2.24 Cr) together make up 49.0%. Kerala and Rajasthan are the smallest, at about ₹66 L each.

## 7. Recommendations
1. **Cut electronics returns first.** Electronics carries 79% of sales and the highest return rate (finding 3), so each returned electronics order costs the most. Review product listings, specifications and packaging for the top electronics products, and track return reasons. Bringing the electronics return rate down from 5.39% to the average of 4.85% would have saved about 16 high-value orders over the 32 months in the data.
2. **Move more sellers from Seller Flex and FBM to FBA.** FBA already handles 69% of sales with the lowest return and cancellation rate (finding 4). Every order shifted from Seller Flex lowers the chance of a lost order by about 2 percentage points.
3. **Protect the top three states and test growth in the smallest ones.** Keep stock levels and delivery speed strongest in Maharashtra, Karnataka and Delhi (49% of sales, finding 5). Run targeted UPI or Pay Later offers in Kerala and Rajasthan, where sales are lowest.

## 8. How to use the dashboard
- Open `dashboard/Amazon_India_Dashboard.xlsx` in Excel. The `Dashboard` sheet opens first.
- The **5 yellow filter cells** at the top (Category, State, Order Status, Payment, Fulfillment) are drop-down lists. Pick a value to filter every KPI card and chart, or pick `All` to reset.
- Selecting `Returned` as the Order Status makes the return rate 100% by design. Use `All` to see overall rates.
- The `Calculations` sheet shows every formula behind the cards and charts. The `Data` sheet holds the 10,000 source rows plus the two helper columns.
- **Interactive web version:** `dashboard/interactive_dashboard.html` opens in any browser with no installation. It has the same sections plus date-range filters and CSV export.
- `scripts/build_excel_dashboard.py` rebuilds the Excel dashboard from the original dataset (needs pandas, openpyxl and xlsxwriter).

## 9. Limitations
- There are no refund, settlement or cost records, so the true money lost on returns and cancellations is unknown. Booked value is shown instead.
- There are no customer IDs, so repeat customers and customer segments are not covered.
- There are no delivery dates, so delivery speed can't be measured.
- August 2026 is a partial month (it ends on the 30th), so its total is not a full-month figure.
- The dataset is an educational sample, not verified Amazon operating data.

## Repository structure
```
├── README.md
├── data/
│   └── Amazon Sales Data India.xlsx        # original dataset (unedited)
├── dashboard/
│   ├── Amazon_India_Dashboard.xlsx         # main Excel dashboard
│   └── interactive_dashboard.html          # browser version
├── screenshots/
│   ├── dashboard.png
│   └── dashboard.pdf
├── scripts/
│   └── build_excel_dashboard.py            # rebuilds the Excel dashboard
└── docs/
    └── brief.pdf                           # project brief
```
