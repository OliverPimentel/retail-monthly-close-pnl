"""
FreshMart Retail Group - synthetic data generator for the monthly close case.

Everything here is fictitious. The structure mirrors how a real 8-store grocery
network records sales, expenses, head-office allocations and the accounting
close, including the kinds of posting errors that show up during a real close.

Run:
    python src/generate_data.py            (writes CSV files to ./data)
    python src/generate_data.py --out DIR  (writes somewhere else)

The random seed is fixed, so every run produces exactly the same files.
"""

import argparse
import calendar
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20251231
YEAR = 2025
rng = np.random.default_rng(SEED)

# ---------------------------------------------------------------------------
# 1. Stores
# Rule: 8 stores in the Campinas metro area. S04 (Cedro) and S07 (Quaresmeira)
# are deliberately similar in size and sales: they are the pair compared in the
# investigation page.
# base_daily_sales is an internal parameter (not exported).
# ---------------------------------------------------------------------------
STORES = [
    # id,   name,           city,         area m2, opened,              base daily sales
    ("S01", "Jequitiba",    "Campinas",   1450, date(2009, 3, 14),  145_000),
    ("S02", "Aroeira",      "Campinas",    980, date(2013, 8, 2),    95_000),
    ("S03", "Ipe Amarelo",  "Sumare",     1600, date(2011, 5, 20),  160_000),
    ("S04", "Cedro",        "Campinas",   1180, date(2017, 10, 7),  108_000),
    ("S05", "Sibipiruna",   "Indaiatuba", 1520, date(2014, 4, 11),  150_000),
    ("S06", "Manaca",       "Paulinia",    900, date(2019, 6, 28),   82_000),
    ("S07", "Quaresmeira",  "Americana",  1210, date(2016, 2, 19),  110_000),
    ("S08", "Tipuana",      "Jundiai",    1300, date(2021, 9, 3),   120_000),
]
STORE_A, STORE_B = "S04", "S07"

# ---------------------------------------------------------------------------
# 2. Departments
# Rule: Supplies is an internal department (bags, cleaning, packaging). It has
# products and costs but never has sales.
# mix = share of store sales, margin = average gross margin, avg_price = used to
# turn sales value into quantity.
# ---------------------------------------------------------------------------
DEPARTMENTS = [
    # id,  name,             has_sales, mix,  margin, avg_price, unit
    ("D1", "Produce",         1, 0.32, 0.40,   7.90, "kg"),
    ("D2", "Grocery",         1, 0.22, 0.24,  14.50, "unit"),
    ("D3", "Butcher",         1, 0.19, 0.30,  46.00, "kg"),
    ("D4", "Deli",            1, 0.13, 0.32,  58.00, "kg"),
    ("D5", "Bakery",          1, 0.06, 0.50,  18.00, "unit"),
    ("D6", "Prepared Foods",  1, 0.08, 0.60,  32.00, "kg"),
    ("D7", "Supplies",        0, 0.00, 0.00,   0.00, "unit"),
]

# ---------------------------------------------------------------------------
# 3. Calendar effects
# Rule: Saturday is the strongest day, Monday the weakest. December is strong,
# with an extra peak before Christmas and New Year. Dec 25 and Jan 1 open short
# hours. Sales grow slowly through the year (about 4%).
# ---------------------------------------------------------------------------
WEEKDAY = [0.85, 0.88, 0.95, 0.92, 1.08, 1.30, 1.02]  # Mon..Sun
MONTH = [0.97, 0.93, 0.98, 1.00, 1.00, 0.98, 0.99, 0.99, 0.98, 1.01, 1.03, 1.16]


def day_factor(d: date) -> float:
    f = WEEKDAY[d.weekday()] * MONTH[d.month - 1]
    f *= 1 + 0.04 * (d.timetuple().tm_yday / 365)
    if d.month == 12 and (20 <= d.day <= 24 or d.day >= 29):
        f *= 1.35
    if (d.month, d.day) in [(12, 25), (1, 1)]:
        f *= 0.35
    return f


def month_start(m: int) -> date:
    return date(YEAR, m, 1)


def r2(x):
    return float(np.round(x, 2))


