import csv
import random

# Tekrarlanabilir sonuçlar için sabit tohum (seed)
random.seed(42)

bolgeler_normal = ["Kadıköy", "Beşiktaş", "Şişli", "Üsküdar", "Ataşehir", "Kavacık", "Bakırköy", "Beylikdüzü"]
bolgeler_dis = ["Ankara", "İzmir", "Bursa", "Antalya", "Edirne", "Konya", "Trabzon", "Adana"]
maddeler = ["51/2-a", "51/2-b", "61/1-a", "47/1-b", "51/2-c"]

with open("trafik_cezalari.csv", mode="w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["ceza_id", "plaka", "ceza_konumu", "olagan_bolge", "saat", "kanun_maddesi", "eds_fotografi_var", "konum_uyumlu", "gece_saati_mi", "supheli_mi"])

    for i in range(1, 501):
        ceza_id = 1000 + i
        plaka = f"34 {random.choice(['ABC', 'XYZ', 'KLM', 'DEF'])} {random.randint(100, 999)}"
        madde = random.choice(maddeler)
        
        # %35 ihtimalle şüpheli (anomali) kayıt üret
        if random.random() < 0.35:
            konum = random.choice(bolgeler_dis)
            olagan = "İstanbul"
            saat = f"0{random.randint(1, 4)}:{random.randint(10, 59)}"
            eds = 0
            konum_uyumlu = 0
            gece = 1
            supheli = 1
        else:
            konum = random.choice(bolgeler_normal)
            olagan = konum
            saat = f"{random.randint(8, 22):02d}:{random.randint(10, 59)}"
            eds = 1
            konum_uyumlu = 1
            gece = 0
            supheli = 0

        writer.writerow([ceza_id, plaka, konum, olagan, saat, madde, eds, konum_uyumlu, gece, supheli])

print("500 satırlık 'trafik_cezalari.csv' başarıyla oluşturuldu!")
