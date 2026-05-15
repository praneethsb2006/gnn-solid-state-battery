import os
import requests
import pandas as pd

def main():
    url = "https://ndownloader.figshare.com/files/45110419"
    excel_path = "ESW_data.xlsx"
    csv_path = "esw_labels.csv"

    print("Downloading the official 1500 compounds dataset from Figshare...")
    response = requests.get(url)
    with open(excel_path, 'wb') as f:
        f.write(response.content)
    
    print("Download complete. Reading the Excel file...")
    
    # Read the Excel file
    try:
        df = pd.read_excel(excel_path)
        print("Columns found in the dataset:")
        print(df.columns.tolist())
        
        # Display first few rows to understand structure
        print("\nFirst 3 rows:")
        print(df.head(3))
        
    except Exception as e:
        print(f"Error parsing Excel file: {e}")

if __name__ == "__main__":
    main()
