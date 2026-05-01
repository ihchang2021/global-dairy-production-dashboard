import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Global Dairy Production Dashboard",
    layout="wide"
)

st.title("🥛 Global Dairy Production Dashboard")
st.caption("Full FAOSTAT Edition | Raw milk of cattle")

@st.cache_data
def load_data():
    df = pd.read_csv("dairy_data.csv")
    df["Year"] = pd.to_numeric(df["Year"], errors="coerce")
    df["Value"] = pd.to_numeric(df["Value"], errors="coerce")
    df = df.dropna(subset=["Country", "Year", "Element", "Value"])
    df["Year"] = df["Year"].astype(int)
    return df

df = load_data()

# 只使用 Production 當主要 dashboard 指標
production_df = df[df["Element"] == "Production"].copy()

st.sidebar.header("Filters")

years = sorted(production_df["Year"].unique())
selected_year = st.sidebar.selectbox(
    "Select Year",
    years,
    index=len(years) - 1
)

top_n = st.sidebar.slider(
    "Select Top N Countries",
    min_value=10,
    max_value=30,
    value=10,
    step=5
)

countries = sorted(production_df["Country"].unique())
default_countries = [
    country for country in ["India", "United States of America", "China", "Brazil", "Germany"]
    if country in countries
]

selected_countries = st.sidebar.multiselect(
    "Select Countries for Trend Comparison",
    countries,
    default=default_countries
)

year_df = production_df[production_df["Year"] == selected_year]
trend_df = production_df[production_df["Country"].isin(selected_countries)]

# KPI cards
st.subheader("Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Countries / Areas", production_df["Country"].nunique())
col2.metric("Years", f"{production_df['Year'].min()}–{production_df['Year'].max()}")
col3.metric("Selected Year", selected_year)

if not year_df.empty:
    top_country = year_df.sort_values("Value", ascending=False).iloc[0]["Country"]
    top_value = year_df["Value"].max()
    col4.metric("Top Producer", top_country, f"{top_value:,.0f} tonnes")
else:
    col4.metric("Top Producer", "N/A")

st.divider()

# Top N bar chart
st.subheader(f"Top {top_n} Countries by Production ({selected_year})")

top_n_df = (
    year_df.sort_values("Value", ascending=False)
    .head(top_n)
    .sort_values("Value", ascending=True)
)

fig_bar = px.bar(
    top_n_df,
    x="Value",
    y="Country",
    orientation="h",
    color="Value",
    title=f"Top {top_n} Milk Producing Countries",
    labels={
        "Value": "Production (tonnes)",
        "Country": "Country"
    }
)

st.plotly_chart(fig_bar, use_container_width=True)

# Global map
st.subheader(f"Global Distribution of Production ({selected_year})")

fig_map = px.choropleth(
    year_df,
    locations="Country",
    locationmode="country names",
    color="Value",
    hover_name="Country",
    title=f"Global Milk Production Distribution in {selected_year}",
    labels={
        "Value": "Production (tonnes)"
    }
)

st.plotly_chart(fig_map, use_container_width=True)

# Multi-country trend
st.subheader("Production Trend Comparison")

if selected_countries:
    fig_line = px.line(
        trend_df.sort_values(["Country", "Year"]),
        x="Year",
        y="Value",
        color="Country",
        markers=True,
        title="Milk Production Trends by Country",
        labels={
            "Year": "Year",
            "Value": "Production (tonnes)",
            "Country": "Country"
        }
    )

    st.plotly_chart(fig_line, use_container_width=True)
else:
    st.info("Please select at least one country to display trend comparison.")

# Refresh
if st.button("Refresh Data"):
    st.cache_data.clear()
    st.success("Data cache cleared. Please refresh the page to reload the dataset.")

st.caption("Data Source: FAOSTAT, Food and Agriculture Organization of the United Nations.")