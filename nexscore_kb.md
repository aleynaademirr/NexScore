# NexScore Finansal Bilgi Bankası

## NexScore Nedir ve Nasıl Hesaplanır?
NexScore, makine öğrenimi tabanlı gelişmiş bir kredi risk analiz sistemidir. Geleneksel skorlama yöntemlerinin aksine, bireysel verileri tek başına değerlendirmekle kalmaz, çok ajanlı yapay zeka ve graf ağlarını da işin içine katar.
- Yapay Zeka Modeli: Platformun merkezinde 30.000 gerçek müşteri verisiyle eğitilmiş optimize bir XGBoost sınıflandırma modeli yer alır.
- Skor Skalası: Skor 0 ile 1000 arasında değişir.
  - 700-1000 (Düşük Risk / Güvenli): Finansal durumunuz oldukça güçlüdür. Kredi başvurularınız yüksek olasılıkla onaylanır.
  - 400-699 (Orta Risk / İzlemede): Bazı gecikmeler veya yüksek limit kullanımı nedeniyle temkinli yaklaşılır.
  - 0-399 (Yüksek Risk / Kritik): Ödeme gecikmeleri veya borç yükü fazladır. Acil eylem planı uygulanmalıdır.
- NexScore hesaplanırken bireysel ML analizi, topluluk grafı analizi ve Gemini açıklama ajanı sıralı çalışır.
- Skor dönüşüm formülü: (1 - temerrüt_olasıligi) x 1000

## Kredi Skoru Nasıl Hızlı Yükseltilir?
1. Gecikme Sürelerini Sıfırlayın: Ödeme gecikmeleri skoru en hızlı düşüren etkendir. Tüm ödemelerinizi otomatik ödemeye bağlayın.
2. Limit Kullanım Oranını Dengeleyin: Kredi kartı limitinizin yüzde 30-40 altında harcama yapın.
3. Ekstre Borcunun Tamamını Ödeyin: Sadece asgari ödeme yapmak borcun birikmesine yol açar.
4. Düzenli Kullanım Geçmişi Oluşturun: Temiz ödeme geçmişi en güçlü skor kaynağıdır.
5. Kredi Limitinizi Artırın: Limit artışı kullanım oranınızı düşürür ve skoru pozitif etkiler.
6. Birden fazla kredi kartınız varsa toplam borcu toplam limite bölerek genel oranı hesaplayın.
7. Kısa sürede çok fazla kredi başvurusu yapmaktan kaçının, her başvuru skoru geçici olarak düşürür.
8. Yüksek faizli borcu önce kapatın, düşük faizli borcu sonraya bırakın.
9. Asgari ödeme yapmak bile gecikme kaydını engeller; hiç ödeme yapmamak en kötü senaryodur.

## Limit Kullanım Oranı (Credit Utilization Ratio) Nedir?
Limit kullanım oranı, kredi kartı borcunuzun toplam limitinize bölünmesiyle hesaplanır.
- Yüzde 0-30 (İdeal): Skoru güçlü tutar. Finansal disiplinin göstergesidir.
- Yüzde 30-70 (Orta): Kabul edilebilir ama iyileştirme önerilir.
- Yüzde 70-100 (Yüksek Risk): Skoru ciddi düşürür. Borcu hızla azaltın.
- Oranı düşürmek için ya borcu ödeyin ya da limit artışı talep edin.
- Birden fazla kartınız varsa toplam bakiyeyi toplam limite bölerek hesaplayın.
- Yüksek limit kullanım oranı bankalara nakit sıkışıklığı sinyali verir.
- Limit kullanım oranı yüzde 10 azaldığında skor genellikle 20-40 puan artar.
- Ekstre kesim tarihi öncesinde ödeme yaparak oran düşürülebilir.

## Ödeme Gecikmesi Etkisi ve Kurtarma Süreci
Ödeme gecikmeleri kredi sicilini ciddi etkiler:
- 1-2 ay gecikme: Orta düzey etki. 6-12 ay düzenli ödemeyle toparlanabilir.
- 3-5 ay gecikme: Yüksek etki. Toparlanma 1-2 yıl sürebilir.
- 6 ay ve üzeri gecikme: Kritik. Yasal takip başlayabilir. Bankayla yapılandırma görüşmesi önerilir.
- Gecikmiş borcu ödemek skoru hemen düzeltmez; düzenli ödeme geçmişinin yeniden oluşması zaman alır.
- Türkiye'de KKB (Kredi Kayıt Bürosu) kayıtları 5 yıl tutulur.
- Gecikmeli borcunuzu ödedikten sonra bankadan iyi niyet belgesi talep edebilirsiniz.
- Yapılandırma anlaşması yapmak takibe düşmekten çok daha az hasar verir.
- Gecikme kaydı silinmeden önce bile düzenli ödemeyle skor yavaş yavaş toparlanır.