# ---------------------------------------------------------------------------
# 4. Products (about 1,500)
# Rule: names are generic. Weight-sold items use kg, the rest unit. Reference
# cost is drawn around the department's average price minus its margin.
# ---------------------------------------------------------------------------
PRODUCT_BASES = {
    "D1": (["Tomato", "Potato", "Onion", "Carrot", "Banana", "Apple", "Orange", "Lemon",
            "Papaya", "Mango", "Pineapple", "Watermelon", "Melon", "Grape", "Strawberry",
            "Lettuce", "Cabbage", "Broccoli", "Cauliflower", "Zucchini", "Pumpkin",
            "Bell Pepper", "Cucumber", "Beetroot", "Sweet Potato", "Cassava", "Garlic",
            "Ginger", "Avocado", "Pear", "Kiwi", "Passion Fruit", "Guava", "Spinach",
            "Kale", "Arugula", "Chayote", "Eggplant", "Okra", "Mushroom"],
           ["Organic", "Premium", "Regular", "Small", "Large", "Hydroponic", "Imported", "Local"]),
    "D2": (["Rice", "Beans", "Pasta", "Coffee", "Sugar", "Flour", "Olive Oil", "Soybean Oil",
            "Tomato Sauce", "Canned Corn", "Canned Peas", "Cookies", "Crackers", "Cereal",
            "Oats", "Granola", "Honey", "Jam", "Peanut Butter", "Chocolate Bar", "Tea",
            "Juice", "Sparkling Water", "Soda", "Beer", "Wine", "Vinegar", "Salt",
            "Spices", "Detergent", "Soap", "Shampoo", "Toilet Paper", "Paper Towel",
            "Pet Food", "Baby Food", "Nuts", "Dried Fruit", "Popcorn", "Chips"],
           ["250g", "500g", "1kg", "2kg", "350ml", "1L", "2L", "Pack 6", "Family", "Light",
            "Whole", "Gourmet", "Value"]),
    "D3": (["Beef Rump", "Beef Sirloin", "Beef Ribs", "Ground Beef", "Chicken Breast",
            "Chicken Thigh", "Chicken Wings", "Pork Loin", "Pork Ribs", "Sausage",
            "Lamb Leg", "Beef Tenderloin", "Brisket", "Flank Steak"],
           ["Fresh", "Marinated", "Premium", "Value Pack", "Thin Cut", "Thick Cut",
            "Seasoned", "Frozen", "Organic", "Boneless"]),
    "D4": (["Ham", "Turkey Breast", "Salami", "Mortadella", "Mozzarella", "Parmesan",
            "Brie", "Gouda", "Provolone", "Cream Cheese", "Ricotta", "Yogurt", "Butter",
            "Pate", "Olives", "Smoked Salmon", "Bacon", "Prosciutto"],
           ["Sliced", "Whole", "Light", "Smoked", "Herbed", "Aged", "Fresh", "Imported",
            "Local", "Premium"]),
    "D5": (["French Bread", "Whole Wheat Bread", "Cheese Bread", "Croissant", "Cake",
            "Brownie", "Cookie", "Muffin", "Baguette", "Sourdough", "Donut"],
           ["Small", "Large", "Chocolate", "Vanilla", "Carrot", "Orange", "Corn", "Classic",
            "Filled", "Mini"]),
    "D6": (["Lasagna", "Salad Bowl", "Grilled Chicken", "Rice and Beans", "Soup", "Quiche",
            "Sandwich", "Wrap", "Fruit Salad", "Pasta Salad", "Stroganoff", "Roast Beef",
            "Vegetable Pie"],
           ["Small", "Medium", "Family", "Light", "Vegan", "Classic", "Spicy", "Kids",
            "Fit", "Premium"]),
    "D7": (["Plastic Bag", "Paper Bag", "Tray", "Cling Film", "Label Roll", "Cleaning Liquid",
            "Disposable Gloves", "Hair Net", "Paper Roll", "Foam Box"],
           ["Small", "Medium", "Large", "Pack 100", "Pack 500", "Industrial", "Standard",
            "Heavy Duty", "Eco", "Roll"]),
}
PRODUCT_COUNTS = {"D1": 320, "D2": 520, "D3": 140, "D4": 180, "D5": 110, "D6": 130, "D7": 100}


