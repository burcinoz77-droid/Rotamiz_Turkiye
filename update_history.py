"""
update_history.py
Projenin ANA klasörüne koy (database/ klasörünün yanına) ve bir kere çalıştır.
Sadece cities tablosundaki history sütununu günceller, başka hiçbir şeye dokunmaz.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database", "database.db")

HISTORIES = {
    "İstanbul": """İstanbul'un tarihi, M.Ö. 660 yılında Megaralı kolonicilerin Sarayburnu yarımadasına yerleşmesiyle başlar. Antik kaynaklar şehrin kuruluşunu efsanevi kral Byzas'a bağlar; bu nedenle şehir ilk dönemde "Byzantion" adıyla anılmıştır. Boğaz'ın her iki kıtayı birbirine bağlayan stratejik konumu, Byzantion'u kısa sürede Karadeniz ticaretinin vazgeçilmez bir merkezi hâline getirmiştir.

M.S. 330 yılında Roma İmparatoru I. Constantinus şehri yeniden kurar ve imparatorluğun başkenti ilan eder. "Konstantinopolis" adını alan şehir, surları, anıtsal meydanları ve görkemli kiliseleriyle antik dünyanın en büyük kentlerinden biri olur. Bizans döneminde inşa edilen Ayasofya, 537 yılında tamamlanarak yüzyıllarca dünyanın en büyük kilisesi unvanını taşır.

Orta Çağ boyunca Konstantinopolis, doğu ile batı arasındaki ticaret yollarının kavşak noktasında bir medeniyet merkezi olarak parlar. Haçlı Seferleri döneminde 1204'te Latin işgaline uğrar; ancak 1261'de Bizans yönetimi yeniden kurulur. Şehir, Osmanlı kuşatmalarına karşı asırlarca direnir.

29 Mayıs 1453'te Sultan II. Mehmed komutasındaki Osmanlı ordusu şehri fetheder. Bu tarih, Orta Çağ'ın sembolik sonu kabul edilir. Fatih Sultan Mehmed, şehri Osmanlı İmparatorluğu'nun başkenti yapar; Ayasofya camiye dönüştürülür, yeni camiler, hanlar ve çarşılar inşa edilir. Kapalıçarşı ve Topkapı Sarayı bu dönemin en önemli eserleri arasındadır.

16. ve 17. yüzyıllarda İstanbul, üç kıtaya yayılan imparatorluğun kalbi olarak dünyanın en kalabalık ve en zengin şehirlerinden biri hâline gelir. Mimar Sinan'ın eserleri — başta Süleymaniye Camii olmak üzere — şehrin siluetini sonsuza dek şekillendirir.

19. yüzyılda Tanzimat reformlarıyla birlikte şehir hızla modernleşir; Avrupa tarzı binalar, tren hatları ve telgraf sistemi hayata geçirilir. Birinci Dünya Savaşı'nın ardından İtilaf kuvvetleri tarafından işgal edilen İstanbul, Kurtuluş Savaşı'nın zaferle sonuçlanmasının ardından 1923'te Ankara'nın başkent ilan edilmesiyle idari merkez konumunu yitirir; ancak ekonomik ve kültürel ağırlığını her zaman korur.

Cumhuriyet döneminde İstanbul, Türkiye'nin en büyük sanayi, ticaret ve finans merkezi olarak büyümesini sürdürür. Bugün 15 milyonu aşan nüfusuyla Avrupa'nın en kalabalık şehri olan İstanbul; tarihi yarımada, Boğaz kıyıları, kozmopolit semtleri ve dünyanın sayılı müzeleriyle hem geçmişin hem de geleceğin şehridir.""",

    "Trabzon": """Trabzon'un bilinen tarihi M.Ö. 8. yüzyıla, Miletli denizcilerin Karadeniz kıyısına kurduğu "Trapezus" kolonisine dayanır. Sözcüğün Türkçeye "Trabzon" olarak geçmesini sağlayan bu isim, şehrin kurulduğu yamuk dört kenarlı düzlüğü — yani trapezi — tanımlar. Zengin ormanlar, verimli kıyı ovaları ve Karadeniz ticaretindeki stratejik konumu, şehri antik dönemden itibaren önemli kılar.

