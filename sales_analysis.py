import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sqlite3

def main():
    print("--- 1. Pandas: Reading and Cleaning Data ---")
    # Read Dataset
    df = pd.read_csv("sales.csv")
    print("Original Data Shape:", df.shape)
    
    # Data Cleaning
    # Remove duplicates
    df.drop_duplicates(inplace=True)
    # Handle missing values (fill missing categories with 'Unknown')
    df.fillna({'category': 'Unknown'}, inplace=True)
    print("Data Shape after cleaning:", df.shape)
    print("\nCleaned Data:")
    print(df.head())
    
    print("\n--- 2. SQL: Database Operations ---")
    # Connect to SQLite database (it will be created if it doesn't exist)
    conn = sqlite3.connect("sales_analysis.db")
    cursor = conn.cursor()
    
    # Create Table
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
    
    # Clear existing data to avoid primary key conflicts on multiple runs
    cursor.execute('DELETE FROM Sales_Data')
    
    # Insert Data into SQL from Pandas DataFrame
    df.to_sql("Sales_Data", conn, if_exists="append", index=False)
    
    # Aggregate Analysis using SQL
    print("\nSQL Query Result: Total Sales by Category")
    sql_query = """
    SELECT category, SUM(total_amount) as total_sales
    FROM Sales_Data
    GROUP BY category;
    """
    sql_result = pd.read_sql_query(sql_query, conn)
    print(sql_result)
    
    print("\n--- 3. Pandas & NumPy Analysis ---")
    # Pandas Statistical Description
    print("\nData Description (Pandas):")
    print(df.describe())
    
    # Grouping Data with Pandas
    category_sales = df.groupby("category")["total_amount"].sum()
    print("\nPandas Groupby - Total Amount by Category:")
    print(category_sales)
    
    # NumPy Implementation
    print("\nNumPy Statistical Analysis on Total Amounts:")
    sales_amounts = np.array(df["total_amount"])
    print("Mean:", np.mean(sales_amounts))
    print("Median:", np.median(sales_amounts))
    print("Standard Deviation:", round(np.std(sales_amounts), 2))
    
    print("\n--- 4. Visualization & Reporting ---")
    # Generate Bar Chart
    category_sales.plot(kind='bar', color=['#4C72B0', '#55A868', '#C44E52', '#8172B2'])
    plt.title("Total Sales by Category")
    plt.xlabel("Category")
    plt.ylabel("Total Sales")
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    # Save the chart
    plt.savefig("sales_by_category.png")
    print("Visualization saved as 'sales_by_category.png'")
    # plt.show() # Uncomment this line to view the graph interactively
    
    # Generate Final Report (CSV)
    sql_result.to_csv("category_sales_report.csv", index=False)
    print("Final report exported to 'category_sales_report.csv'")

    # Close DB connection
    conn.close()

if __name__ == "__main__":
    main()
