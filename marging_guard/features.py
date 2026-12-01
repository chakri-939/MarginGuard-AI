import numpy as np
import pandas as pd

def build_customer_features(customers, transactions):
    required={"customer_id","avg_basket_value","purchase_frequency","days_since_last_purchase","avg_monthly_spending","preferred_category","discount_sensitivity","historical_purchase_frequency"}
    if not required.issubset(customers.columns): raise ValueError(f"Customer data missing columns: {sorted(required-set(customers.columns))}")
    tx=transactions.groupby("customer_id").agg(tx_count=("transaction_id","count"),observed_revenue=("revenue","sum"),observed_margin=("gross_margin","sum")).reset_index()
    out=customers.merge(tx,on="customer_id",how="left").fillna({"tx_count":0,"observed_revenue":0,"observed_margin":0})
    return out

def assign_segments(df):
    x=df.copy()
    rec=x.days_since_last_purchase
    propensity=.30*np.log1p(x.purchase_frequency)+.25*(1-rec.clip(0,180)/180)+.2*(x.avg_monthly_spending/x.avg_monthly_spending.quantile(.95)).clip(0,1)+.15*(1-x.discount_sensitivity)
    responsiveness=.62*x.discount_sensitivity+.20*(1/(1+x.purchase_frequency))+.18*(rec/180).clip(0,1)
    x["heuristic_propensity"]=propensity.clip(0,1)
    x["heuristic_responsiveness"]=responsiveness.clip(0,1)
    # Mutually exclusive, interpretable segment rules.
    x["segment"]=np.select(
        [ (rec>=55)&(x.purchase_frequency<3), (x.discount_sensitivity>=.68), (propensity>=.62)&(responsiveness<.43)],
        ["At-risk shoppers","Price-sensitive shoppers","Natural buyers"],
        default="Potentially persuadable shoppers")
    return x
