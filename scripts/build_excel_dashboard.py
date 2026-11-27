"""Builds dashboard/Amazon_India_Dashboard.xlsx from the original dataset.

Every KPI card and chart is driven by formulas (COUNTIFS / SUMIFS) on the Data
sheet, filtered by the five drop-down filters on the Dashboard sheet, so the
numbers update when a filter changes. Cached values for the default "All"
selection are stored so the file shows correct numbers as soon as it opens.

Run from the repository root:  python scripts/build_excel_dashboard.py
"""
from pathlib import Path
import pandas as pd
import xlsxwriter
from xlsxwriter.utility import xl_rowcol_to_cell as rc, xl_col_to_name as coln

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "Amazon Sales Data India.xlsx"
OUT = ROOT / "dashboard" / "Amazon_India_Dashboard.xlsx"

df = pd.read_excel(SRC)
N = len(df)
assert N == 10000 and df.Order_ID.is_unique and df.notna().all().all()
df["Month"] = df["Order_Date"].astype(str).str[:7]
LAST = N + 1                      # last data row (1-based, header in row 1)

wb = xlsxwriter.Workbook(OUT)
wb.set_calc_mode("auto")
F = lambda **k: wb.add_format({"font_name": "Calibri", **k})
f_title = F(bold=True, font_size=22, font_color="#232F3E")
f_sub = F(italic=True, font_size=10, font_color="#555555")
f_flab = F(bold=True, font_size=10, font_color="#FFFFFF", bg_color="#232F3E", align="center", valign="vcenter", border=1)
f_fval = F(bold=True, font_size=10, bg_color="#FFF4D6", align="center", valign="vcenter", border=1, border_color="#FF9900")
f_klab = F(font_size=10, font_color="#555555", bg_color="#F3F6F9", align="center", valign="vcenter", top=2, top_color="#FF9900", left=1, right=1, left_color="#D0D7DE", right_color="#D0D7DE")
f_kcr = F(bold=True, font_size=18, font_color="#232F3E", bg_color="#F3F6F9", align="center", valign="vcenter", num_format='"₹ "0.00" Cr"', left=1, right=1, bottom=1, border_color="#D0D7DE")
f_kint = F(bold=True, font_size=18, font_color="#232F3E", bg_color="#F3F6F9", align="center", valign="vcenter", num_format="#,##0", left=1, right=1, bottom=1, border_color="#D0D7DE")
f_krs = F(bold=True, font_size=18, font_color="#232F3E", bg_color="#F3F6F9", align="center", valign="vcenter", num_format='"₹ "#,##0', left=1, right=1, bottom=1, border_color="#D0D7DE")
f_kpct = F(bold=True, font_size=18, font_color="#232F3E", bg_color="#F3F6F9", align="center", valign="vcenter", num_format="0.00%", left=1, right=1, bottom=1, border_color="#D0D7DE")
f_sec = F(bold=True, font_size=13, font_color="#FFFFFF", bg_color="#FF9900", valign="vcenter")
f_hdr = F(bold=True, bg_color="#232F3E", font_color="#FFFFFF", border=1)
f_num = F(num_format="#,##0.00")
f_int = F(num_format="#,##0")
f_pct = F(num_format="0.00%")
f_note = F(italic=True, font_size=9, font_color="#666666", text_wrap=True, valign="top")

dash = wb.add_worksheet("Dashboard")
calc = wb.add_worksheet("Calculations")
data = wb.add_worksheet("Data")
lists = wb.add_worksheet("Lists")

# ---------------- Data sheet: original 13 columns + 2 helper columns ----------------
cols = list(df.columns[:13])
data.write_row(0, 0, cols + ["Month", "In_Filter"], f_hdr)
for i, row in enumerate(df[cols].itertuples(index=False), start=1):
    data.write_row(i, 0, list(row))
FILTERS = {  # dashboard filter cell -> Data column letter
    "Category": ("C", "$C$5"), "Ship_State": ("M", "$F$5"), "Order_Status": ("L", "$I$5"),
    "Payment_Method": ("J", "$L$5"), "Fulfillment": ("K", "$O$5")}