## Kredi Limiti Artırmanın Skora Etkisi
Kredi limiti artırmanın iki yönlü etkisi vardır:
- Pozitif etki: Aynı harcama miktarı daha düşük kullanım oranı anlamına gelir. Bu skoru artırır.
- Dikkat: Limit artırdıkça harcama da artarsa oran sabit kalır, etki görülmez.
- Tavsiye: Limit artışını borcu azaltmak için değil, oran dengelemek için kullanın.
- Bankalar genellikle 6-12 ay düzenli ödeme geçmişi olan müşterilere limit artışı verir.
- Limiti yüzde 50 artırmak kullanım oranını yaklaşık üçte bir oranında düşürür.
- Online bankacılık veya şubeden limit artış talebinde bulunulabilir.
- Limit artışı başvurusu kredi sorgusuna yol açabilir, kısa vadede küçük bir skor düşüşü olabilir.

## Ekstre Borcunu Azaltmanın Skora Etkisi
Ekstre borcunu azaltmak en hızlı etki yaratan adımlardan biridir:
- Toplam borcun yüzde 10 azalması limit kullanım oranını doğrudan iyileştirir.
- Yüzde 20 azalma orta riskten düşük riske geçişi sağlayabilir.
- Yüzde 50 azalma yüksek skorlarda ciddi artış sağlar.
- Borcun tamamını kapatmak mümkün değilse önce en yüksek faizli karttan başlayın.
- Kartopu yöntemi: En küçük borçtan başlayarak motivasyon kazanın.
- Çığ yöntemi: En yüksek faizli borçtan başlayarak toplam maliyeti azaltın.
- Ekstre borcunu sıfıra indirmek ödeme oranını 1'e çıkarır ve modelin en güçlü pozitif sinyalidir.

## Harcama Trendi ve Skor İlişkisi
Harcama trendinin skora etkisi önemlidir:
- Artış trendi: Son aylarda harcama artıyorsa bu risk göstergesi olarak algılanır.
- Sabit trend: En güvenli profil. Tahmin edilebilir davranış düşük risk anlamına gelir.
- Azalış trendi: Borcu kapatma çabası pozitif sinyal verir. Skor iyileşme potansiyeli yüksektir.
- 6 aylık trend modelin tahmin doğruluğunu artırır çünkü tek aylık veri anomali içerebilir.
- Mevsimsel harcama artışları geçiciyse bankalar bunu genellikle göz ardı eder.
- Sürekli artan trend 3-4 ay devam ederse risk kategorisi yükselebilir.
- NexScore'da harcama trendi Artıyor, Sabit veya Azalıyor olarak belirtilip modele aktarılır.

## Freelancer ve Serbest Çalışanlar İçin Kredi Rehberi
Serbest çalışanlar geleneksel sistemlerde dezavantajlıdır:
- Belgeleme önemli: Serbest çalışma gelirlerini vergi beyannamesi veya banka hesap hareketleriyle belgeleyin.
- Düzenli birikim: Banka hesabındaki düzenli para hareketi güvenilirlik göstergesidir.
- Kredi kartı geçmişi: Düzenli kullanım ve ödeme geçmişi maaş belgesi yokluğunu telafi eder.
- NexScore avantajı: Graf tabanlı topluluk analizi benzer profillerdeki serbest çalışanların davranışlarını da değerlendirmeye alır.
- Serbest çalışanlar için önerilen limit kullanım oranı yüzde 20-25 düzeyidir.
- Vergi levhası ve faaliyet belgesi kredi başvurularında resmi belge olarak kabul edilir.
- Muhasebeci aracılığıyla hazırlanmış gelir belgesi başvuru sürecini kolaylaştırır.
- Fatura kesen freelancer'lar bu faturaları gelir belgesi olarak kullanabilir.

## Yeni Mezun ve Öğrenciler İçin Kredi Rehberi
Kredi geçmişi sınırlı olan gençler için özel stratejiler:
- Güvenceli kredi kartıyla başlayın: Düşük limitli bir kart alın, düzenli ödeyin.
- Maaş hesabı açın: Düzenli para girişi olan banka hesabı kredi değerliliğinin ilk göstergesidir.
- Ortak kredi başvurusu: Güçlü kredi geçmişine sahip bir ebeveynle ortak başvuru yapılabilir.
- Küçük tüketici kredisi: Küçük bir krediyi düzenli ödemek temiz geçmiş oluşturmada etkilidir.
- NexScore'da topluluk grafı bu profiller için özellikle devreye girer.
- Öğrenci kredisi veya burs ödemelerini düzenli yapmak da finansal geçmiş oluşturur.
- İlk kredi kartı için mevcut bankanıza başvurun, hesap geçmişiniz avantaj sağlar.
- Küçük tutarda alışveriş yapıp her ay tam ödeme yapmak en hızlı geçmiş oluşturma yöntemidir.

