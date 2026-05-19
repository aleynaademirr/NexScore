# NexScore - Çalıştırma ve Kurulum Kılavuzu 🚀

Bu kılavuz, **NexScore - Şeffaf Finansal Karar Destek Sistemi** projesini kendi bilgisayarınızda sorunsuz bir şekilde çalıştırmanız için gereken tüm adımları içermektedir. 

---

## 📋 Proje Yapısı ve Dosyaların Görevleri

Proje klasöründeki dosyalar ve görevleri aşağıda listelenmiştir:

| Dosya / Klasör | Görevi |
| :--- | :--- |
| `app.py` | Kullanıcı arayüzünü (Streamlit), graf görselleştirmelerini ve interaktif simülasyon ekranını barındıran **ana web uygulaması**. |
| `agents.py` | LangGraph ile yapılandırılmış veri doğrulama, topluluk risk analizi, skorlama ve Gemini açıklama ajanlarını içeren **çoklu ajan mimarisi**. |
| `train_model.py` | `UCI_Credit_Card.csv` veri setini kullanarak **XGBoost** modelini eğiten ve **NetworkX** topluluk grafını oluşturan betik. |
| `test_agents.py` | Ajanların ve LangGraph akışının konsol üzerinden hızlıca test edilmesini sağlayan test scripti. |
| `UCI_Credit_Card.csv` | Yapay zeka modelinin eğitilmesi ve topluluk grafının oluşturulması için kullanılan finansal ham veri seti. |
| `xgboost_model.pkl` | Eğitilmiş ve optimize edilmiş XGBoost makine öğrenmesi modeli (kredi risk skorlaması için). |
| `community_graph.pkl` | NetworkX ile oluşturulmuş benzer müşteri profillerinin davranışsal ilişkilerini içeren graf veri yapısı. |
| `requirements.txt` | Projenin çalışması için gereken Python kütüphanelerinin listesi. |
| `.env` | Gemini modelinin çalışabilmesi için gerekli olan Google API anahtarını barındıran ortam değişkeni dosyası. |

---

## 🛠️ Adım Adım Kurulum ve Çalıştırma

Sistemin çalışması için aşağıdaki 3 basit adımı sırasıyla uygulayabilirsiniz:

### 1. Python Kütüphanelerini Yükleyin
İlk olarak projenin ihtiyaç duyduğu bağımlılıkları terminal veya PowerShell üzerinden yükleyin. Proje klasöründeyken şu komutu çalıştırın:
```powershell
pip install -r requirements.txt
```
> **İpucu:** Eğer `pip` komutu doğrudan çalışmazsa veya yetki hatası alırsanız, Windows üzerinde komutu şu şekilde çalıştırabilirsiniz:
> `python -m pip install -r requirements.txt`

### 2. Yapay Zeka Modelini ve Topluluk Grafını Hazırlayın (İsteğe Bağlı)
Proje klasöründe hazır eğitilmiş `xgboost_model.pkl` ve `community_graph.pkl` dosyaları zaten mevcuttur. Ancak modeli sıfırdan eğitmek veya veri setini güncelleyerek yeniden oluşturmak isterseniz şu komutu çalıştırabilirsiniz:
```powershell
python train_model.py
```
Bu işlem tamamlandığında model eğitilecek, test sonuçları (Doğruluk, Kesinlik, Duyarlılık vb.) ekrana yazdırılacak ve model/graf dosyaları güncellenecektir.

### 3. Web Uygulamasını Başlatın
NexScore'un şık ve modern web arayüzünü açmak için terminalde şu komutu çalıştırın:
```powershell
streamlit run app.py
```
> **Önemli:** Eğer Streamlit yol hatası verirse, Windows işletim sisteminde alternatif olarak şu komutla da başlatabilirsiniz:
> `python -m streamlit run app.py`

Komut başarıyla çalıştıktan sonra tarayıcınızda otomatik olarak **`http://localhost:8501`** adresi açılacaktır.

---

## 💡 Arayüz Kullanımı ve Özellikler

Uygulama açıldıktan sonra sizi premium bir koyu tema (dark mode) ve gelişmiş bir finansal yönetim paneli karşılayacaktır:

1. **Hazır Profiller Yükleme:** Sol taraftaki menüden hazır demoları (örneğin *"Freelancer Mert (Güçlü Finansal Sağlık)"* veya *"Yeni Mezun Elif (Sınırlı Veri & Gecikmeli)"*) tek tıkla yükleyebilir veya kendi manuel değerlerinizi girebilirsiniz.
2. **Kapsamlı Analizi Başlat:** Butona tıkladığınızda:
   - **Veri Doğrulama Ajanı** girdileri denetler.
   - **Graf Ajanı** benzer müşterilerin riskini hesaplar.
   - **Skor Ajanı** XGBoost ile kişiye özel kredi skoru (0-1000) belirler ve SHAP açıklanabilirlik değerlerini hesaplar.
   - **Gemini Ajanı** sonuçları tamamen samimi, kurumsal olmayan ve yönlendirici bir dille kişiselleştirilmiş 3 somut adıma dönüştürür.
3. **Davranışsal Topluluk Ağı:** Sağ taraftaki interaktif graf üzerinden kendinizle benzer finansal davranışlar sergileyen diğer anonim müşterilerin detaylı analiz kartlarını inceleyebilirsiniz.
4. **Dinamik Senaryo Simülatörü:** Sayfanın altındaki sohbet ekranına *"Kredi limitimi 10.000 ₺ artırsam skorum nasıl değişir?"* veya *"Borcumun tamamını kapatırsam ne olur?"* gibi sorular yazarak anlık simülasyon analizleri alabilirsiniz.

---

## ❓ Olası Hatalar ve Çözümleri

### 1. "ModuleNotFoundError: No module named '...'" Hatası
Eğer kütüphane eksikliği uyarısı alırsanız, `requirements.txt` kurulumunun eksiksiz tamamlandığından emin olun. Gerekirse hata veren kütüphaneyi manuel olarak kurabilirsiniz. Örneğin:
```powershell
pip install streamlit xgboost shap networkx langgraph langchain-google-genai plotly
```

### 2. Gemini API / Bağlantı Sorunları
Projedeki çoklu ajan akışı ve simülatör, `.env` dosyasındaki `GOOGLE_API_KEY` anahtarını kullanmaktadır. Bu anahtarın geçerli ve aktif olduğundan emin olun. API bağlantısı kopsa dahi, sistem **yedekleme motorunu (fallback)** devreye sokarak size kesintisiz yerel finansal koçluk raporları üretmeye devam edecektir.
