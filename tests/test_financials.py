import pandas as pd
from marging_guard.simulator import simulate_campaign

def sample():
    return pd.DataFrame({
      "customer_id":[1,2],"preferred_category":["Dairy","Dairy"],"segment":["Natural buyers","Potentially persuadable shoppers"],
      "purchase_propensity":[.8,.4],"promotion_responsiveness":[.03,.25]
    })

def test_financial_identity_and_discount_cost():
    tx=pd.DataFrame({"product_category":["Dairy"],"revenue":[10.0],"quantity":[2],"product_cost":[6.0]})
    r=simulate_campaign(sample(),tx,"Dairy",10,7)
    for v in r.values():
        assert abs(v["gross_profit"]-(v["revenue"]-v["cogs"]))<1e-8
        assert v["discount_cost"]>=0
    assert r["no_promotion"]["discount_cost"]==0
    assert r["targeted_promotion"]["incremental_gross_profit"] == r["targeted_promotion"]["gross_profit"]-r["no_promotion"]["gross_profit"]

def test_invalid_discount_rejected():
    tx=pd.DataFrame({"product_category":["Dairy"],"revenue":[10.0],"quantity":[2],"product_cost":[6.0]})
    try: simulate_campaign(sample(),tx,"Dairy",75,7)
    except ValueError: return
    assert False, "Expected ValueError"