Roma hâkimiyeti döneminde Trabzon, Pontus eyaletinin önde gelen liman kenti olarak gelişir. Anadolu'yu İran'a bağlayan İpek Yolu'nun Karadeniz ayağı üzerinde yer alması, şehre büyük ticari canlılık kazandırır. Erken Hristiyanlık döneminde Ayasofya Kilisesi inşa edilir; bu yapı, asırlarca Pontuslu Rumların ibadet merkezi olarak hizmet verir.

1204'te İstanbul'un Haçlılar tarafından ele geçirilmesi üzerine Bizans hanedanının bir kolu buraya sığınarak Trabzon İmparatorluğu'nu kurar. Komnenoslar hanedanının yönetimindeki bu devlet, İpek Yolu ticaretinden elde ettiği gelirlerle görkemli bir kültür ve sanat ortamı yaratır. Ayasofya'nın fresklerle bezenmiş mozaikleri bu dönemin en parlak miraslarındandır. Trabzon İmparatorluğu, 1461 yılına dek varlığını sürdürür.

1461'de Fatih Sultan Mehmed şehri Osmanlı topraklarına katar. Osmanlı döneminde Trabzon, doğuya açılan önemli bir ticaret ve askeri üs olma özelliğini korur. 16. yüzyılda şehzadelerin sancak beyliği yaptığı bu kentte, ileride tahta çıkacak pek çok Osmanlı padişahı yetişir — en ünlüsü Yavuz Sultan Selim'dir.

19. yüzyılda Osmanlı'nın modernleşme sürecinde Trabzon, Karadeniz'in en gelişmiş liman kentlerinden biri hâline gelir; Rus, İran ve Avrupa tüccarlarının buluşma noktasına dönüşür. Birinci Dünya Savaşı sırasında kısa süreliğine Rus işgaline uğrayan şehir, 1916-1918 yılları arasında Rus idaresinde kalır.

Cumhuriyet döneminde Trabzon, Doğu Karadeniz'in ekonomik merkezi olarak konumunu pekiştirir. Fındık bahçeleri, çay tarlaları ve balıkçılık ekonominin temel direğini oluştururken şehir, eğitim ve kültür alanında da önemli bir merkeze dönüşür. Sümela Manastırı, Uzungöl ve Boztepe gibi doğal ve tarihi güzellikleriyle Trabzon, Türkiye'nin en çok ziyaret edilen şehirlerinden biri olmaya devam etmektedir.""",

    "Antalya": """Antalya'nın tarihi, M.Ö. 2. yüzyılda Bergama Krallığı'nın hükümdarı II. Attalos'un emriyle kurulan "Attaleia" kentine dayanır. Kral, Akdeniz'in berrak sularına bakan bu korunaklı koyu, filosuna üs ve kışlık liman olarak seçmiştir. Doğal körfezi, verimli ovası ve ılıman iklimi, şehrin kısa sürede büyümesini sağlar.

M.Ö. 133'te Bergama Krallığı'nın Roma'ya bırakılmasıyla birlikte Attaleia de Roma'nın bir parçası olur. Roma döneminde şehir, Pamfilya bölgesinin en önemli ticaret ve yönetim merkezi hâline gelir. Hadrian Kapısı, M.S. 130 yılında İmparator Hadrianus'un ziyareti onuruna inşa edilmiş olup günümüze mükemmel biçimde ulaşmıştır. Antik liman ise o dönemden bu yana aralıksız kullanılan ender limanlardan biridir.

Bizans döneminde Antalya önemli bir piskoposluk merkezi olur; şehir surları güçlendirilir, kiliseler ve anıtsal yapılar inşa edilir. Yivli Minare Camii'nin temelini oluşturan yapı da bu dönemde bir Bizans kilisesi olarak hayata geçirilmiştir. 7. yüzyıldan itibaren Arap akınlarına sahne olan şehir, surları sayesinde varlığını korur.

1207'de Selçuklu Sultanı I. Gıyaseddin Keyhüsrev şehri fetheder. Türk hâkimiyetiyle birlikte şehrin adı "Antalya"ya dönüşür. Selçuklular döneminde Yivli Minare inşa edilir; şehir, Akdeniz ticaretinde Selçuklu'nun en işlek kapısı olur. 14. yüzyılda Hamitoğulları Beyliği'nin idaresine geçen Antalya, 1391'de Osmanlı topraklarına katılır.

Osmanlı döneminde Antalya, görece sakin bir taşra kenti görünümü çizer; ancak limandaki ticari faaliyetler hiç durmaz. 19. yüzyılda artan Avrupalı seyyahların ilgisiyle şehrin antik kalıntıları ve doğal güzellikleri dünyaya tanıtılır.

