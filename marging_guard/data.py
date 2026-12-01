import numpy as np
import pandas as pd

CATEGORIES = ["Fresh Produce","Dairy","Bakery","Meat & Seafood","Pantry","Beverages","Frozen"]

def generate_demo_data(n_customers=10000, n_transactions=85000, seed=42):
    if n_customers < 100 or n_transactions < n_customers:
        raise ValueError("Generate at least 100 customers and at least one transaction per customer.")
    rng=np.random.default_rng(seed)
    ids=np.arange(1,n_customers+1)
    pref=rng.choice(CATEGORIES,n_customers,p=[.18,.15,.12,.12,.19,.13,.11])
    sensitivity=np.clip(rng.beta(2.2,2.4,n_customers),0,1)
    freq=np.clip(rng.gamma(2.3,1.8,n_customers),.2,18)
    basket=np.clip(rng.lognormal(3.35,.48,n_customers),8,260)
    recency=np.clip(rng.exponential(22,n_customers),0,180).astype(int)
    monthly=basket*freq
    customers=pd.DataFrame({"customer_id":ids,"avg_basket_value":basket.round(2),"purchase_frequency":freq.round(2),"days_since_last_purchase":recency,"avg_monthly_spending":monthly.round(2),"preferred_category":pref,"discount_sensitivity":sensitivity.round(3),"historical_purchase_frequency":np.clip(freq*rng.normal(1,.12,n_customers),.1,25).round(2)})
    # Treatment/control is randomized within synthetic eligibility; response lift is known by sensitivity.
    assignment=rng.choice(["treatment","control"],n_customers)
    latent=np.clip(.08+.025*freq+.0015*(180-recency)+.13*(1-sensitivity),.03,.82)
    response_lift=np.clip(.015+.16*sensitivity+.025*(freq<2),.005,.22)
    experiments=pd.DataFrame({"customer_id":ids,"experiment_group":assignment,"synthetic_baseline_probability":latent.round(5),"synthetic_true_treatment_effect":response_lift.round(5)})
    cust_map=customers.set_index("customer_id")
    dates=pd.Timestamp("2026-11-30")-pd.to_timedelta(rng.integers(0,365,n_transactions),unit="D")
    tx_ids=np.arange(1,n_transactions+1)
    cid=rng.choice(ids,n_transactions)
    cats=np.array([cust_map.loc[x,"preferred_category"] if rng.random()<.58 else rng.choice(CATEGORIES) for x in cid])
    quantity=rng.integers(1,5,n_transactions)
    prices={"Fresh Produce":3.8,"Dairy":2.7,"Bakery":3.2,"Meat & Seafood":8.5,"Pantry":4.1,"Beverages":2.5,"Frozen":4.8}
    costs={"Fresh Produce":2.05,"Dairy":1.65,"Bakery":1.55,"Meat & Seafood":5.7,"Pantry":2.45,"Beverages":1.25,"Frozen":2.9}
    revenue=np.array([prices[x] for x in cats])*quantity*rng.lognormal(0,.18,n_transactions)
    cost=np.array([costs[x] for x in cats])*quantity*rng.lognormal(0,.08,n_transactions)
    transactions=pd.DataFrame({"transaction_id":tx_ids,"customer_id":cid,"product_category":cats,"purchase_date":dates,"quantity":quantity,"revenue":revenue.round(2),"product_cost":cost.round(2)})
    transactions["gross_margin"]=(transactions.revenue-transactions.product_cost).round(2)
    return customers,transactions,experiments

def load_demo_data():
    return generate_demo_data()