for i in range(1, N + 1):
    r = i + 1
    data.write_formula(i, 13, f"=LEFT(B{r},7)", None, df.Month.iloc[i - 1])
    cond = ",".join(f'OR(Dashboard!{cell}="All",{c}{r}=Dashboard!{cell})' for c, cell in FILTERS.values())
    data.write_formula(i, 14, f"=IF(AND({cond}),1,0)", None, 1)
data.set_column(0, 0, 15); data.set_column(1, 1, 11); data.set_column(2, 3, 26)
data.set_column(4, 8, 13); data.set_column(9, 12, 20); data.freeze_panes(1, 0)
data.autofilter(0, 0, N, 14)

def rng(col):
    return f"Data!${col}$2:${col}${LAST}"
INF, SALES, PROFIT, QTY, STATUS = rng("O"), rng("H"), rng("I"), rng("E"), rng("L")

# ---------------- Lists sheet (drop-down sources) ----------------
lists_ranges = {}
for j, key in enumerate(FILTERS):
    vals = ["All"] + sorted(df[key].unique())
    lists.write(0, j, key, f_hdr)
    lists.write_column(1, j, vals)
    lists_ranges[key] = f"=Lists!${coln(j)}$2:${coln(j)}${len(vals) + 1}"
lists.hide()

# ---------------- Calculations sheet ----------------
calc.set_column(0, 0, 30); calc.set_column(1, 8, 16)
row = 0
def block(title, headers):
    global row
    calc.write(row, 0, title, f_sec); calc.set_row(row, 18)
    calc.write_row(row + 1, 0, headers, f_hdr)
    row += 2

# KPIs
block("KPIs (filtered)", ["Metric", "Value", "Formula"])
d = df
kpi = {}
def kpi_row(name, formula, value, fmt):
    global row
    calc.write(row, 0, name)
    calc.write_formula(row, 1, formula, fmt, value)
    calc.write(row, 2, formula.lstrip("="), f_note)
    kpi[name] = rc(row, 1, True, True)
    row += 1
kpi_row("Total Sales (₹)", f"=SUMIFS({SALES},{INF},1)", d.Total_Sales_INR.sum(), f_num)
kpi_row("Total Profit (₹)", f"=SUMIFS({PROFIT},{INF},1)", d.Profit_INR.sum(), f_num)
kpi_row("Total Orders", f"=COUNTIFS({INF},1)", N, f_int)
kpi_row("Total Units Sold", f"=SUMIFS({QTY},{INF},1)", d.Quantity.sum(), f_int)
kpi_row("Average Order Value (₹)", f"=IFERROR({kpi['Total Sales (₹)']}/{kpi['Total Orders']},0)", d.Total_Sales_INR.sum() / N, f_num)
kpi_row("Profit Margin %", f"=IFERROR({kpi['Total Profit (₹)']}/{kpi['Total Sales (₹)']},0)", d.Profit_INR.sum() / d.Total_Sales_INR.sum(), f_pct)
for s in ["Delivered", "Shipped", "Returned", "Cancelled"]:
    kpi_row(f"{s} Orders", f'=COUNTIFS({INF},1,{STATUS},"{s}")', int((d.Order_Status == s).sum()), f_int)
kpi_row("Return Rate %", f"=IFERROR({kpi['Returned Orders']}/{kpi['Total Orders']},0)", (d.Order_Status == "Returned").mean(), f_pct)
kpi_row("Cancellation Rate %", f"=IFERROR({kpi['Cancelled Orders']}/{kpi['Total Orders']},0)", (d.Order_Status == "Cancelled").mean(), f_pct)
kpi_row("Returned + Cancelled Sales (₹)", f'=SUMIFS({SALES},{INF},1,{STATUS},"Returned")+SUMIFS({SALES},{INF},1,{STATUS},"Cancelled")',
        d.loc[d.Order_Status.isin(["Returned", "Cancelled"]), "Total_Sales_INR"].sum(), f_num)
row += 1