def build_products() -> pd.DataFrame:
    rows, pid = [], 1
    dept = {d[0]: d for d in DEPARTMENTS}
    for dep_id, n in PRODUCT_COUNTS.items():
        bases, variants = PRODUCT_BASES[dep_id]
        combos = [f"{b} {v}" for b in bases for v in variants]
        rng.shuffle(combos)
        unit = dept[dep_id][6]
        avg_price, margin = dept[dep_id][5], dept[dep_id][4]
        for name in combos[:n]:
            if dep_id == "D7":
                cost = rng.uniform(0.05, 25)
            else:
                cost = avg_price * (1 - margin) * rng.lognormal(0, 0.45)
            rows.append((f"P{pid:05d}", name, dep_id, unit, r2(max(cost, 0.05))))
            pid += 1
    return pd.DataFrame(rows, columns=["product_id", "product_name", "department_id",
                                       "sales_unit", "reference_cost"])


# ---------------------------------------------------------------------------
# 5. Daily sales by store and department (sales departments only)
# Rule: value = store base x calendar factor x department mix x noise (4%).
# Each store has a slightly different mix. Cost = value x (1 - margin), with the
# daily margin varying about 1.5 points around the department average.
# ---------------------------------------------------------------------------
def build_sales() -> pd.DataFrame:
    rows = []
    sales_depts = [d for d in DEPARTMENTS if d[2] == 1]
    days = [date(YEAR, 1, 1) + timedelta(days=i) for i in range(365)]
    for sid, *_rest, base in STORES:
        mix = np.array([d[3] for d in sales_depts]) * rng.uniform(0.9, 1.1, len(sales_depts))
        mix = mix / mix.sum()
        for d in days:
            total = base * day_factor(d) * rng.normal(1, 0.04)
            for (dep_id, _n, _h, _m, margin, price, _u), share in zip(sales_depts, mix):
                value = total * share * rng.normal(1, 0.03)
                m = margin + rng.normal(0, 0.015)
                qty = value / (price * rng.normal(1, 0.02))
                rows.append((d.isoformat(), sid, dep_id, r2(value), round(float(qty), 3),
                             r2(value * (1 - m))))
    return pd.DataFrame(rows, columns=["sales_date", "store_id", "department_id",
                                       "sales_amount", "quantity", "cost_amount"])


# ---------------------------------------------------------------------------
# 6. Chart of accounts (expense side)
# Rule: 8 groups, each with child accounts. rate = baseline share of monthly
# sales; entries = how many documents per store per month (min, max).
# kind: variable (follows sales), fixed (flat monthly), annual (once a year).
# ---------------------------------------------------------------------------
GROUPS = [
    ("G1", "Personnel"), ("G2", "Occupancy"), ("G3", "Utilities"), ("G4", "Maintenance"),
    ("G5", "Logistics"), ("G6", "Marketing"), ("G7", "Administrative"), ("G8", "Fees and Taxes"),
]
ACCOUNTS = [
    # id,        name,                              group, kind,      rate,   entries
    ("6.1.01", "Salaries and wages",                  "G1", "variable", 0.0720, (1, 1)),
    ("6.1.02", "Payroll taxes and benefits",          "G1", "variable", 0.0260, (1, 1)),
    ("6.1.03", "Overtime",                            "G1", "variable", 0.0040, (1, 1)),
    ("6.1.04", "Meal and transport vouchers",         "G1", "variable", 0.0110, (1, 2)),
    ("6.1.05", "Head office staff allocation",        "G1", "allocation", None, (1, 1)),
    ("6.2.01", "Rent",                                "G2", "fixed",    0.0220, (1, 1)),
    ("6.2.02", "Property tax",                        "G2", "fixed",    0.0025, (1, 1)),
    ("6.2.03", "Common area fees",                    "G2", "fixed",    0.0020, (1, 1)),
    ("6.2.04", "Insurance",                           "G2", "annual",   0.0030, (1, 1)),
    ("6.3.01", "Electricity",                         "G3", "variable", 0.0160, (1, 1)),
    ("6.3.02", "Water and sewage",                    "G3", "variable", 0.0025, (1, 1)),
    ("6.3.03", "Telecom and internet",                "G3", "fixed",    0.0012, (1, 2)),
    ("6.3.04", "Gas",                                 "G3", "variable", 0.0008, (1, 1)),
    ("6.4.01", "Refrigeration maintenance",           "G4", "variable", 0.0035, (1, 4)),
    ("6.4.02", "Building maintenance",                "G4", "variable", 0.0030, (1, 4)),
    ("6.4.03", "Equipment repair",                    "G4", "variable", 0.0025, (1, 4)),
    ("6.5.01", "Freight and delivery",                "G5", "variable", 0.0090, (4, 8)),
    ("6.5.02", "Fuel",                                "G5", "variable", 0.0030, (2, 4)),
    ("6.5.03", "Vehicle maintenance",                 "G5", "variable", 0.0012, (1, 2)),
    ("6.6.01", "Flyers and media",                    "G6", "variable", 0.0040, (1, 3)),
    ("6.6.02", "In-store promotions",                 "G6", "variable", 0.0020, (1, 2)),
    ("6.7.01", "Operating supplies",                  "G7", "variable", 0.0035, (3, 6)),
    ("6.7.02", "Cleaning supplies",                   "G7", "variable", 0.0020, (2, 4)),
    ("6.7.03", "Software and IT services",            "G7", "fixed",    0.0015, (1, 2)),
    ("6.7.04", "Accounting and legal",                "G7", "fixed",    0.0010, (1, 1)),
    ("6.7.05", "Head office services allocation",     "G7", "allocation", None, (1, 1)),
    ("6.8.01", "Card processing fees",                "G8", "variable", 0.0190, (1, 1)),
    ("6.8.02", "Bank fees",                           "G8", "variable", 0.0015, (1, 1)),
    ("6.8.03", "Local fees and licenses",             "G8", "annual",   0.0005, (1, 1)),
]
ANNUAL_MONTH = {"6.2.04": 3, "6.8.03": 2}  # insurance billed in March, licenses in February

