# 🗺️ Rotamız Türkiye: 10 Şehir, 10 Hikaye

Rotamız Türkiye; Türkiye'nin zengin kültürel mirasını, tarihi mekanlarını ve eşsiz lezzetlerini keşfetmenizi sağlayan, aynı zamanda seyahatlerinizi ölümsüzleştiren interaktif ve dinamik bir Python masaüstü uygulamasıdır. Proje; Amasya'dan Trabzon'a, Mardin'den İzmir'e kadar uzanan 10 özel şehrin hikayelerini, gelişmiş galeri modüllerini ve anı yönetim sistemini bir arada sunar.

## ✨ Öne Çıkan Özellikler

* **📍 İnteraktif Şehir Keşfi:** Belirlenen 10 şehre ait kapsamlı tarihi bilgiler, gezilecek yerler ve yöresel mutfak detayları.
* **📸 Gelişmiş Multimedya & Galeri Modülü:** * **Fotoğraf Yükleme:** Cihazınızdan uygulamaya yeni seyahat fotoğrafları aktarabilme.
  * **Anlık Kamera Entegrasyonu:** Uygulama içerisinden doğrudan kamera ile fotoğraf çekip galeriye dinamik olarak kaydedebilme.
* **📖 Gezilerim ve Anılarım Pencereleri:** Kullanıcıların kendi seyahat rotalarını, gezi planlarını, hikayelerini ve kişisel seyahat notlarını kaydedip organize edebileceği özel pencereler.
* **📊 Veri Yönetimi ve Raporlama:** SQLite tabanlı yerel veritabanı mimarisi ve kaydedilen tüm anı/gezi verilerinin PDF veya Excel formatında (`Anılarım.pdf`, `Gezilerim.pdf`, `Anılarım.xlsx`) dışa aktarılabilmesi.
* **⭐ Favoriler Sistemi:** Beğenilen seyahat noktalarının ve mekanların favorilere eklenerek `favorites.json` üzerinde dinamik olarak takibi.
* **🔐 Güvenli Giriş Sistemi:** Kullanıcı tabanlı oturum açma (`login_page`) mekanizması.

## 🛠️ Kullanılan Teknolojiler

* **Dil:** Python
* **Arayüz Tasarımı:** PyQt / PySide (Dinamik pencereler, kamera entegrasyonu ve UI bileşenleri)
* **Kamera ve Multimedya:** OpenCV / PyQt Multimedia (Anlık fotoğraf çekimi ve görsel işleme için)
* **Veritabanı:** SQLite3 (`database.db`)
* **Veri Formatları:** JSON (Favoriler yönetimi), XLSX (Excel raporlama)
* **Dışa Aktarma Modülleri:** FPDF / ReportLab (Anı ve gezi dökümlerini PDF'e dönüştürmek için)

## 📁 Proje Yapısı

```text
├── assets/                  # Genel tasarım ve galeri görselleri
├── database/                # SQLite veritabanı dosyaları ve DB scriptleri
├── images/                  # 10 şehre ait (Amasya, Antalya, Mardin...) alt klasörler ve görseller
├── ui/                      # Uygulamanın tüm arayüz sayfaları
│   ├── login_page.py        # Güvenli giriş ekranı
│   ├── main_window.py       # Ana pencere yönetimi
│   ├── gallery_page.py      # Kamera ve fotoğraf yükleme modülü
│   ├── memories_page.py     # Anılarım penceresi
│   ├── trips_page.py        # Gezilerim penceresi
│   └── ...                  # Diğer alt sayfalar (Harita, Yemekler, Tarih vb.)
├── main.py                  # Uygulamanın ana giriş noktası (Entry Point)
├── update_history.py        # Geçmiş güncellemeleri yöneten script
└── README.md                # Proje tanıtım dökümanı