## Davranışsal Topluluk Analizi (NetworkX Grafı) Nedir?
NexScore bu sorunu çözmek için NetworkX tabanlı bir Topluluk Grafı kullanır:
- Nasıl Çalışır: Sistem benzer kredi limitine sahip diğer üyelerin ağ bağlantılarını ve davranışsal ödeme benzerliklerini analiz eder.
- Koruyucu Etki: Kişisel veriniz az olsa bile benzer limit kullanan güvenli bir gruba üyeyseniz bu tespit edilir.
- Graf benzerliği limit, yaş ve ödeme davranışı üçgeniyle hesaplanır.
- 30.000 müşteri verisi üzerinden oluşturulan graf geniş bir topluluk referansı sağlar.
- Düğümler arası bağlantı yüzde 15 limit benzerliği eşiğiyle kurulur.
- Topluluk riski yüksekse bu uyarı olarak gösterilir.

## Açıklanabilir Yapay Zeka (SHAP) Nedir?
SHAP (SHapley Additive exPlanations) yapay zekanın kara kutu olmasını engeller:
- Öznitelik Katkısı: Her bir finansal değişkenin skora ne kadar etki ettiğini hesaplar.
- Yeşil barlar skoru artıran faktörleri, kırmızı barlar skoru düşüren faktörleri temsil eder.
- SHAP değeri negatifse o faktör skoru artırıyor demektir; pozitifse skoru düşürüyor.
- En güçlü SHAP faktörleri genellikle gecikme durumu, limit kullanım oranı ve ödeme oranıdır.
- SHAP değerleri kullanıcıya hangi faktörü önce düzeltmesi gerektiğini gösterir.
- SHAP grafiğindeki en uzun barı hedeflemek en hızlı skor artışını sağlar.

## Türkiye'de Kredi Başvurusu Süreci
Türkiye'de bir kredi başvurusunda bankalar şu kriterlere bakar:
- KKB Skoru (Findeks): Türkiye'nin ulusal kredi skorlama sistemi. 1-1900 skalasında değerlendirilir.
- Borç/Gelir Oranı: Aylık kredi ödemelerinin toplam gelirinizin yüzde 50'sini aşmaması beklenir.
- İstihdam durumu: Düzenli maaş alıyorsanız avantajlıdır. En az 3-6 ay çalışma süresi istenir.
- Teminat: Yüksek tutarlı kredilerde ipotek veya kefil istenebilir.
- Başvuru sıklığı: Kısa sürede çok fazla kredi başvurusu yapmak skoru olumsuz etkiler.
- Findeks raporunuzu yılda bir kez ücretsiz olarak KKB'nin resmi sitesinden alabilirsiniz.
- Kredi başvurusu reddedildiğinde bankadan yazılı ret gerekçesi isteyebilirsiniz.
- Farklı bankalar farklı kriterler kullanır; bir bankanın reddi diğerinin reddedeceği anlamına gelmez.

## Borç Yapılandırma ve Banka ile Müzakere
Borç altında ezildiğinizde bankaya gitmekten çekinmeyin:
- Yapılandırma talebi: Mevcut borcunuzu daha uzun vadeye yaymak faiz artırsa da aylık yükü azaltır.
- Faiz indirimi talebi: Uzun süreli müşteriler için bankalar zaman zaman faiz indirimi kabul eder.
- Ödeme tatili: Bazı bankalar 1-3 ay ödeme tatili tanıyabilir.
- Avukat veya finans danışmanı: Borç büyükse profesyonel destek almak mantıklıdır.
- İcra takibine düşmeden önce yapılandırma yapmak KKB kaydını daha az etkiler.
- BDDK'ya şikayet: Bankanın haksız uygulamaları varsa Bankacılık Düzenleme ve Denetleme Kurumu'na başvurabilirsiniz.
- Tüketici hakları dernekleri ücretsiz danışmanlık sağlar.

## Kredi Kartı ve Tüketici Kredisi Farkları
- Kredi kartı borcu: Döner kredi, her ay yenilenir. Yüksek faiz uygulanır. Asgari ödeme tuzağına düşmemek kritiktir.
- Tüketici kredisi: Sabit taksit, sabit vade. Daha düşük faiz. Ödeme takvimi bellidir.
- Konut kredisi: En uzun vadeli kredi türü. Sabit veya değişken faizli olabilir. İpotek gerektirir.
- Taşıt kredisi: Araç teminattır. Genellikle 12-60 ay vade.
- İhtiyaç kredisi: Teminatsız, orta vade, orta faiz. En esnek kredi türü.
- Kredi kartı borcunu tüketici kredisiyle kapatmak faiz yükünü azaltır.
- Kredi kartında asgari ödeme yapıldığında kalan borç yüksek faizle büyür.