def group_table(title, field, col, metrics, order=None, extra=None):
    """metrics: list of (header, kind) with kind in sales_l, profit_l, units, orders, returned, cancelled"""
    global row
    block(title, [field] + [m[0] for m in metrics])
    keys = order if order is not None else sorted(df[field].unique())
    start = row
    for k in keys:
        calc.write(row, 0, k)
        sub = df[df[field] == k]
        crit = f'{rng(col)},{rc(row, 0)}'
        for j, (_, kind) in enumerate(metrics, start=1):
            if kind == "sales_l":
                fml, val, fmt = f"=SUMIFS({SALES},{INF},1,{crit})/100000", sub.Total_Sales_INR.sum() / 1e5, f_num
            elif kind == "profit_l":
                fml, val, fmt = f"=SUMIFS({PROFIT},{INF},1,{crit})/100000", sub.Profit_INR.sum() / 1e5, f_num
            elif kind == "units":
                fml, val, fmt = f"=SUMIFS({QTY},{INF},1,{crit})", sub.Quantity.sum(), f_int
            elif kind == "orders":
                fml, val, fmt = f"=COUNTIFS({INF},1,{crit})", len(sub), f_int
            elif kind in ("Returned", "Cancelled"):
                fml, val, fmt = f'=COUNTIFS({INF},1,{crit},{STATUS},"{kind}")', int((sub.Order_Status == kind).sum()), f_int
            calc.write_formula(row, j, fml, fmt, val)
        row += 1
    end = row - 1
    row += 1
    return start, end

month_order = sorted(df.Month.unique())
m0, m1 = group_table("Monthly trend (₹ Lakh)", "Month", "N", [("Sales (₹ L)", "sales_l"), ("Profit (₹ L)", "profit_l")], order=month_order)
c0, c1 = group_table("Category performance", "Category", "C",
                     [("Sales (₹ L)", "sales_l"), ("Profit (₹ L)", "profit_l"), ("Units Sold", "units"),
                      ("Orders", "orders"), ("Returned", "Returned"), ("Cancelled", "Cancelled")],
                     order=list(df.groupby("Category").Total_Sales_INR.sum().sort_values(ascending=False).index))
p0, p1 = group_table("All products (₹ Lakh)", "Product", "D", [("Sales (₹ L)", "sales_l")])
# tie-break helper so LARGE/MATCH returns distinct products
calc.write(p0 - 1, 2, "Rank key", f_hdr)
prod_sorted = sorted(df.Product.unique())
for i, r in enumerate(range(p0, p1 + 1)):
    v = df[df.Product == prod_sorted[i]].Total_Sales_INR.sum() / 1e5 + (r + 1) / 1e9
    calc.write_formula(r, 2, f"={rc(r, 1)}+ROW()/1000000000", f_num, v)
keyrng = f"${coln(2)}${p0 + 1}:${coln(2)}${p1 + 1}"
namerng = f"$A${p0 + 1}:$A${p1 + 1}"
block("Top 10 products by sales (₹ Lakh)", ["Product", "Sales (₹ L)", "Rank"])
t0 = row
top = df.groupby("Product").Total_Sales_INR.sum().sort_values(ascending=False).head(10)
for k in range(1, 11):
    calc.write_formula(row, 0, f"=INDEX({namerng},MATCH(LARGE({keyrng},{k}),{keyrng},0))", None, top.index[k - 1])
    calc.write_formula(row, 1, f"=ROUND(LARGE({keyrng},{k}),4)", f_num, top.iloc[k - 1] / 1e5)
    calc.write(row, 2, k)
    row += 1
t1 = row - 1
row += 1
order_by = lambda f: list(df.groupby(f).Total_Sales_INR.sum().sort_values(ascending=False).index)
y0, y1 = group_table("Payment methods", "Payment_Method", "J", [("Sales (₹ L)", "sales_l"), ("Profit (₹ L)", "profit_l")], order=order_by("Payment_Method"))
f0, f1 = group_table("Fulfillment methods", "Fulfillment", "K", [("Sales (₹ L)", "sales_l"), ("Profit (₹ L)", "profit_l")], order=order_by("Fulfillment"))
s0, s1 = group_table("State performance", "Ship_State", "M", [("Sales (₹ L)", "sales_l"), ("Profit (₹ L)", "profit_l"), ("Orders", "orders")], order=order_by("Ship_State"))
calc.write(row, 0, "All values come from COUNTIFS/SUMIFS on the Data sheet where In_Filter = 1. In_Filter is 1 when a row matches all five Dashboard filters.", f_note)