# Vendors: each expense vendor has one default account (where its documents belong).
VENDOR_NAMES = {
    "6.1.01": ["Payroll - store staff"], "6.1.02": ["Payroll taxes and benefits"],
    "6.1.03": ["Payroll - overtime"], "6.1.04": ["Benefit Card Co", "Urban Transit Pass"],
    "6.1.05": ["Head office - staff pool"],
    "6.2.01": ["Landlord {store}"], "6.2.02": ["City Treasury"], "6.2.03": ["Mall and Plaza Admin"],
    "6.2.04": ["SafeGuard Insurance"],
    "6.3.01": ["Metro Power Utility"], "6.3.02": ["Regional Water Company"],
    "6.3.03": ["NetLink Telecom", "FiberOne"], "6.3.04": ["GasFlow Distribution"],
    "6.4.01": ["CoolTech Refrigeration", "Polar Service Co"],
    "6.4.02": ["BuildRight Maintenance", "FixIt Facilities"],
    "6.4.03": ["Equipment Masters", "ScaleCheck Repairs"],
    "6.5.01": ["FastRoute Logistics", "Green Freight", "Last Mile Couriers"],
    "6.5.02": ["Fuel Station Network"], "6.5.03": ["Fleet Care Garage"],
    "6.6.01": ["PrintPro Graphics", "Local Radio Media"], "6.6.02": ["Promo Events Agency"],
    "6.7.01": ["Office and Store Supply Co", "PackMart Supplies"],
    "6.7.02": ["CleanAll Distributors"],
    "6.7.03": ["RetailSoft Systems", "CloudDesk IT"], "6.7.04": ["Mendes and Partners Accounting"],
    "6.7.05": ["Head office - services pool"],
    "6.8.01": ["Card Acquirer"], "6.8.02": ["Commercial Bank"], "6.8.03": ["City Licensing Office"],
}


def build_accounts_and_vendors():
    coa = pd.DataFrame([(a[0], a[1], a[2], dict(GROUPS)[a[2]], a[3]) for a in ACCOUNTS],
                       columns=["account_id", "account_name", "group_id", "group_name",
                                "cost_behavior"])
    vrows, vmap, vid = [], {}, 1
    for acc, names in VENDOR_NAMES.items():
        for nm in names:
            if "{store}" in nm:
                for s in STORES:
                    vrows.append((f"V{vid:03d}", nm.format(store=s[1]), acc))
                    vmap.setdefault((acc, s[0]), []).append(f"V{vid:03d}")
                    vid += 1
            else:
                vrows.append((f"V{vid:03d}", nm, acc))
                vmap.setdefault(acc, []).append(f"V{vid:03d}")
                vid += 1
    vendors = pd.DataFrame(vrows, columns=["vendor_id", "vendor_name", "default_account_id"])
    return coa, vendors, vmap


