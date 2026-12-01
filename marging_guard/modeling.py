import numpy as np
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor

def fit_customer_models(features, seed=42):
    x=features[["avg_basket_value","purchase_frequency","days_since_last_purchase","avg_monthly_spending","discount_sensitivity","historical_purchase_frequency"]].fillna(0)
    # Synthetic outcome labels are explicitly proxy labels; no causal claim.
    p=np.clip(.08+.035*features.purchase_frequency-.0012*features.days_since_last_purchase+.12*(1-features.discount_sensitivity),.02,.95)
    y=(np.random.default_rng(seed).random(len(x))<p).astype(int)
    model=RandomForestClassifier(n_estimators=100,max_depth=7,min_samples_leaf=12,random_state=seed,n_jobs=-1,class_weight="balanced")
    model.fit(x,y)
    # Responsiveness proxy trained on sensitivity-derived synthetic labels.
    effect=np.clip(.02+.19*features.discount_sensitivity+.025*(features.purchase_frequency<2),0,.3)
    ym=effect+np.random.default_rng(seed+1).normal(0,.012,len(x))
    uplift_proxy=RandomForestRegressor(n_estimators=90,max_depth=6,min_samples_leaf=15,random_state=seed,n_jobs=-1)
    uplift_proxy.fit(x,ym)
    return model,uplift_proxy

def score_customers(features, models):
    x=features.copy()
    cols=["avg_basket_value","purchase_frequency","days_since_last_purchase","avg_monthly_spending","discount_sensitivity","historical_purchase_frequency"]
    x["purchase_propensity"]=models[0].predict_proba(x[cols].fillna(0))[:,1]
    x["promotion_responsiveness"]=np.clip(models[1].predict(x[cols].fillna(0)),0,0.35)
    x["recommendation_score"]=(x.purchase_propensity*x.promotion_responsiveness*(x.avg_basket_value/ x.avg_basket_value.median()).clip(.4,2)).round(4)
    x["recommendation_reason"]=x.apply(lambda r: reason(r),axis=1)
    return x

def reason(r):
    if r.purchase_propensity>.72 and r.promotion_responsiveness<.12: return "Likely to buy anyway; avoid subsidizing natural demand."
    if r.days_since_last_purchase>55: return "Lapsed customer; test a modest win-back incentive."
    if r.discount_sensitivity>.65: return "High discount sensitivity; likely to respond to a controlled offer."
    return "Moderate propensity and response; prioritize only if category margin supports it."