# ---------------- Dashboard sheet ----------------
dash.hide_gridlines(2)
dash.set_portrait(); dash.set_paper(9); dash.fit_to_pages(1, 1); dash.center_horizontally()
dash.set_margins(0.3, 0.3, 0.4, 0.4)
dash.set_column(0, 0, 1.5); dash.set_column(1, 24, 9.5)
dash.write(0, 1, "Amazon India Sales Dashboard", f_title); dash.set_row(0, 32)
dash.write(1, 1, "Source: data/Amazon Sales Data India.xlsx (10,000 orders, 1 Jan 2024 – 30 Aug 2026; Aug 2026 is partial). Values in ₹; Cr = crore, L = lakh. Change the yellow filters to update every card and chart.", f_sub)

# filters (row 4 labels, row 5 values)
for (key, (_, cell)), label in zip(FILTERS.items(), ["Category", "State", "Order Status", "Payment", "Fulfillment"]):
    col = xlsxwriter.utility.xl_cell_to_rowcol(cell.replace("$", ""))[1]
    dash.merge_range(3, col, 3, col + 1, label, f_flab)
    dash.merge_range(4, col, 4, col + 1, "All", f_fval)
    dash.data_validation(4, col, 4, col, {"validate": "list", "source": lists_ranges[key]})
dash.set_row(3, 18); dash.set_row(4, 20)

def card(r, c, label, formula, value, fmt, width=2):
    dash.merge_range(r, c, r, c + width - 1, label, f_klab)
    dash.merge_range(r + 1, c, r + 1, c + width - 1, "", fmt)
    dash.write_formula(r + 1, c, formula, fmt, value)

ks = lambda n: f"=Calculations!{kpi[n]}"
cards1 = [("Total Sales", f"{ks('Total Sales (₹)')}/10000000", df.Total_Sales_INR.sum() / 1e7, f_kcr),
          ("Total Profit", f"{ks('Total Profit (₹)')}/10000000", df.Profit_INR.sum() / 1e7, f_kcr),
          ("Total Orders", ks("Total Orders"), N, f_kint),
          ("Units Sold", ks("Total Units Sold"), int(df.Quantity.sum()), f_kint),
          ("Average Order Value", ks("Average Order Value (₹)"), df.Total_Sales_INR.sum() / N, f_krs),
          ("Profit Margin %", ks("Profit Margin %"), df.Profit_INR.sum() / df.Total_Sales_INR.sum(), f_kpct)]
cards2 = [(f"{s} Orders", ks(f"{s} Orders"), int((df.Order_Status == s).sum()), f_kint) for s in ["Delivered", "Shipped", "Returned", "Cancelled"]] + [
          ("Return Rate %", ks("Return Rate %"), (df.Order_Status == "Returned").mean(), f_kpct),
          ("Cancellation Rate %", ks("Cancellation Rate %"), (df.Order_Status == "Cancelled").mean(), f_kpct)]
dash.merge_range(6, 1, 6, 24, "1) Overall Sales & Profit Performance", f_sec)
for i, c in enumerate(cards1):
    card(7, 1 + i * 4, *c, width=4)
dash.set_row(8, 30)

def chart(kind, title, series, ytitle, sub=None, labels=True, size=(None, None)):
    ch = wb.add_chart({"type": kind, **({"subtype": sub} if sub else {})})
    for name, cats, vals, color in series:
        s = {"name": name, "categories": cats, "values": vals, "fill": {"color": color}, "line": {"color": color, "width": 2.25}}
        if labels:
            s["data_labels"] = {"value": True, "num_format": "#,##0", "font": {"size": 7}}
        if kind == "line":
            s.pop("fill"); s["marker"] = {"type": "circle", "size": 4, "fill": {"color": color}, "border": {"color": color}}
        ch.add_series(s)
    ch.set_title({"name": title, "name_font": {"size": 11, "bold": True}})
    ax = {"name": ytitle, "name_font": {"size": 8}, "num_format": "#,##0", "num_font": {"size": 8}, "major_gridlines": {"visible": True, "line": {"color": "#E5E5E5"}}}
    if kind == "bar":
        ch.set_x_axis(ax); ch.set_y_axis({"num_font": {"size": 8}, "reverse": True})
    else:
        ch.set_y_axis(ax); ch.set_x_axis({"num_font": {"size": 8, "rotation": -45 if kind == "line" else 0}})
    ch.set_legend({"position": "bottom", "font": {"size": 8}})
    ch.set_chartarea({"border": {"color": "#D0D7DE"}})
    return ch

