
# ◈ MarginGuard AI
### AI-Powered Grocery Promotion Profitability Simulator

**Protect margins. Target the right customers. Make smarter promotion decisions.**

MarginGuard AI is an intelligent promotion decision-support system designed for independent grocery retailers. It helps retailers understand which customers are most likely to respond to promotions, determine appropriate discount levels, and evaluate the potential financial impact of targeted campaigns.

Instead of offering blanket discounts to every customer, MarginGuard AI combines customer intelligence, machine learning, and financial simulation to identify opportunities for more profitable promotions.
<img width="600" height="450" alt="image" src="https://github.com/user-attachments/assets/a52b8496-59c1-4f14-8ae0-b26449981a0f" /> <img width="600" height="450" alt="image" src="https://github.com/user-attachments/assets/7363428f-2b46-4a5c-8403-1e9a89600d38" /><img width="600" height="450" alt="image" src="https://github.com/user-attachments/assets/27bae9c2-f66a-4e07-b063-41c3d8c49ecb" /><img width="600" height="450" alt="image" src="https://github.com/user-attachments/assets/a7f9a75b-0a9c-44ee-8b9b-fcbd7df7aad4" />




> **Note:** This project uses synthetic grocery retail data. All customer records, model outputs, and financial estimates are simulated and do not represent actual business results.

---

## 🚀 Key Features

### 1. Customer Intelligence Engine
Analyze customer purchasing behavior and identify four actionable customer segments:

- **Natural Buyers:** Customers with high purchase propensity who may not need discounts.
- **Potentially Persuadable Shoppers:** Customers who may respond positively to targeted incentives.
- **Price-Sensitive Shoppers:** Customers with stronger estimated responsiveness to discounts.
- **At-Risk Shoppers:** Customers showing signs of declining purchase activity.

Customer-level intelligence includes:
- Purchase propensity estimation.
- Promotion responsiveness estimation.
- Behavioral segmentation.
- Explainable recommendation scores.
- Individual customer recommendations.

### 2. Promotion Profitability Simulator

Simulate different promotional strategies and compare their financial outcomes.

| Strategy | Description |
|---|---|
| Blanket Discount | Offer discounts to all customers. |
| Targeted Promotion | Offer discounts to a selected customer segment. |
| No Promotion | Establish a baseline without incentives. |

Configure:
- Product category.
- Discount percentage.
- Target customer segment.
- Campaign duration.

Evaluate:
- Expected purchases.
- Expected revenue.
- Discount expenditure.
- Cost of goods sold (COGS).
- Gross profit.
- Incremental gross profit.

### 3. Intelligent Recommendation Engine

The recommendation engine identifies:

- Which customer segments to prioritize.
- Which customers should receive promotions.
- Which customers should not receive discounts.
- Suggested discount levels.
- Estimated financial impact.

Every recommendation includes an explanation based on customer behavior and model estimates.

### 4. Interactive Analytics Dashboard

Built with Streamlit and Plotly.

| Dashboard | Functionality |
|---|---|
| Executive Overview | Revenue, gross profit, customer metrics and segmentation. |
| Customer Intelligence | Customer behavior, segments and individual recommendations. |
| Promotion Simulator | Interactive campaign configuration and profitability comparison. |
| Recommendations | Target audience selection, discount optimization and explainable insights. |

---

## 🧠 How It Works

MarginGuard AI separates two important concepts:

**Purchase Propensity**

Estimates how likely a customer is to purchase without receiving a promotion.

**Promotion Responsiveness**

Estimates how likely a customer is to respond to a promotional incentive.

This distinction is important because customers who would purchase anyway should not automatically receive discounts.

The system combines these estimates with basket value and customer behavior to prioritize promotional opportunities.

### System Architecture

```text
             Synthetic Retail Data
                      |
                      v
              Data Generation
                      |
                      v
              Feature Engineering
                      |
                      v
              Customer Segmentation
                      |
                      v
             Machine Learning Models
                /           \
               v             v
        Purchase          Promotion
        Propensity       Responsiveness
               \             /
                \           /
                 v         v
              Customer Scoring
                      |
                      v
             Promotion Simulator
                      |
                      v
             Financial Comparison
                      |
                      v
            Recommendation Engine
                      |
                      v
             Streamlit Dashboard
```

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Streamlit | Interactive dashboard |
| Pandas | Data processing and analysis |
| NumPy | Synthetic data generation and numerical calculations |
| Scikit-learn | Machine learning and customer scoring |
| Plotly | Interactive data visualizations |
| Pytest | Unit testing |

