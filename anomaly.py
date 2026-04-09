from sklearn.ensemble import IsolationForest

def detect_anomalies(df):

    iso = IsolationForest(contamination=0.05)
    df['anomaly'] = iso.fit_predict(df[['ENERGY_kWh']])

    return df