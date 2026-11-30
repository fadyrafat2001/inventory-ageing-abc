# Inventory ageing and ABC

> Synthetic case study. The data is fictional and was generated for this project. Analysis in Python (pandas); a Power BI draft is also included but not tested (see "Power BI status").

## Business question
Where is stock value concentrated, and which older stock should be reviewed first?

## Key findings
- **Stock value:** EGP 145,700 across 24 SKUs at 30 Sep 2026. **EGP 77,644 (53.3%) is older than 180 days.** Value-weighted age is 192 days.
- **Class A holds the money:** 11 SKUs, EGP 114,362 (78.5% of stock value). Of that, EGP 62,240 is older than 180 days.
- **Four SKUs make up 73% of the aged value:** SKU-013 (Resin, 299 days, EGP 20,244), SKU-012 (Packaging, 276 days, 15,904), SKU-011 (Filler, 253 days, 12,006) and SKU-010 (Resin, 230 days, 8,550). All four are class A.
- **Resin has the highest aged share** (63.0% of its value), then Packaging (54.1%) and Filler (41.8%).
- The oldest lots are small: SKU-018 (414 days) and SKU-017 (391 days) together are EGP 9,298.

![ageing and abc](images/ageing_and_abc.svg)
![review list](images/review_list.svg)

## Method
ABC uses annual usage value, sorted high to low (SKU ascending on ties). A item while the cumulative share before it is under 80%, B under 95%, otherwise C. `analysis.py` recomputes the classes and compares them with the labels in the file. Age is days since the lot was received, not days since last sale.

## Validation
`analysis.py` asserts 24 unique SKUs, stock value = quantity x cost, usage value = usage quantity x cost, stock value 145,700, aged value 77,644 and ABC counts of 11 / 6 / 7. The recomputed ABC labels match the file on all 24 SKUs. The checks pass.

## What I would check next
1. Review the four class A lots above first: they are most of the aged value.
2. Check usage on those SKUs: is stock this old still needed?
3. Confirm lot dates for the two oldest, low-value SKUs.

## Limits
Single snapshot with no movement history, so no turnover or write-down conclusion. Ageing is a review prompt, not an impairment. Lot age is a synthetic field.

## Files
`Synthetic_Inputs.xlsx`, `analysis.py`, `Queries.pq`, `Measures.dax`, build guide, `.pbix` draft.

## Run it
```
pip install -r requirements.txt
python analysis.py
```
Reads `Synthetic_Inputs.xlsx`, runs the checks, prints the tables, and writes the CSV summaries and the charts in `images/`.

## Power BI status
A generated `.pbix` draft is included. It has not been opened or tested in Power BI Desktop, and the M and DAX in `Queries.pq` and `Measures.dax` have not been run there. Relationships, refresh, visuals and slicers still need native testing. Every number in this README comes from `analysis.py` (pandas), not from Power BI.

---
Synthetic data, prepared with assistant support. Not prior independent work and not a real company engagement. No employer or customer data is included.
