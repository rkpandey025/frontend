import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------
st.set_page_config(
    page_title="Banking Dashboard",
    page_icon="🏦",
    layout="wide"
)

# ---------------------------------------------------
# LOAD DATA
# ---------------------------------------------------
# If CSV is inside parent folder
df = pd.read_csv("cleaned_bank_data.csv")

# Convert transaction date
df['transaction_date'] = pd.to_datetime(df['transaction_date'])

# ---------------------------------------------------
# TITLE
# ---------------------------------------------------
st.title("🏦 Banking Risk & Fraud Analysis Dashboard")

st.markdown("---")

# ---------------------------------------------------
# SIDEBAR
# ---------------------------------------------------
st.sidebar.header("🔍 Filters")

selected_city = st.sidebar.multiselect(
    "Select City",
    options=df['city'].unique(),
    default=df['city'].unique()
)

selected_txn = st.sidebar.multiselect(
    "Transaction Type",
    options=df['transaction_type'].unique(),
    default=df['transaction_type'].unique()
)

# Apply filters
df = df[
    (df['city'].isin(selected_city)) &
    (df['transaction_type'].isin(selected_txn))
]

# Sidebar info
st.sidebar.markdown("---")

st.sidebar.info(
    """
    Banking Risk Dashboard
    
    Technologies:
    - Python
    - Streamlit
    - Plotly
    - SQL
    """
)

# ---------------------------------------------------
# KPI SECTION
# ---------------------------------------------------
total_transactions = df['transaction_id'].count()
total_amount = df['amount'].sum()
fraud_transactions = df['fraud_flag'].sum()
avg_transaction = df['amount'].mean()

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Transactions",
    f"{total_transactions:,}"
)

col2.metric(
    "Total Amount",
    f"₹{total_amount:,.0f}"
)

col3.metric(
    "Fraud Transactions",
    f"{fraud_transactions:,}"
)

col4.metric(
    "Average Transaction",
    f"₹{avg_transaction:,.0f}"
)

st.markdown("---")

# ---------------------------------------------------
# DATA PREVIEW
# ---------------------------------------------------
st.subheader("📄 Dataset Preview")

st.dataframe(df.head())

st.markdown("---")

# ---------------------------------------------------
# TABS
# ---------------------------------------------------
tab1, tab2, tab3 = st.tabs([
    "📊 Overview",
    "🚨 Fraud Analysis",
    "⚠️ Risk Analysis"
])

# ===================================================
# TAB 1 - OVERVIEW
# ===================================================
with tab1:

    st.subheader("📈 Transaction Overview")

    # Transaction Trend
    trend = (
        df.groupby('transaction_date')['amount']
        .sum()
        .reset_index()
    )

    fig1 = px.line(
        trend,
        x='transaction_date',
        y='amount',
        title='Transaction Trend'
    )

    st.plotly_chart(
        fig1,
        width='stretch',
        key="transaction_trend_chart"
    )

    # Debit vs Credit
    fig2 = px.pie(
        df,
        names='transaction_type',
        values='amount',
        title='Debit vs Credit Analysis'
    )

    st.plotly_chart(
        fig2,
        width='stretch',
        key="debit_credit_chart"
    )

# ===================================================
# TAB 2 - FRAUD ANALYSIS
# ===================================================
with tab2:

    st.subheader("🚨 Fraud Analysis")

    fraud_df = df[df['fraud_flag'] == True]

    # Fraud by City
    fraud_city = (
        fraud_df.groupby('city')['transaction_id']
        .count()
        .reset_index()
    )

    fig3 = px.bar(
        fraud_city,
        x='city',
        y='transaction_id',
        title='Fraud Transactions by City'
    )

    st.plotly_chart(
        fig3,
        width='stretch',
        key="fraud_city_chart"
    )

    # Fraud Merchants
    merchant_fraud = (
        fraud_df.groupby('merchant')['transaction_id']
        .count()
        .reset_index()
        .sort_values(by='transaction_id', ascending=False)
        .head(10)
    )

    fig4 = px.treemap(
        merchant_fraud,
        path=['merchant'],
        values='transaction_id',
        title='Top Fraud Merchants'
    )

    st.plotly_chart(
        fig4,
        width='stretch',
        key="merchant_fraud_chart"
    )

    # Fraud Table
    st.subheader("🚨 Fraud Transactions")

    st.dataframe(
        fraud_df[
            [
                'transaction_id',
                'account_id',
                'amount',
                'location',
                'merchant'
            ]
        ]
    )

# ===================================================
# TAB 3 - RISK ANALYSIS
# ===================================================
with tab3:

    st.subheader("⚠️ Risk Accounts Analysis")

    risk_df = df[
        df['account_status'].isin(['Blocked', 'Dormant'])
    ]

    # Risk Account Distribution
    risk_chart = (
        risk_df.groupby('account_status')['account_id']
        .count()
        .reset_index()
    )

    fig5 = px.bar(
        risk_chart,
        x='account_status',
        y='account_id',
        title='Risk Account Distribution'
    )

    st.plotly_chart(
        fig5,
        width='stretch',
        key="risk_account_chart"
    )

    # High Risk Accounts Table
    st.subheader("⚠️ High Risk Accounts")

    st.dataframe(
        risk_df[
            [
                'customer_id',
                'account_id',
                'account_status',
                'balance'
            ]
        ].drop_duplicates()
    )

# ---------------------------------------------------
# DOWNLOAD BUTTON
# ---------------------------------------------------
st.markdown("---")

csv = df.to_csv(index=False)

st.download_button(
    label="📥 Download Filtered Data",
    data=csv,
    file_name="banking_dashboard_data.csv",
    mime="text/csv"
)