# ---------------------------------------------------------------------------
# 7. Head-office allocation
# Rule: two monthly pools (staff and services) are split across the 8 stores by
# the store's share of that month's sales. The percentages must add up to 100%.
# ---------------------------------------------------------------------------
POOLS = [("POOL_STAFF", "Head office staff", "6.1.05", 1_050_000),
         ("POOL_SERV", "Head office services", "6.7.05", 350_000)]


# ---------------------------------------------------------------------------
# Planted errors (the close has to find every one of them)
# ---------------------------------------------------------------------------
# E1  Expense of one store posted to another store's cost center (3 cases).
#     The invoice says the right store (document_store_id); the cost center is wrong.
MISPOSTINGS = [
    # true store, posted to, month, account, amount, description
    ("S02", STORE_A, 5, "6.4.01", 182_400.00, "Compressor replacement - cold room"),
    ("S08", STORE_A, 9, "6.4.02", 126_900.00, "Facade painting and signage"),
    ("S05", "S01",   7, "6.4.03",  48_300.00, "Checkout scale bank overhaul"),
]
# E2  Wrong account: maintenance invoices posted as operating supplies (S03).
WRONG_ACCOUNT = [("S03", m, src, "6.7.01") for m, src in
                 [(2, "6.4.01"), (4, "6.4.02"), (6, "6.4.01"), (8, "6.4.03"), (10, "6.4.02")]]
# E3  Allocation with the wrong percentage in Store A for 4 months (Mar-Jun):
#     recorded share = correct share + 6.8 points; other stores unchanged, so the
#     recorded percentages add up to 106.8%.
ALLOC_ERROR = {"store": STORE_A, "months": [3, 4, 5, 6], "extra_pct": 0.068}
# E4  Duplicate postings (2 cases): same vendor, same document, same amount.
DUPLICATES = [(STORE_A, 3, "6.2.04"), ("S06", 7, "6.3.01")]
# E5  Real cost difference: Store A signed a newer lease. Its rent is 1.3 points
#     of sales above the network rule. This is not an error, it is a real cost.
RENT_PREMIUM = {"store": STORE_A, "extra_rate": 0.013}


