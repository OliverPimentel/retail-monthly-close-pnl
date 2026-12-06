"""
Checks that the generated data behaves as designed, without a database.

1. Every planted error in planted_errors_key.csv is found by the same rules the
   SQL scripts use (and nothing else is flagged).
2. Revenue and cost of goods sold match the official close in every store-month.
3. After removing the errors, the system ledger matches the official close.

Run from the repository root:  python validation/check_data.py
"""
from pathlib import Path
import sys

import pandas as pd

root = Path(__file__).resolve().parent.parent
d = {p.stem: pd.read_csv(p) for p in (root / "data").glob("*.csv")}
key = pd.read_csv(root / "validation" / "planted_errors_key.csv")
e, v, al, off, s = d["expenses"], d["expense_vendors"], d["allocations"], d["official_close"], d["sales_daily"]
ok = True


def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name)
    ok &= bool(cond)


# E1 wrong cost center
f1 = set(e.loc[e.store_id != e.document_store_id, "document_number"])
check("E1 wrong cost center: 3 found, all planted", f1 == set(key.loc[key.error_type.str.startswith("E1"), "reference"]))

# E2 wrong account
m = e.merge(v, on="vendor_id")
f2 = set(m.loc[m.account_id != m.default_account_id, "document_number"])
check("E2 wrong account: 5 found, all planted", f2 == set(key.loc[key.error_type.str.startswith("E2"), "reference"]))

# E3 allocation
al["total_basis"] = al.groupby(["allocation_month", "pool_id"]).basis_sales.transform("sum")
bad = al[(al.allocation_pct - al.basis_sales / al.total_basis).abs() > 0.0001]
excess = (bad.allocated_amount - (bad.pool_amount * bad.basis_sales / bad.total_basis).round(2)).sum()
check("E3 allocation: 8 rows (4 months x 2 pools) in S04",
      len(bad) == 8 and set(bad.store_id) == {"S04"})
check("E3 allocation excess matches key",
      abs(excess - key.loc[key.error_type.str.startswith("E3"), "amount"].sum()) < 1)

# E4 duplicates
g = e.groupby(["vendor_id", "document_number", "amount"]).size()
f4 = set(g[g > 1].index.get_level_values("document_number"))
check("E4 duplicates: 2 found, all planted", f4 == set(key.loc[key.error_type.str.startswith("E4"), "reference"]))

# Revenue and COGS vs official
s["close_month"] = s.sales_date.str[:7] + "-01"
sm = s.groupby(["store_id", "close_month"])[["sales_amount", "cost_amount"]].sum().round(2)
o = off.pivot_table(index=["store_id", "close_month"], columns="line_id", values="amount")
check("Revenue matches official in all 96 store-months", (sm.sales_amount - o.REV).abs().max() < 0.01)
check("COGS matches official in all 96 store-months", (sm.cost_amount - o.COGS).abs().max() < 0.01)

# Corrected ledger equals official expense total by store
fixed = e.copy()
fixed.loc[fixed.store_id != fixed.document_store_id, "store_id"] = fixed.document_store_id
fixed = fixed.drop_duplicates(subset=["vendor_id", "document_number", "amount"])
tot = fixed.groupby("store_id").amount.sum() - bad.assign(x=bad.allocated_amount - (bad.pool_amount * bad.basis_sales / bad.total_basis).round(2)).groupby("store_id").x.sum().reindex(fixed.store_id.unique(), fill_value=0)
off_tot = off[off.line_id.str.startswith("G")].groupby("store_id").amount.sum()
check("Corrected ledger equals official expenses in every store", (tot - off_tot).abs().max() < 1)

print("\nALL CHECKS PASSED" if ok else "\nSOME CHECKS FAILED")
sys.exit(0 if ok else 1)
