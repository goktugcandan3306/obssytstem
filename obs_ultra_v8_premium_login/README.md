# OBS Pro v3 - Profesyonel Flask Öğrenci Bilgi Sistemi

Bu proje Python Flask ile geliştirilmiş profesyonel görünümlü basit OBS sistemidir.

## Kullanılan Teknolojiler

- Python
- Flask
- SQLite
- HTML
- CSS
- Chart.js

## Paneller

### Öğrenci Paneli
- Aldığı dersleri görüntüler.
- Vize, final, proje ve sunum notlarını görür.
- Devamsızlık bilgisini görür.
- Ortalama ve harf notunu görür.
- Grafiklerle başarı analizini inceler.

### Akademisyen Paneli
- Verdiği dersleri görüntüler.
- Derslere kayıtlı öğrencileri görüntüler.
- Öğrencilerin vize, final, proje, sunum ve devamsızlık bilgilerini günceller.
- Öğrencinin ders sayfasını görüntüler.

### Admin Paneli
- Öğrenci ekler.
- Akademisyen ekler.
- Ders ekler.
- Dersi akademisyene atar.
- Öğrenciyi derse kaydeder.
- Sistem istatistiklerini grafikle görüntüler.

## Ortalama Formülü

- Vize: %30
- Final: %40
- Proje: %20
- Sunum: %10

## Harf Notu Sistemi

- 90-100: AA
- 85-89: BA
- 80-84: BB
- 75-79: CB
- 70-74: CC
- 60-69: DC
- 50-59: DD
- 0-49: FF

## Kurulum

```bash
pip install flask werkzeug
python app.py
```

Tarayıcı:

```text
http://127.0.0.1:5000/login
```

## Demo Girişleri

Admin: admin / 1234  
Hoca: hoca / 1234  
Öğrenci: ogrenci / 1234


## v4 Güncellemesi

- Sidebar menüleri gerçek sayfalara ayrıldı.
- Admin Dashboard, Kullanıcı Yönetimi ve Ders Atama bölümleri ayrı ayrı tıklanabilir hale getirildi.
- Kullanıcı listeleri eklendi.
- Ders kayıt listeleri eklendi.
- Dashboard hızlı işlem kartları aktif linklere dönüştürüldü.


## OBS Ultra v5 Final

Bu final sürümünde eklenenler:

- Daha premium ve profesyonel arayüz
- Admin dashboard güçlendirildi
- Kullanıcı yönetiminde öğrenci/akademisyen silme
- Ders atama ekranında ders ve ders kaydı silme
- Aynı öğrencinin aynı derse tekrar kaydedilmesi engellendi
- Sidebar, kartlar ve tablolar daha profesyonel hale getirildi
- Final demosu için daha etkileyici sunum düzeni oluşturuldu


## OBS Ultra v7 Enhanced

Eklenen geliştirmeler:

- Premium animasyonlu login ekranı
- Dark / Light mode tema butonu
- Admin kullanıcı ve ders tablolarında arama filtreleme
- Öğrenci transcript / PDF çıktısı
- Öğrenci profil aksiyonları
- Daha profesyonel dashboard görünümü
- Demo sunumuna daha uygun final tasarım


## OBS Ultra v8 Premium Login

- Giriş ekranı yeniden tasarlandı.
- Kart yerleşimi düzeltildi.
- Daha profesyonel glassmorphism görünüm eklendi.
- Geniş ekranlarda daha dengeli layout sağlandı.
- Mobil uyumluluk iyileştirildi.