Cumhuriyet'in ilk dönemlerinde küçük bir liman kenti olan Antalya, 1970'lerden itibaren turizmin lokomotifi hâline gelir. Bugün yılda 15 milyonu aşan turist ağırlayan şehir, Türkiye'nin turizm başkenti olarak anılmaktadır. Kaleiçi'nin tarihi dokusu, Düden ve Manavgat şelaleleri, antik Side ve Perge harabeleriyle Antalya; tarihin ve doğanın iç içe geçtiği eşsiz bir açık hava müzesidir.""",

    "Mardin": """Mardin, Mezopotamya ovasına hâkim bir kaya kütlesi üzerinde kurulu olmasıyla Türkiye'nin en özgün kentlerinden biridir. Şehrin tarihi, M.Ö. 4. binyıla — yani yazının icadından önceki çağlara — uzanmaktadır. Dicle Nehri'ne yakınlığı ve Mezopotamya ile Anadolu arasındaki kervan yolları üzerindeki konumu, Mardin'i tarih boyunca stratejik bir nokta hâline getirmiştir.

Asur, Babil ve Pers hâkimiyetlerinin ardından M.Ö. 4. yüzyılda Büyük İskender'in seferlerine sahne olan bölge, daha sonra Selevkos Krallığı'nın parçası olur. Roma ve Bizans dönemlerinde şehir, sınır bölgesinin önemli bir kalesi işlevi görür. Erken Hristiyanlık döneminde Süryani Hristiyanlar bölgeye yerleşerek manastırlar ve kiliseler inşa eder; bu yapıların bir kısmı günümüzde hâlâ ayaktadır.

5. yüzyılda inşa edilen Deyrulzafaran Manastırı — "Safran Manastırı" — Süryani Ortodoks Kilisesi'nin yüzyıllarca patrikhane merkezi olarak hizmet vermiştir. Bu manastır, Hristiyanlığın en eski ibadet mekânlarından biri olma özelliğini korumaktadır.

7. yüzyılda İslam'ın yayılmasıyla birlikte Mardin, Arap hâkimiyetine girer. Hamdaniler, Mervaniler ve ardından Selçuklular şehri yönetir. 12.-13. yüzyıllarda Artuklular döneminde Mardin altın çağını yaşar; sarı taştan örülmüş görkemli medreseler, camiler ve hanlar bu dönemde inşa edilir. Kasımiye ve Zinciriye medreseleri Artuklu mimarisinin şaheserleri arasında yer alır.

Moğol istilalarına direnen Mardin, 14. yüzyılda Karakoyunlu ve Akkoyunlu hâkimiyetlerine girer. 1517'de Osmanlı topraklarına katılan şehir, Osmanlı döneminde de ticari ve kültürel canlılığını korur. Müslümanlar, Süryani Hristiyanlar, Ermeniler ve Kürtlerin bir arada yaşadığı şehir, çok kültürlü yapısıyla bölgenin en renkli mozaiği olmayı sürdürür.

Cumhuriyet döneminde Mardin, güneydoğunun önemli bir kültür ve eğitim merkezi olarak gelişir. 2000'li yıllarda başlayan restorasyon çalışmalarıyla tarihi dokusunu büyük ölçüde koruyan şehir, 2014'te UNESCO Dünya Mirası Geçici Listesi'ne alınmıştır. Sarı taş evlerin yamaçlara dizildiği silueti, tarihi çarşısı ve manastırlarıyla Mardin; zaman içinde donmuş bir medeniyet hazinesidir."""
}

def update_histories():
    if not os.path.exists(DB_PATH):
        print(f"HATA: Veritabanı bulunamadı: {DB_PATH}")
        print("Bu script'i projenin ANA klasörüne koyduğundan emin ol.")
        return

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    updated = 0
    for city_name, history_text in HISTORIES.items():
        c.execute("UPDATE cities SET history = ? WHERE name = ?", (history_text, city_name))
        if c.rowcount > 0:
            print(f"✓ {city_name} güncellendi.")
            updated += 1
        else:
            print(f"✗ {city_name} bulunamadı — veritabanındaki isimle eşleşmiyor olabilir.")

    conn.commit()
    conn.close()
    print(f"\nToplam {updated} şehir güncellendi. Veritabanı bozulmadı.")

if __name__ == "__main__":
    update_histories()