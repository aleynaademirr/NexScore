# NexScore - Şeffaf Finansal Karar Destek Sistemi 🚀

NexScore, kredi geçmişi sınırlı olan bireyler için graf tabanlı topluluk verisi, açıklanabilir yapay zeka (XAI) ve Gemini destekli çok ajanlı mimariyi (Agentic AI) bir araya getiren şeffaf bir finansal karar destek sistemidir.

## Özellikler
- **Bireysel ML Analizi:** XGBoost modeli ve SHAP ile açıklanabilir skor hesaplaması.
- **Topluluk Grafı:** NetworkX ile benzer profillerin gruplanması ve risk analizi.
- **Multi-Agent Mimari:** LangGraph ile koordine edilen Veri Doğrulama, Graf, Skor Hesaplama ve Gemini ajanları.
- **Premium Arayüz:** Streamlit ile geliştirilmiş modern, dinamik ve kullanıcı dostu arayüz.

## Kurulum ve Çalıştırma

1. **Python paketlerini yükleyin:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Ortam değişkenlerini hazırlayın:**
   * Klasördeki `.env.example` dosyasının adını **`.env`** olarak değiştirin.
   * Dosya içerisindeki `GOOGLE_API_KEY` değişkenine kendi Google Gemini API anahtarınızı (Gemini Flash için ücretsizce edinebileceğiniz anahtarı) yazın.
   
   > **💡 Güçlü Çevrimdışı/Yerel Mimari:** Eğer sisteme bir API anahtarı tanımlamazsanız dahi, NexScore **çökmeyecektir**! Ajan mimarimiz ve senaryo simülatörümüz yerel XGBoost modelini (`xgboost_model.pkl`) ve benzerlik grafik motorunu kullanarak tüm analizleri, puan hesaplamalarını ve simülasyonları gerçek zamanlı olarak yerel makinenizde tamamen çalışır durumda sunar.

3. **Web uygulamasını başlatın:**
   ```bash
   streamlit run app.py
   ```

4. Tarayıcınızda açılan **`http://localhost:8501`** adresinde NexScore'un interaktif arayüzünü anında test etmeye başlayabilirsiniz.

