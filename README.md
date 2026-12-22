TRAFIK CEZASI DOGRULAMA VE ITIRAZ ASISTANI - VIZE PROJE RAPORU

1. Analiz Raporu (Giris ve Amac)
Suruculere yazilan trafik cezalarinin gecmis surus verileriyle ve konum bilgileriyle uyumlu olup olmadigini kontrol eden, hatali veya supheli durumlarda ise Buyuk Dil Modeli (LLM) destegiyle otomatik itiraz dilekcesi taslagi olusturan bir karar destek sistemidir.

2. Sistem Gereksinimleri
* Surucu, ceza bilgilerini (tarih, saat, konum, ceza maddesi) sisteme girebilmelidir.
* Istatistiki model (Lojistik Regresyon / Karar Agaclari), cezanin tutarsizlik oranini hesaplayarak "Supha Skoru" uretmelidir.
* Suphe skoru yuksek olan cezalar icin LLM katmani otomatik dilekce taslagi cikarmalidir.

3. Fonksiyonel Gereksinimler
* FR-01: Kullanici ceza detaylarini sisteme kaydeder.
* FR-02: Sistem, konum ve zaman uyumsuzluguna gore ceza icin %0-%100 arasi anomali skoru hesaplar.
* FR-03: Suphe skoru %70'i gecen cezalar icin LLM ilgili kanun maddesine gore itiraz metni uretir.

4. Kullanim Senaryosu (Use Case)
* Aktor: Surucu (Kullanici)
* Senaryo: Surucu hatali oldugunu dusundugu cezayi sisteme girer -> Sistem gecmis verilerle karsilastirip suphe skoru uretir -> Skor yuksekse LLM itiraz dilekcesi hazirlar -> Sonuc ekranda gosterilir.

5. Test Senaryolari (Test Cases)
* TC-01 (Normal Ceza): Dogru kesilen ceza girilir -> Suphe skoru dusuk cikar, LLM calismaz.
* TC-02 (Supheli Ceza): Konumla uyusmayan ceza girilir -> Suphe skoru yuksek cikar, LLM dilekce uretir.

## 6. Sistem Darboğazları (Bottlenecks), Veri Yapıları ve Çözüm Mimarisi

Projenin yüksek veri hacmi ve LLM sorguları altında performans kaybı yaşamaması için kod mimarisinde aşağıdaki darboğazlar tespit edilmiş ve veri yapılarıyla çözülmüştür:

* **Eşzamanlı Veri Yığılması Darboğazı -> Kuyruk (Queue - FIFO) Çözümü:** Çok sayıda trafik cezası verisi aynı anda sisteme girdiğinde bellek ve işlemci kilitlenmesini önlemek amacıyla veriler `collections.deque` tabanlı bir kuyruk yapısına alınarak sırayla (First-In, First-Out) işlenir.
* **LLM Gecikme ve Token Maliyeti Darboğazı -> Önbellekleme (Caching) Çözümü:** Şüphe skoru %70'i geçen her ceza için LLM API'sine sıfırdan istek atmak yüksek yanıt süresine (latency) yol açar. Aynı trafik kanunu maddeleri için üretilen hukuki taslaklar sözlük (hash map) tabanlı önbellekte tutularak tekrar eden sorgularda sıfıra yakın gecikmeyle yanıt verilir.
* **Taslak Yönetimi ve Geri Alma İhtiyacı -> Yığın (Stack - LIFO) Çözümü:** Kullanıcının ürettiği son itiraz dilekçelerine anında erişebilmesi ve önceki taslaklara geri dönebilmesi için üretilen çıktılar yığın (Last-In, First-Out) veri yapısında saklanır.

## 7. Veri Seti ve Makine Öğrenmesi Modeli (Final Güncellemesi)

* **Veri Seti (`trafik_cezalari.csv` & `veri_uret.py`):** KVKK kısıtlamaları nedeniyle gerçek plaka verileri yerine; EDS fotoğraf varlığı, konum uyumluluğu ve gece saati değişkenlerini barındıran 200 satırlık sentetik veri seti kullanılmıştır.
* **Karar Ağacı Modeli (`DecisionTreeClassifier`):** Veri seti %80 eğitim ve %20 test olarak bölünerek eğitilmiştir. Gelen her yeni ceza kaydı için anomali olasılığı hesaplanır; yalnızca %70 üzeri şüphe skoru alan kayıtlar LLM katmanına aktarılarak token ve maliyet tasarrufu sağlanır.