def build_ledgers(sales: pd.DataFrame, vmap):
    """Returns (clean_entries, system_entries, allocations, planted_key)."""
    sales["month"] = sales["sales_date"].str[:7]
    m_sales = sales.groupby(["store_id", "month"])["sales_amount"].sum()
    annual_sales = sales.groupby("store_id")["sales_amount"].sum()

    entries, doc_seq = [], {}

    def next_doc(vendor):
        doc_seq[vendor] = doc_seq.get(vendor, 10_000) + int(rng.integers(1, 40))
        return f"{vendor}-{doc_seq[vendor]}"

    def add(store, month, acc, vendor, amount, desc, doc_store=None, day=None):
        day = day or int(rng.integers(1, 29))
        entries.append({
            "store_id": store, "document_store_id": doc_store or store,
            "competence_month": month_start(month).isoformat(),
            "posting_date": date(YEAR, month, day).isoformat(),
            "account_id": acc, "vendor_id": vendor, "document_number": next_doc(vendor),
            "description": desc, "amount": r2(amount)})

    acc_by_id = {a[0]: a for a in ACCOUNTS}
    for sid, _n, _c, _a, _o, _b in STORES:
        avg_month = annual_sales[sid] / 12
        for m in range(1, 13):
            ms = m_sales[(sid, f"{YEAR}-{m:02d}")]
            for acc, name, _g, kind, rate, (lo, hi) in ACCOUNTS:
                if kind == "allocation":
                    continue
                if kind == "annual":
                    if m != ANNUAL_MONTH[acc]:
                        continue
                    total = annual_sales[sid] * rate * rng.normal(1, 0.03)
                elif kind == "fixed":
                    r = rate
                    if acc == "6.2.01" and sid == RENT_PREMIUM["store"]:
                        r += RENT_PREMIUM["extra_rate"]
                    total = avg_month * r * (1.045 if (acc == "6.2.01" and m >= 7) else 1.0)
                    if acc == "6.2.01":
                        total = total / 1.0225  # keeps the yearly average on the rule
                    else:
                        total *= rng.normal(1, 0.02)
                else:
                    total = ms * rate * rng.normal(1, 0.06)
                n = int(rng.integers(lo, hi + 1))
                parts = rng.dirichlet(np.ones(n) * 3) * total
                vendors = vmap.get((acc, sid)) or vmap[acc]
                for p in parts:
                    v = vendors[int(rng.integers(0, len(vendors)))]
                    add(sid, m, acc, v, p, f"{name} - {YEAR}-{m:02d}")

    # One-off jobs that belong to the true store (later misposted in the system).
    for true_store, _posted, m, acc, amount, desc in MISPOSTINGS:
        add(true_store, m, acc, vmap[acc][0], amount, desc)

    clean = pd.DataFrame(entries)

    # Allocations (correct version) -------------------------------------------
    alloc_rows, alloc_clean_entries, alloc_sys_entries = [], [], []
    for m in range(1, 13):
        key = f"{YEAR}-{m:02d}"
        basis = {s[0]: m_sales[(s[0], key)] for s in STORES}
        tot = sum(basis.values())
        for pool_id, pool_name, acc, pool_amt in POOLS:
            pool_amt_m = pool_amt * (1 + 0.003 * (m - 1))
            for sid in basis:
                correct = basis[sid] / tot
                recorded = correct
                if sid == ALLOC_ERROR["store"] and m in ALLOC_ERROR["months"]:
                    recorded = correct + ALLOC_ERROR["extra_pct"]
                alloc_rows.append({
                    "allocation_month": month_start(m).isoformat(), "pool_id": pool_id,
                    "pool_name": pool_name, "account_id": acc, "store_id": sid,
                    "pool_amount": r2(pool_amt_m), "basis_sales": r2(basis[sid]),
                    "allocation_pct": round(recorded, 6),
                    "allocated_amount": r2(pool_amt_m * recorded)})
                base = {"store_id": sid, "document_store_id": sid,
                        "competence_month": month_start(m).isoformat(),
                        "posting_date": date(YEAR, m, calendar.monthrange(YEAR, m)[1]).isoformat(),
                        "account_id": acc, "vendor_id": vmap[acc][0],
                        "document_number": f"ALLOC-{pool_id}-{key}-{sid}",
                        "description": f"{pool_name} allocation - {key}"}
                alloc_clean_entries.append({**base, "amount": r2(pool_amt_m * correct)})
                alloc_sys_entries.append({**base, "amount": r2(pool_amt_m * recorded)})
    allocations = pd.DataFrame(alloc_rows)
    clean = pd.concat([clean, pd.DataFrame(alloc_clean_entries)], ignore_index=True)

    # System ledger = clean ledger + planted errors ------------------------------
    system = pd.concat([pd.DataFrame(entries), pd.DataFrame(alloc_sys_entries)],
                       ignore_index=True)
    key_rows = []

    for true_store, posted, m, acc, amount, desc in MISPOSTINGS:
        idx = system.index[(system.description == desc)][0]
        system.loc[idx, "store_id"] = posted  # cost center wrong, invoice keeps true store
        key_rows.append(("E1 misposted cost center", system.loc[idx, "document_number"],
                         posted, true_store, m, amount))

    for sid, m, src_acc, wrong_acc in WRONG_ACCOUNT:
        cand = system.index[(system.store_id == sid) & (system.account_id == src_acc)
                            & (system.competence_month == month_start(m).isoformat())]
        idx = max(cand, key=lambda i: system.loc[i, "amount"])
        system.loc[idx, "account_id"] = wrong_acc
        key_rows.append(("E2 wrong account", system.loc[idx, "document_number"], sid,
                         f"{src_acc} -> {wrong_acc}", m, system.loc[idx, "amount"]))

    for m in ALLOC_ERROR["months"]:
        a = allocations[(allocations.store_id == ALLOC_ERROR["store"])
                        & (allocations.allocation_month == month_start(m).isoformat())]
        extra = float((a.pool_amount * ALLOC_ERROR["extra_pct"]).round(2).sum())
        key_rows.append(("E3 allocation percentage", "ALLOC-" + month_start(m).isoformat()[:7],
                         ALLOC_ERROR["store"], "+6.8 pts on both pools", m, r2(extra)))

    dup_rows = []
    for sid, m, acc in DUPLICATES:
        cand = system[(system.store_id == sid) & (system.account_id == acc)
                      & (system.competence_month == month_start(m).isoformat())]
        row = cand.sort_values("amount").iloc[-1].copy()
        row["posting_date"] = (date.fromisoformat(row["posting_date"]) + timedelta(days=3)).isoformat() \
            if date.fromisoformat(row["posting_date"]).day <= 25 else row["posting_date"]
        dup_rows.append(row)
        key_rows.append(("E4 duplicate posting", row["document_number"], sid, acc, m, row["amount"]))
    system = pd.concat([system, pd.DataFrame(dup_rows)], ignore_index=True)

    # Stable ids: sort by date and assign entry ids
    def finalize(df):
        df = df.sort_values(["posting_date", "store_id", "account_id", "document_number"],
                            kind="mergesort").reset_index(drop=True)
        df.insert(0, "entry_id", [f"E{i:06d}" for i in range(1, len(df) + 1)])
        return df

    key = pd.DataFrame(key_rows, columns=["error_type", "reference", "store_id", "detail",
                                          "month", "amount"])
    return finalize(clean), finalize(system), allocations, key


