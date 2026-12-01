import numpy as np
import pandas as pd

def _validate(discount, duration):
    if not 0 <= discount <= 60: raise ValueError("Discount must be between 0 and 60%.")
    if not 1 <= duration <= 90: raise ValueError("Duration must be between 1 and 90 days.")

def simulate_campaign(scored, transactions, category, discount, duration, target_segment="All customers"):
    _validate(discount,duration)
    hist=transactions[transactions.product_category==category]
    if hist.empty: raise ValueError("No transaction history for selected category.")
    avg_price=(hist.revenue/hist.quantity).median()
    avg_cost=(hist.product_cost/hist.quantity).median()
    margin_rate=max(0,(avg_price-avg_cost)/avg_price)
    # Convert annual-ish frequency to campaign horizon probability, then apply category affinity.
    affinity=np.where(scored.preferred_category.eq(category),1.0,.22)
    base=np.clip(scored.purchase_propensity*(duration/30)*affinity,0,0.95)
    responsive=np.clip(scored.promotion_responsiveness,0,.35)
    selected=np.ones(len(scored),dtype=bool) if target_segment=="All customers" else scored.segment.eq(target_segment).to_numpy()
    lift=np.minimum(.35,responsive*(discount/20))
    def calc(mask, offer):
        prob=np.clip(base[mask]+(lift[mask] if offer else 0),0,1)
        purchases=float(prob.sum())
        units=purchases*1.35
        gross_sales=units*avg_price
        disc=gross_sales*(discount/100) if offer else 0
        revenue=gross_sales-disc
        cogs=units*avg_cost
        gp=revenue-cogs
        return {"purchases":purchases,"revenue":revenue,"discount_cost":disc,"cogs":cogs,"gross_profit":gp,"incremental_gross_profit":0.0}
    blanket=calc(np.ones(len(scored),dtype=bool),True)
    targeted=calc(selected,True)
    baseline=calc(np.ones(len(scored),dtype=bool),False)
    for v in [blanket,targeted]: v["incremental_gross_profit"]=v["gross_profit"]-baseline["gross_profit"]
    return {"blanket_discount":blanket,"targeted_promotion":targeted,"no_promotion":baseline}

def optimize_discount(scored, transactions):
    best=None
    for seg in scored.segment.unique():
        for d in [5,10,15,20,25,30]:
            res=simulate_campaign(scored,transactions,scored.preferred_category.mode().iloc[0],d,7,seg)
            inc=res["targeted_promotion"]["incremental_gross_profit"]
            if best is None or inc>best["incremental_gp"]:
                best={"segment":seg,"discount":d,"incremental_gp":inc}
    best["explanation"]=f"Prioritize {best['segment'].lower()} with a {best['discount']}% test offer. This segment/discount combination produces the highest modeled incremental gross profit in the demo grid; it is a hypothesis to validate with a randomized holdout."
    return best

def build_recommendations(scored, opt):
    x=scored.copy()
    x["action"]=np.where((x.purchase_propensity>.72)&(x.promotion_responsiveness<.12),"Exclude from discount",np.where(x.segment.eq(opt["segment"]),"Target with test offer","Hold out / monitor"))
    x["suggested_discount_pct"]=np.where(x.action.eq("Target with test offer"),opt["discount"],0)
    x["explanation"]=x.apply(lambda r: r.recommendation_reason if r.action!="Target with test offer" else f"{r.recommendation_reason} Suggested test offer: {opt['discount']}%.",axis=1)
    return x[["customer_id","segment","action","suggested_discount_pct","purchase_propensity","promotion_responsiveness","recommendation_score","explanation"]].sort_values("recommendation_score",ascending=False)
