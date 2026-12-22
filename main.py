import time
from collections import deque

# --- DARBOĞAZ ÇÖZÜM MİMARİSİ ---
# 1. Kuyruk (Queue - FIFO): Eşzamanlı gelen yüksek hacimli ceza sorgularını sıraya alarak bellek taşmasını önler.
# 2. Yığın (Stack - LIFO): Üretilen itiraz taslaklarını geçmişte tutar, kullanıcının son taslağa hızla dönmesini sağlar.
# 3. Önbellek (Cache): Aynı kanun maddesi için tekrar tekrar LLM çağrısı yapılmasını (API gecikme/maliyet darboğazı) engeller.

class TrafikCezasiAsistani:
    def __init__(self):
        self.ceza_kuyrugu = deque()      # Queue (FIFO) yapısı
        self.dilekce_yigini = []         # Stack (LIFO) yapısı
        self.llm_onbellek = {}           # LLM Darboğazı için Cache mekanizması

    def ceza_ekle(self, ceza_id, plaka, konum, saat, kanun_maddesi, konum_uyumlu_mu):
        """Gelen ceza verisini doğrudan işlemek yerine darboğaz oluşmaması için kuyruğa ekler."""
        ceza_verisi = {
            "id": ceza_id,
            "plaka": plaka,
            "konum": konum,
            "saat": saat,
            "madde": kanun_maddesi,
            "konum_uyumlu": konum_uyumlu_mu
        }
        self.ceza_kuyrugu.append(ceza_verisi)
        print(f"[KUYRUK] Ceza #{ceza_id} işlenmek üzere sıraya alındı. (Bekleyen: {len(self.ceza_kuyrugu)})")

    def suphe_skoru_hesapla(self, ceza):
        """İstatistiki karar ağacı / kural tabanlı anomali skoru üretir."""
        skor = 15
        if not ceza["konum_uyumlu"]:
            skor += 70  # Konum ve zaman tutarsızlığı yüksek anomali yaratır
        return min(skor, 100)

    def llm_dilekce_uret(self, ceza, suphe_skoru):
        """LLM gecikme ve token darboğazını önlemek için önce önbelleği (Cache) kontrol eder."""
        madde = ceza["madde"]
        
        if madde in self.llm_onbellek:
            print(f"[CACHE HIT] '{madde}' maddesi için hazır şablon önbellekten getirildi (0.01 sn).")
            sablon = self.llm_onbellek[madde]
        else:
            print(f"[LLM API] '{madde}' maddesi için LLM çalıştırılıyor...")
            time.sleep(0.5)  # LLM yanıt gecikmesi simülasyonu
            sablon = f"{madde} sayılı trafik cezasına ilişkin konum ve zaman tutarsızlığı itiraz dilekçesi."
            self.llm_onbellek[madde] = sablon

        dilekce = f"--- İTİRAZ DİLEKÇESİ TASLAĞI (Şüphe Skoru: %{suphe_skoru}) ---\nPlaka: {ceza['plaka']} | Konum: {ceza['konum']}\nİçerik: {sablon}\n"
        
        # Üretilen taslağı LIFO (Son Giren İlk Çıkar) mantığıyla yığına (Stack) ekle
        self.dilekce_yigini.append(dilekce)
        return dilekce

    def kuyrugu_isle(self):
        """Kuyruktaki cezaları sırayla (FIFO) eritir."""
        while self.ceza_kuyrugu:
            aktif_ceza = self.ceza_kuyrugu.popleft()
            skor = self.suphe_skoru_hesapla(aktif_ceza)
            print(f"\n[İŞLENİYOR] Ceza #{aktif_ceza['id']} -> Şüphe Skoru: %{skor}")
            
            if skor >= 70:
                self.llm_dilekce_uret(aktif_ceza, skor)
            else:
                print("[NORMAL] Şüphe skoru düşük, LLM katmanı tetiklenmedi.")

    def son_dilekceyi_goster(self):
        """Yığının (Stack) en üstündeki en güncel dilekçeyi getirir."""
        if self.dilekce_yigini:
            print("\n[YIĞIN - SON TASLAK]:")
            print(self.dilekce_yigini[-1])

# --- TEST SENARYOLARI ---
if __name__ == "__main__":
    asistan = TrafikCezasiAsistani()

    # TC-01: Normal Ceza
    asistan.ceza_ekle(101, "34 ABC 123", "Kadıköy", "14:20", "61/1-a", konum_uyumlu_mu=True)
    # TC-02: Şüpheli Ceza (LLM tetiklenir ve önbelleğe alınır)
    asistan.ceza_ekle(102, "34 XYZ 789", "Kavacık", "03:15", "51/2-a", konum_uyumlu_mu=False)
    # TC-03: Aynı kanun maddesinden ikinci şüpheli ceza (LLM darboğazı Cache ile aşılır)
    asistan.ceza_ekle(103, "34 DEF 456", "Beşiktaş", "04:40", "51/2-a", konum_uyumlu_mu=False)

    asistan.kuyrugu_isle()
    asistan.son_dilekceyi_goster()
