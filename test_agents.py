from agents import build_pipeline
import os

def test_pipeline():
    print("AI Ajanları boru hattı yükleniyor...")
    pipeline = build_pipeline()
    
    # Test verisi
    user_data = {
        'LIMIT_BAL': 25000,
        'AGE': 32,
        'PAY_0': 0,
        'BILL_AMT1': 8500,
        'PAY_AMT1': 5000
    }
    
    initial_state = {
        'user_data': user_data,
        'validation_status': '',
        'validation_message': '',
        'community_risk': 0.0,
        'community_size': 0,
        'community_graph_data': {},
        'ml_score': 0.0,
        'shap_values': {},
        'final_report': '',
        'community_status': 'optimal',
        'community_warning': ''
    }
    
    print("Boru hattı çalıştırılıyor...")
    result = pipeline.invoke(initial_state)
    
    print("\n--- TEST SONUÇLARI ---")
    print(f"Veri Doğrulama Durumu: {result.get('validation_status')}")
    print(f"Veri Doğrulama Mesajı: {result.get('validation_message')}")
    print(f"Topluluk Risk Oranı : {result.get('community_risk')}")
    print(f"Topluluk Büyüklüğü  : {result.get('community_size')}")
    print(f"ML Skor (NexScore)   : {result.get('ml_score')}")
    print(f"SHAP Değerleri       : {result.get('shap_values')}")
    print("\n--- Yapay Zeka Raporu ---")
    print(result.get('final_report'))
    print("-------------------------")

if __name__ == "__main__":
    test_pipeline()
