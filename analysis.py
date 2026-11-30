"""Stock value, ageing and ABC classes for the 30 Sep 2026 snapshot, from Synthetic_Inputs.xlsx."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["svg.fonttype"] = "none"
matplotlib.rcParams["svg.hashsalt"] = "fixed"
import matplotlib.pyplot as plt

ROOT = Path(__file__).parent
SRC = ROOT / "Synthetic_Inputs.xlsx"
IMG = ROOT / "images"
IMG.mkdir(exist_ok=True)
BLUE, ORANGE, GREY = "#1f4e79", "#e08a1e", "#9aa5b1"


def clean(ax, title, ylabel=""):
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
    ax.set_ylabel(ylabel)
    ax.spines[["top", "right"]].set_visible(False)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(IMG / name, format="svg")
    plt.close(fig)


f = pd.read_excel(SRC, sheet_name="FactStock")
assert len(f) == 24 and f.SKU.is_unique
assert (f.OnHand_Qty * f.UnitCost_EGP == f.Stock_Value_EGP).all()
assert (f.Annual_Usage_Qty * f.UnitCost_EGP == f.Annual_Usage_Value_EGP).all()
assert f.Stock_Value_EGP.sum() == 145700
old = f[f.Age_Days > 180]
assert old.Stock_Value_EGP.sum() == 77644

# Recompute ABC with the documented rule: sort by annual usage value desc (SKU asc on ties);
# A while cumulative share BEFORE the item is under 80%, B under 95%, else C.
s = f.sort_values(["Annual_Usage_Value_EGP", "SKU"], ascending=[False, True]).copy()
share = s.Annual_Usage_Value_EGP.cumsum() / s.Annual_Usage_Value_EGP.sum()
before = share - s.Annual_Usage_Value_EGP / s.Annual_Usage_Value_EGP.sum()
s["ABC_Recomputed"] = ["A" if v < 0.80 else "B" if v < 0.95 else "C" for v in before]
mism = (s.ABC_Recomputed != s.ABC_Class).sum()
print("ABC labels differing from the file:", mism)
assert s.ABC_Recomputed.value_counts().to_dict() == {"A": 11, "B": 6, "C": 7}

tot = f.Stock_Value_EGP.sum()
print(f"Stock value {tot:,.0f} | over 180 days {old.Stock_Value_EGP.sum():,.0f} ({old.Stock_Value_EGP.sum()/tot:.1%})")
print("Weighted age (days):", round((f.Age_Days * f.Stock_Value_EGP).sum() / tot, 1))
bins = pd.cut(f.Age_Days, [-1, 90, 180, 270, 10**6], labels=["0-90", "91-180", "181-270", ">270"])
ab = f.groupby(bins, observed=False).Stock_Value_EGP.sum()
print("\nStock value by age band\n", ab.to_string())
cls = f.groupby("ABC_Class").agg(SKUs=("SKU", "count"), Stock_Value=("Stock_Value_EGP", "sum"), Usage_Value=("Annual_Usage_Value_EGP", "sum"))
cls["Aged_Over_180_Value"] = old.groupby("ABC_Class").Stock_Value_EGP.sum()
cls = cls.fillna(0)
print("\n", cls.to_string())
cat = f.groupby("Category").agg(Stock_Value=("Stock_Value_EGP", "sum"))
cat["Aged_Over_180_Value"] = old.groupby("Category").Stock_Value_EGP.sum()
cat = cat.fillna(0); cat["Aged_Share"] = cat.Aged_Over_180_Value / cat.Stock_Value
print("\n", cat.round(3).to_string())
review = old.sort_values("Stock_Value_EGP", ascending=False)[["SKU", "Category", "Warehouse", "Age_Days", "Stock_Value_EGP", "ABC_Class"]]
print("\nReview list (older than 180 days, largest value first)\n", review.to_string(index=False))
review.to_csv(ROOT / "review_list_over_180_days.csv", index=False); cls.to_csv(ROOT / "summary_by_abc.csv"); cat.to_csv(ROOT / "summary_by_category.csv")

fig, ax = plt.subplots(1, 2, figsize=(10, 4))
ax[0].bar(ab.index.astype(str), ab.values, color=[GREY, GREY, ORANGE, ORANGE])
for i, v in enumerate(ab.values):
    ax[0].text(i, v, f"{v:,.0f}", ha="center", va="bottom", fontsize=9)
clean(ax[0], "Stock value by age band (EGP, days)")
x = cls.index
ax[1].bar(x, cls.Stock_Value - cls.Aged_Over_180_Value, color=BLUE, label="180 days or less")
ax[1].bar(x, cls.Aged_Over_180_Value, bottom=cls.Stock_Value - cls.Aged_Over_180_Value, color=ORANGE, label="Over 180 days")
ax[1].legend(frameon=False); clean(ax[1], "Stock value by ABC class (EGP)")
save(fig, "ageing_and_abc.svg")

fig, ax = plt.subplots(figsize=(8, 4.4))
top = review.head(10)[::-1]
ax.barh(top.SKU + " (" + top.Category + ", " + top.Age_Days.astype(str) + " d)", top.Stock_Value_EGP, color=ORANGE)
clean(ax, "Review list: largest stock value older than 180 days (EGP)")
save(fig, "review_list.svg")
print("\nAll checks passed.")
