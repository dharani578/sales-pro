import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sqlite3
import os

# --- Page Config ---
st.set_page_config(page_title="Sales Dashboard", layout="wide")
st.title("📊 SQL Data Analysis Dashboard")
st.markdown("This web application demonstrates Data Analysis using SQL, Pandas, and NumPy.")

# --- 1. Load and Clean Data ---
@st.cache_data
def load_data():
    if not os.path.exists("sales.csv"):
        st.error("Dataset 'sales.csv' not found. Please run the original script first.")
        return pd.DataFrame()
    
    df = pd.read_csv("sales.csv")
    df.drop_duplicates(inplace=True)
    df.fillna({'category': 'Unknown'}, inplace=True)
    return df

df = load_data()

if not df.empty:
    st.header("1. Dataset (Cleaned)")
    st.dataframe(df, use_container_width=True)
    
    # --- 2. SQL Database Operations ---
    conn = sqlite3.connect("sales_analysis.db")
    cursor = conn.cursor()
    
    # Ensure table exists
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Sales_Data (
        sale_id INT PRIMARY KEY,
        product_name VARCHAR(100),
        category VARCHAR(50),
        quantity INT,
        price FLOAT,
        total_amount FLOAT,
        sale_date DATE
    )
    ''')
    cursor.execute('DELETE FROM Sales_Data')
    df.to_sql("Sales_Data", conn, if_exists="append", index=False)
    
    # Run SQL Query
    st.header("2. SQL Query Results")
    sql_query = """
    SELECT category, SUM(total_amount) as total_sales
    FROM Sales_Data
    GROUP BY category;
    """
    sql_result = pd.read_sql_query(sql_query, conn)
    st.dataframe(sql_result, use_container_width=True)
    
    # --- 3. NumPy & Pandas Statistics ---
    st.header("3. Statistical Analysis")
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Pandas Description")
        st.dataframe(df.describe())
        
    with col2:
        st.subheader("NumPy Array Analysis (Total Amounts)")
        sales_amounts = np.array(df["total_amount"])
        st.write(f"- **Mean:** {np.mean(sales_amounts):,.2f}")
        st.write(f"- **Median:** {np.median(sales_amounts):,.2f}")
        st.write(f"- **Standard Deviation:** {np.std(sales_amounts):,.2f}")
        st.write(f"- **Max Sale:** {np.max(sales_amounts):,.2f}")
        st.write(f"- **Min Sale:** {np.min(sales_amounts):,.2f}")
    
    # --- 4. Visualization ---
    st.header("4. Visualization")
    st.markdown("Total Sales by Category based on SQL Aggregation.")
    
    fig, ax = plt.subplots(figsize=(8, 4))
    colors = ['#4C72B0', '#55A868', '#C44E52', '#8172B2', '#CCB974']
    sql_result.set_index('category')['total_sales'].plot(kind='bar', color=colors, ax=ax)
    
    plt.title("Total Sales by Category")
    plt.xlabel("Category")
    plt.ylabel("Total Sales")
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    st.pyplot(fig)
    
    conn.close()