No paid APIs or external API keys are required.

---

## 📊 Synthetic Dataset

The application generates reproducible synthetic grocery retail data using a fixed random seed.

| Dataset | Records |
|---|---:|
| Customers | 10,000 |
| Transactions | 85,000 |
| Treatment/control assignments | 10,000 |

### Customer Features

- Customer ID
- Average basket value
- Purchase frequency
- Days since last purchase
- Average monthly spending
- Preferred product category
- Discount sensitivity
- Historical purchase frequency

### Transaction Features

- Transaction ID
- Customer ID
- Product category
- Purchase date
- Quantity
- Revenue
- Product cost
- Gross margin

The project also generates synthetic randomized treatment/control assignments with known response patterns to support experimentation and model evaluation.

---

## 💻 Installation and Setup

### Prerequisites

- Python 3.10+
- pip

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/MarginGuard-AI.git

cd MarginGuard-AI
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows**
```bash
.venv\Scripts\activate
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
streamlit run app.py
```

Open the dashboard:

```text
http://localhost:8501
```

---

## 📁 Project Structure

```text
MarginGuard-AI/
│
├── app.py
│
├── marging_guard/
│   ├── __init__.py
│   ├── data.py
│   ├── features.py
│   ├── modeling.py
│   └── simulator.py
│
├── data/
│   ├── customers.csv
│   ├── transactions.csv
│   └── synthetic_experiment_ground_truth.csv
│
├── tests/
│   └── test_financials.py
│
├── requirements.txt
└── README.md
```

### Module Responsibilities

- `data.py` – Generates synthetic customer, transaction and experiment data.
- `features.py` – Performs feature engineering and behavioral segmentation.
- `modeling.py` – Trains purchase propensity and promotion responsiveness models.
- `simulator.py` – Calculates campaign profitability and generates recommendations.
- `app.py` – Implements the interactive Streamlit dashboard.
- `tests/` – Contains unit tests for financial calculations and input validation.

---

## 🧪 Testing

Run the unit tests using:

```bash
pytest -q
```

The tests cover:

- Gross profit calculation.
- Discount expenditure validation.
- Incremental gross profit calculation.
- Invalid discount input handling.

---

## 📂 Upload Your Own Data

MarginGuard AI supports CSV uploads for compatible customer and transaction datasets.

Required customer columns:

```text
customer_id
avg_basket_value
purchase_frequency
days_since_last_purchase
avg_monthly_spending
preferred_category
discount_sensitivity
historical_purchase_frequency
```

Required transaction columns:

```text
transaction_id
customer_id
product_category
purchase_date
quantity
revenue
product_cost
gross_margin
```

---

## ⚠️ Modeling Assumptions & Limitations

This is an experimental decision-support MVP.

- Models are trained using synthetic proxy labels, not real retailer purchase outcomes.
- Purchase propensity and promotion responsiveness are separate estimates, not causal uplift.
- Financial simulations use simplified category-level pricing and cost assumptions.
- Incremental gross profit represents a modeled scenario difference, not a proven business result.
- Synthetic treatment/control assignments provide known response patterns, but the current application does not yet implement a validated causal uplift estimator.

For real-world deployment, the system should incorporate randomized holdout experiments, intent-to-treat evaluation, confidence intervals, SKU-level margins, inventory constraints and actual campaign redemption data.

---

## 🔮 Future Improvements

- [ ] Causal uplift modeling using randomized campaign data.
- [ ] Customer-level discount optimization.
- [ ] SKU-level profitability analysis.
- [ ] Promotion response prediction using historical campaign data.
- [ ] A/B testing and treatment/control evaluation.
- [ ] Confidence intervals for incremental profit estimates.
- [ ] Inventory-aware promotion recommendations.
- [ ] Campaign performance monitoring.
- [ ] Multi-store retail analytics.

---

## 🎯 Project Objective

The goal of MarginGuard AI is to demonstrate how machine learning and financial simulation can help independent grocery retailers move beyond blanket discounting toward more intelligent, customer-specific promotion strategies.

**The central idea: A promotion should generate incremental value, not simply subsidize purchases that would have happened anyway.**

---

## 👨‍💻 Author

**Chakradhar Reddy Mandlem**

AI / ML Engineer | Machine Learning | Applied AI | Python

---

*Built as an end-to-end applied AI project using Python, Scikit-learn and Streamlit.*