## Yatırım ve Tasarruf ile Kredi Profili İlişkisi
- Düzenli birikim: Aylık gelirin yüzde 10-20'sini tasarruf etmek acil durum fonu oluşturur.
- Acil durum fonu: 3-6 aylık giderlerinizi karşılayacak bir fon beklenmedik ödemelerde kredi kullanımını engeller.
- Yatırım araçları: Döviz, altın, hisse senedi veya devlet tahvili enflasyona karşı koruma sağlar.
- Sigortalar: Hayat ve sağlık sigortası beklenmedik mali yüklerden korur.
- BES (Bireysel Emeklilik Sistemi) hem birikim sağlar hem de devlet katkısı sunar.
- Birikimi olan kişiler acil kredi kullanmak zorunda kalmaz, bu da kredi profilini temiz tutar.

## Enflasyon Ortamında Borç Yönetimi
- Sabit faizli borçlar enflasyonda görece avantajlıdır çünkü reel borç yükü azalır.
- Değişken faizli kredilerde merkez bankası faiz artırımı taksitleri yükseltir.
- Erken ödeme: Yüksek faiz ortamında erken kredi kapatmak önemli tasarruf sağlar.
- Kredi kartı borcunu sürekli taşımak enflasyon döneminde çok daha pahalıya mal olur.
- Fiyat artışlarını öngörerek büyük alımları planlamak borç yükünü azaltır.
- Enflasyon döneminde likit varlık tutmak ani borç ödemeleri için avantaj sağlar.

## Kredi Reddine İtiraz ve Alternatif Çözümler
- Ret gerekçesini öğrenin: Bankadan yazılı ret sebebi isteme hakkınız vardır.
- KKB raporunuzu kontrol edin: Hatalı kayıtlar varsa itiraz edebilirsiniz.
- Alternatif bankalar: Bir bankanın reddi diğerinin de reddedeceği anlamına gelmez.
- Mikro kredi kuruluşları: KOSGEB ve benzeri kurumlar KOBİ'lere özel destek sağlar.
- Kefalet sistemi: Kredi Garanti Fonu (KGF) teminat mektubu sağlayarak kredi almanızı kolaylaştırabilir.
- Dijital bankalar ve fintech şirketleri geleneksel bankalara kıyasla daha esnek değerlendirme yapabilir.
- Redden sonra 6 ay boyunca finansal profili iyileştirip yeniden başvurmak başarı şansını artırır.

## XGBoost Modeli ve Makine Öğrenimi
NexScore'un temelindeki XGBoost modeli hakkında:
- XGBoost: Finansal risk modellemede dünya genelinde en çok kullanılan algoritmalardan biridir.
- Eğitim verisi: 30.000 müşteri kaydı, 23 özellik ve ikili hedef değişken.
- Özellik mühendisliği: Limit kullanım oranı, ödeme oranı, toplam gecikme ve kalan borç gibi türetilmiş özellikler eklenir.
- SHAP entegrasyonu: Model tahminleri SHAP kütüphanesiyle açıklanabilir hale getirilir.
- Model çıktısı: 0-1 arası temerrüt olasılığı 1000 puan skalasına dönüştürülür.

## Agentic AI Mimarisi ve LangGraph
NexScore'un çok ajanlı yapısı:
- LangGraph ile orkestre edilen 4 özerk ajan sıralı çalışır.
- Veri Doğrulama Ajanı: Kullanıcı girişlerinin tutarlılığını kontrol eder.
- Graf Analiz Ajanı: Kullanıcıyı topluluk grafiyle karşılaştırır.
- Skor Hesaplama Ajanı: XGBoost modelini çalıştırır ve SHAP değerlerini hesaplar.
- Gemini Açıklama Ajanı: Tüm çıktıları alıp kişiselleştirilmiş rapor ve senaryo simülasyonu üretir.
- Ajanlar arası veri akışı LangGraph StateGraph ile yönetilir.
- Veri Doğrulama Ajanı sorun bulursa süreç başa döner.

## Dinamik Senaryo Simülatörü Nedir?
Kullanıcıların "Ya şöyle yapsaydım?" sorularına yanıt veren modül:
- Gerçek Zamanlı Simülasyon: XGBoost modelini yeni verilerle tekrar çalıştırarak skor değişimini hesaplar.
- RAG Desteği: Yanıtlar finansal bilgi bankasındaki gerçek yönergelere dayanır, halüsinasyon riski minimumdur.
- Simülatör hem sayısal tahmin hem de açıklama üretir.
- Senaryo soruları Türkçe doğal dilde sorulabilir.
- Limit artışı, borç azaltma, gecikme kapatma gibi senaryolar simüle edilebilir.