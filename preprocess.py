import pandas as pd

def preprocess_data():

    df = pd.read_csv("data.csv")

    # CLEANING
    df.drop_duplicates(inplace=True)
    df.ffill(inplace=True)   # ✅ updated line

    # DATETIME
    df['DATETIME'] = pd.to_datetime(df['DATETIME'], errors='coerce')

    # FEATURES
    df['hour'] = df['DATETIME'].dt.hour
    df['day'] = df['DATETIME'].dt.day
    df['month'] = df['DATETIME'].dt.month
    df['day_name'] = df['DATETIME'].dt.day_name()

    # DAY TYPE
    df['is_weekend'] = df['day_name'].isin(['Saturday','Sunday']).astype(int)

    return df