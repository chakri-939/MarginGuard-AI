import streamlit as st
import pandas as pd
import plotly.express as px
from marging_guard.data import load_demo_data, generate_demo_data
from marging_guard.features import build_customer_features, assign_segments
from marging_guard.modeling import fit_customer_models, score_customers
from marging_guard.simulator import simulate_campaign, optimize_discount, build_recommendations

st.set_page_config(page_title="MarginGuard AI", page_icon="◈", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.block-container {padding-top:1.6rem; max-width:1450px;}
h1,h2,h3 {font-family:'Manrope',sans-serif; letter-spacing:-.03em;}
div[data-testid="stMetric"] {background:#111f2d; border:1px solid #26394b; padding:16px 18px; border-radius:14px;}
div[data-testid="stMetricLabel"] {color:#9fb0bf;}
div[data-testid="stMetricValue"] {color:#f4f7fa;}
section[data-testid="stSidebar"] {background:#101b27;}
.small-muted {color:#94a8b8;font-size:0.88rem;}
.hero {padding:22px 24px;border-radius:18px;background:linear-gradient(115deg,#142c3d,#173b3b);border:1px solid #2a4c55;margin-bottom:18px;}
.pill {display:inline-block;padding:4px 10px;border-radius:99px;background:#1e463f;color:#8ce0bc;font-size:12px;font-weight:700;}
</style>
""", unsafe_allow_html=True)

@st.cache_data(show_spinner=False)
def cached_demo():
    return generate_demo_data()

customers_demo, transactions_demo, experiments_demo = cached_demo()
st.sidebar.markdown("## ◈ MarginGuard AI")
st.sidebar.caption("Promotion profitability intelligence")
source = st.sidebar.radio("Data source", ["Synthetic demo data", "Upload CSVs"])
if source == "Upload CSVs":
    cu = st.sidebar.file_uploader("Customers CSV", type="csv")
    tr = st.sidebar.file_uploader("Transactions CSV", type="csv")
    if cu and tr:
        customers, transactions = pd.read_csv(cu), pd.read_csv(tr)
        required_c = {"customer_id","avg_basket_value","purchase_frequency","days_since_last_purchase","avg_monthly_spending","preferred_category","discount_sensitivity","historical_purchase_frequency"}
        required_t = {"transaction_id","customer_id","product_category","purchase_date","quantity","revenue","product_cost","gross_margin"}
        if not required_c.issubset(customers.columns) or not required_t.issubset(transactions.columns):
            st.error("CSV schema mismatch. See README for required columns."); st.stop()
    else:
        st.info("Upload both compatible CSV files. Demo data remains active until then.")
        customers, transactions = customers_demo, transactions_demo
else:
    customers, transactions = customers_demo, transactions_demo

features = build_customer_features(customers, transactions)
features = assign_segments(features)
models = fit_customer_models(features)
scored = score_customers(features, models)
categories = sorted(transactions.product_category.dropna().unique())
segments = ["All customers"] + sorted(scored.segment.unique().tolist())

st.sidebar.divider()
page = st.sidebar.radio("Workspace", ["Executive Overview","Customer Intelligence","Promotion Simulator","Recommendations"])
st.sidebar.markdown("---")
st.sidebar.markdown('<span class="pill">SIMULATED ENVIRONMENT</span>', unsafe_allow_html=True)
st.sidebar.caption("All demo records and forward-looking financial estimates are synthetic. Not a causal forecast.")

def money(x): return f"€{x:,.0f}"
def metric_row(items):
    cols = st.columns(len(items))
    for c,(label,value,delta) in zip(cols,items):
        c.metric(label,value,delta)

st.markdown('<div class="hero"><span class="pill">RETAIL DECISION INTELLIGENCE</span><h1 style="margin:10px 0 4px;color:#f5f8fb">MarginGuard AI</h1><div style="color:#b5c8d3">Protect margin. Reward the right customers. Measure the trade-off.</div></div>', unsafe_allow_html=True)

if page == "Executive Overview":
    st.subheader("Executive overview")
    st.caption("Historical synthetic trading snapshot. Values are generated for product demonstration.")
    metric_row([
        ("Customers",f"{len(customers):,}","synthetic records"),
        ("Revenue",money(transactions.revenue.sum()),"historical"),
        ("Gross profit",money(transactions.gross_margin.sum()),"historical"),
        ("Transactions",f"{len(transactions):,}","historical")
    ])
    left,right=st.columns([1.1,1])
    with left:
        seg=features.segment.value_counts().rename_axis("Segment").reset_index(name="Customers")
        fig=px.bar(seg,x="Segment",y="Customers",color="Segment",template="plotly_dark",title="Customer portfolio")
        fig.update_layout(showlegend=False,margin=dict(l=10,r=10,t=50,b=10),paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig,use_container_width=True)
    with right:
        cat=transactions.groupby("product_category",as_index=False).agg(revenue=("revenue","sum"),profit=("gross_margin","sum"))
        fig=px.pie(cat,names="product_category",values="revenue",hole=.58,template="plotly_dark",title="Revenue mix by category")
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",margin=dict(l=10,r=10,t=50,b=10))
        st.plotly_chart(fig,use_container_width=True)
    st.subheader("Portfolio signals")
    st.dataframe(features.groupby("segment").agg(customers=("customer_id","count"),avg_basket=("avg_basket_value","mean"),avg_monthly_spend=("avg_monthly_spending","mean"),avg_recency=("days_since_last_purchase","mean")).round(1),use_container_width=True)

elif page == "Customer Intelligence":
    st.subheader("Customer intelligence")
    st.caption("Propensity estimates the chance of a purchase without a promotion. Responsiveness is a separate model estimate of reaction to a discount.")
    f1,f2=st.columns(2)
    with f1: seg_filter=st.selectbox("Segment",segments)
    with f2: category_filter=st.selectbox("Preferred category",["All"]+categories)
    view=scored.copy()
    if seg_filter!="All customers": view=view[view.segment==seg_filter]
    if category_filter!="All": view=view[view.preferred_category==category_filter]
    metric_row([("Matching customers",f"{len(view):,}","filtered"),("Avg purchase propensity",f"{view.purchase_propensity.mean():.1%}" if len(view) else "—","model estimate"),("Avg responsiveness",f"{view.promotion_responsiveness.mean():.1%}" if len(view) else "—","model estimate")])
    show=["customer_id","segment","preferred_category","avg_basket_value","purchase_frequency","days_since_last_purchase","discount_sensitivity","purchase_propensity","promotion_responsiveness","recommendation_score","recommendation_reason"]
    st.dataframe(view[show].sort_values("recommendation_score",ascending=False).head(500).round(3),use_container_width=True,height=480)
    st.download_button("Download scored customer list",view[show].to_csv(index=False),"marging_guard_customer_scores.csv","text/csv")

elif page == "Promotion Simulator":
    st.subheader("Promotion simulator")
    st.caption("Scenario estimates use the synthetic response design and transparent contribution assumptions. They are not observed campaign results.")
    a,b,c=st.columns(3)
    with a: category=st.selectbox("Product category",categories)
    with b: discount=st.slider("Discount",0,40,15,1)
    with c: duration=st.slider("Campaign duration (days)",1,30,7)
    d,e=st.columns(2)
    with d: target_segment=st.selectbox("Target audience",segments)
    with e: scenario=st.selectbox("Targeting strategy",["Targeted promotion","Blanket discount","No promotion"])
    if st.button("Run profitability simulation",type="primary",use_container_width=True):
        results=simulate_campaign(scored,transactions,category,discount,duration,target_segment)
        selected=results[scenario.lower().replace(" ","_")]
        metric_row([("Expected purchases",f"{selected['purchases']:,.0f}","simulated"),("Revenue",money(selected["revenue"]),"simulated"),("Discount spend",money(selected["discount_cost"]),"simulated"),("Gross profit",money(selected["gross_profit"]),"simulated")])
        baseline=results["no_promotion"]["gross_profit"]
        st.metric("Incremental gross profit vs no promotion",money(selected["gross_profit"]-baseline),f"{(selected['gross_profit']-baseline):+,.0f} €")
        compare=pd.DataFrame([{"Strategy":k.replace("_"," ").title(),**v} for k,v in results.items()])
        fig=px.bar(compare,x="Strategy",y="gross_profit",color="Strategy",template="plotly_dark",title="Estimated gross profit by strategy")
        fig.update_layout(showlegend=False,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig,use_container_width=True)
        st.dataframe(compare[["Strategy","purchases","revenue","discount_cost","cogs","gross_profit","incremental_gross_profit"]].round(2),use_container_width=True)
        st.info("Assumptions: category-level average selling price and unit cost; modeled purchase probability over the selected duration; discounts apply only to purchases in the promoted category. Blanket means all customers; targeted means selected segment. Estimates are scenario outputs, not causal uplift.")

else:
    st.subheader("Recommendations")
    st.caption("Rules combine estimated baseline propensity, responsiveness and margin headroom. Explanations are generated from visible feature values.")
    opt=optimize_discount(scored,transactions)
    recs=build_recommendations(scored,opt)
    metric_row([("Suggested discount",f"{opt['discount']}%","simulated optimum"),("Priority segment",opt["segment"],"highest estimated return"),("Estimated incremental GP",money(opt["incremental_gp"]),"vs baseline scenario")])
    st.markdown("### Recommended audience")
    st.write(opt["explanation"])
    st.markdown("### Customer-level actions")
    st.dataframe(recs.head(300),use_container_width=True,height=420)
    st.download_button("Download recommendation list",recs.to_csv(index=False),"marging_guard_recommendations.csv","text/csv")
    st.markdown("### Who should not receive a discount?")
    st.write("Natural buyers with high purchase propensity and low responsiveness should generally be excluded: their purchases are comparatively likely without an incentive, so a discount risks subsidizing existing demand.")
    st.markdown("### Measurement guardrail")
    st.warning("The demo includes reproducible synthetic treatment/control assignments and known response patterns. This app does not infer causal uplift from observational customer features. A real deployment should randomize eligible customers, preserve holdouts, compare outcomes by assignment (intent-to-treat), and report uncertainty.")