# ---------------------------------------------------------------------------
# 8. Official close (what accounting closed)
# Rule: built from the CLEAN ledger: right store, right account, right
# allocation, no duplicates. Revenue and cost of goods sold come from sales.
# One row per store, month and P&L line.
# ---------------------------------------------------------------------------
def build_official(sales: pd.DataFrame, clean: pd.DataFrame, coa: pd.DataFrame) -> pd.DataFrame:
    s = sales.copy()
    s["close_month"] = s["sales_date"].str[:7] + "-01"
    rev = s.groupby(["store_id", "close_month"])[["sales_amount", "cost_amount"]].sum().reset_index()
    rows = []
    for _, r in rev.iterrows():
        rows.append((r.store_id, r.close_month, "REV", "Revenue", r2(r.sales_amount)))
        rows.append((r.store_id, r.close_month, "COGS", "Cost of goods sold", r2(r.cost_amount)))
    e = clean.merge(coa[["account_id", "group_id", "group_name"]], on="account_id")
    g = e.groupby(["store_id", "competence_month", "group_id", "group_name"])["amount"].sum().reset_index()
    for _, r in g.iterrows():
        rows.append((r.store_id, r.competence_month, r.group_id, r.group_name, r2(r.amount)))
    out = pd.DataFrame(rows, columns=["store_id", "close_month", "line_id", "line_name", "amount"])
    return out.sort_values(["close_month", "store_id", "line_id"]).reset_index(drop=True)


def main(out_dir: Path, key_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    key_dir.mkdir(parents=True, exist_ok=True)

    stores = pd.DataFrame([s[:5] for s in STORES],
                          columns=["store_id", "store_name", "city", "sales_area_m2", "opening_date"])
    stores["opening_date"] = stores["opening_date"].astype(str)
    departments = pd.DataFrame([(d[0], d[1], d[2]) for d in DEPARTMENTS],
                               columns=["department_id", "department_name", "has_sales"])
    products = build_products()
    sales = build_sales()
    coa, vendors, vmap = build_accounts_and_vendors()
    clean, system, allocations, key = build_ledgers(sales, vmap)
    official = build_official(sales, clean, coa)

    # Month calendar: lets the SQL scripts group dates by month with a plain
    # BETWEEN join, which runs the same way on SQL Server and PostgreSQL.
    months = pd.DataFrame([(month_start(m).isoformat(),
                            date(YEAR, m, calendar.monthrange(YEAR, m)[1]).isoformat(),
                            f"{YEAR}-{m:02d}") for m in range(1, 13)],
                          columns=["month_start", "month_end", "month_label"])

    files = {
        "calendar_months": months, "stores": stores, "departments": departments, "products": products,
        "sales_daily": sales.drop(columns=["month"]), "chart_of_accounts": coa,
        "expense_vendors": vendors, "expenses": system, "allocations": allocations,
        "official_close": official,
    }
    for name, df in files.items():
        df.to_csv(out_dir / f"{name}.csv", index=False, encoding="utf-8")
        print(f"{name:20s} {len(df):>8,d} rows")
    key.to_csv(key_dir / "planted_errors_key.csv", index=False)
    print(f"{'planted_errors_key':20s} {len(key):>8,d} rows (validation only)")


if __name__ == "__main__":
    here = Path(__file__).resolve().parent.parent
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(here / "data"))
    ap.add_argument("--key", default=str(here / "validation"))
    a = ap.parse_args()
    main(Path(a.out), Path(a.key))
