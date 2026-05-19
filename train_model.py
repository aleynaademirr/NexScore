import pandas as pd
import numpy as np
from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
import joblib
import networkx as nx
import pickle
import warnings
warnings.filterwarnings("ignore")

def preprocess_and_engineer_features(df):
    if 'ID' in df.columns:
        df = df.drop(columns=['ID'])
        
    df = df.rename(columns={'default.payment.next.month': 'TARGET'})
    
    df['EDUCATION'] = df['EDUCATION'].apply(lambda x: 4 if x not in [1, 2, 3] else x)
    df['MARRIAGE'] = df['MARRIAGE'].apply(lambda x: 3 if x == 0 else x)
    
    pay_cols = ['PAY_0', 'PAY_2', 'PAY_3', 'PAY_4', 'PAY_5', 'PAY_6']
    bill_cols = ['BILL_AMT1', 'BILL_AMT2', 'BILL_AMT3', 'BILL_AMT4', 'BILL_AMT5', 'BILL_AMT6']
    pay_amt_cols = ['PAY_AMT1', 'PAY_AMT2', 'PAY_AMT3', 'PAY_AMT4', 'PAY_AMT5', 'PAY_AMT6']
    
    for col in pay_cols:
        df[col] = df[col].apply(lambda x: 0 if x <= 0 else x)
        
    df['TOTAL_DELAY_MONTHS'] = df[pay_cols].sum(axis=1)
    df['MAX_DELAY'] = df[pay_cols].max(axis=1)
    df['AVG_BILL_AMT'] = df[bill_cols].mean(axis=1)
    df['AVG_PAY_AMT'] = df[pay_amt_cols].mean(axis=1)
    df['CREDIT_UTILIZATION_RATIO'] = df['AVG_BILL_AMT'] / (df['LIMIT_BAL'] + 1e-5)
    df['PAYMENT_RATIO'] = df['AVG_PAY_AMT'] / (df['AVG_BILL_AMT'] + 1e-5)
    df['PAYMENT_RATIO'] = df['PAYMENT_RATIO'].clip(0, 1.0)
    df['OUTSTANDING_DEBT'] = df['AVG_BILL_AMT'] - df['AVG_PAY_AMT']
    
    return df

def prepare_data():
    print("Veri yükleniyor (UCI_Credit_Card.csv)...")
    df = pd.read_csv("UCI_Credit_Card.csv")
    
    print("Gelişmiş Ön İşleme ve Özellik Mühendisliği (Feature Engineering) yapılıyor...")
    df = preprocess_and_engineer_features(df)
    
    X = df.drop(columns=['TARGET'])
    y = df['TARGET']
    
    neg_class = y.value_counts()[0]
    pos_class = y.value_counts()[1]
    spw = neg_class / pos_class  # Bu değer azınlık sınıfını (temerrütleri) yakalamamızı sağlayacak
    
    print("Veri Train ve Test olarak bölünüyor...")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42, stratify=y)
    
    print(f"\nXGBoost Modeli eğitiliyor... (scale_pos_weight={spw:.2f})")
    
    model = XGBClassifier(
        eval_metric='logloss',
        random_state=42,
        scale_pos_weight=spw,  # SİHİRLİ DOKUNUŞ BURADA
        learning_rate=0.01,
        max_depth=6,
        n_estimators=800,
        subsample=0.8,
        colsample_bytree=0.8
    )
    
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred)
    rec = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    
    print("\n" + "="*50)
    print("OPTİMİZE EDİLMİŞ REKOR SONUÇLAR (SMOTE Çıkarıldı)")
    print("="*50)
    print(f"Accuracy (Doğruluk) : {acc:.4f}")
    print(f"Precision (Kesinlik): {prec:.4f}")
    print(f"Recall (Duyarlılık) : {rec:.4f}")
    print(f"F1 Score            : {f1:.4f}")
    print("\nDetaylı Rapor:")
    print(classification_report(y_test, y_pred))
    print("="*50 + "\n")
    
    joblib.dump(model, "xgboost_model.pkl")
    print("Model kaydedildi: xgboost_model.pkl")
    
    print("Topluluk Grafı oluşturuluyor (NetworkX — tüm veri seti)...")
    graph_df = df.copy()  # Tüm 30.000 kayıt
    G = nx.Graph()

    for i, row in graph_df.iterrows():
        G.add_node(i, limit_bal=row['LIMIT_BAL'], age=row['AGE'], target=row['TARGET'])

    node_ids  = np.array(list(G.nodes()))
    limits    = np.array([G.nodes[n]['limit_bal'] for n in node_ids], dtype=float)

    sort_idx  = np.argsort(limits)
    s_ids     = node_ids[sort_idx]
    s_limits  = limits[sort_idx]

    edges_added = 0
    window = 100  # Her düğümün sıralı komşuluk penceresi — daha fazla bağlantı
    for i in range(len(s_ids)):
        lo = max(0, i - window)
        hi = min(len(s_ids), i + window + 1)
        for j in range(lo, hi):
            if i == j:
                continue
            lim1, lim2 = s_limits[i], s_limits[j]
            if min(lim1, lim2) > 0 and abs(lim1 - lim2) / min(lim1, lim2) < 0.25:
                G.add_edge(int(s_ids[i]), int(s_ids[j]))
                edges_added += 1

    print(f"Graf tamamlandi: {G.number_of_nodes()} dugum, {edges_added} kenar")
    with open("community_graph.pkl", "wb") as f:
        pickle.dump(G, f)
    print("Graf kaydedildi: community_graph.pkl")
    
if __name__ == "__main__":
    prepare_data()