C = lambda c, a, b: f"=Calculations!${coln(c)}${a + 1}:${coln(c)}${b + 1}"
ORANGE, NAVY, TEAL, GREY, RED = "#FF9900", "#232F3E", "#1A9E8F", "#8A99A8", "#D64545"

trend = chart("line", "Monthly Sales & Profit Trend (₹ Lakh)",
              [("Sales", C(0, m0, m1), C(1, m0, m1), ORANGE), ("Profit", C(0, m0, m1), C(2, m0, m1), NAVY)], "₹ Lakh", labels=False)
trend.set_size({"width": 1640, "height": 300})
dash.insert_chart(10, 1, trend, {"y_offset": 6})

dash.merge_range(26, 1, 26, 24, "2) Category & Product Performance", f_sec)
ch = chart("column", "Category-wise Sales & Profit (₹ Lakh)", [("Sales", C(0, c0, c1), C(1, c0, c1), ORANGE), ("Profit", C(0, c0, c1), C(2, c0, c1), NAVY)], "₹ Lakh")
ch.set_size({"width": 545, "height": 330}); dash.insert_chart(27, 1, ch, {"y_offset": 12})
ch = chart("column", "Category-wise Units Sold", [("Units Sold", C(0, c0, c1), C(3, c0, c1), TEAL)], "Units")
ch.set_size({"width": 545, "height": 330}); dash.insert_chart(27, 9, ch, {"y_offset": 12})
ch = chart("bar", "Top 10 Products by Sales (₹ Lakh)", [("Sales", C(0, t0, t1), C(1, t0, t1), ORANGE)], "₹ Lakh")
ch.set_legend({"none": True}); ch.set_size({"width": 545, "height": 330}); dash.insert_chart(27, 17, ch, {"y_offset": 12})

dash.merge_range(45, 1, 45, 24, "3) Order Status & Revenue Loss", f_sec)
for i, c in enumerate(cards2):
    card(46, 1 + i * 4, *c, width=4)
dash.set_row(47, 30)
ch = chart("column", "Category-wise Returns & Cancellations (orders)", [("Returned", C(0, c0, c1), C(5, c0, c1), ORANGE), ("Cancelled", C(0, c0, c1), C(6, c0, c1), RED)], "Orders")
ch.set_size({"width": 1640, "height": 290}); dash.insert_chart(49, 1, ch, {"y_offset": 12})

dash.merge_range(65, 1, 65, 24, "4) Payment, Fulfillment & Geographic Performance", f_sec)
ch = chart("column", "Sales & Profit by Payment Method (₹ Lakh)", [("Sales", C(0, y0, y1), C(1, y0, y1), ORANGE), ("Profit", C(0, y0, y1), C(2, y0, y1), NAVY)], "₹ Lakh")
ch.set_size({"width": 820, "height": 320}); dash.insert_chart(66, 1, ch, {"y_offset": 12})
ch = chart("column", "Sales & Profit by Fulfillment Method (₹ Lakh)", [("Sales", C(0, f0, f1), C(1, f0, f1), ORANGE), ("Profit", C(0, f0, f1), C(2, f0, f1), NAVY)], "₹ Lakh")
ch.set_size({"width": 820, "height": 320}); dash.insert_chart(66, 13, ch, {"y_offset": 12})
ch = chart("column", "State-wise Sales & Profit (₹ Lakh)", [("Sales", C(0, s0, s1), C(1, s0, s1), ORANGE), ("Profit", C(0, s0, s1), C(2, s0, s1), NAVY)], "₹ Lakh")
ch.set_size({"width": 820, "height": 320}); dash.insert_chart(83, 1, ch, {"y_offset": 12})
ch = chart("column", "State-wise Orders", [("Orders", C(0, s0, s1), C(3, s0, s1), TEAL)], "Orders")
ch.set_size({"width": 820, "height": 320}); dash.insert_chart(83, 13, ch, {"y_offset": 12})
dash.print_area(0, 0, 100, 25)
dash.activate()
wb.close()
print("Wrote", OUT)
