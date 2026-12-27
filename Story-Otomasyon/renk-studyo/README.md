# Ariya Renk Stüdyosu

MP4 ve MOV videoların renklerini bilgisayarında düzenle. Altı görünümden birini seç, ayarları değiştir ve sonucu orijinal görüntüyle yan yana karşılaştır. Kendi görünümlerini kaydedebilir, sonraki videolara otomatik uygulayabilirsin.

## Windows'ta çalıştırma

1. Python 3.10 veya üstünü ve FFmpeg'i kur. `pythonw.exe` ve `ffmpeg.exe` komutlarının PATH üzerinden erişilebilir olduğundan emin ol. FFmpeg derlemesi `libx264` ve `lut3d` desteği içermeli.
2. Bu klasörün tamamını indir. **Renk Studyosu.cmd** dosyasına çift tıkla. Alternatif olarak bu klasörde `python renk-studyo/studio.py` komutunu çalıştır.
3. Tarayıcıda [yerel stüdyo](http://127.0.0.1:8731/) açıldığında **Video aç** ile bir dosya seç veya videoyu pencereye sürükle.

İstersen bu klasöre kendi `demo.mp4` dosyanı koyabilirsin. Stüdyo açılışta bu videoyu Ferah Story görünümüyle gösterir. Otomatik uygulama açıksa kayıtlı ayarların önceliklidir.

## Düzenleme ve çıktı

- **Etki** ile görünümün yoğunluğunu değiştir. Bir ayarı sıfırlamak için adına çift tıkla.
- **K** ile karşılaştırmayı aç ve ortadaki çizgiyi sürükle. Boşluk tuşu oynatmayı, ok tuşları kare geçişlerini kontrol eder.
- **Görünümü kaydet** ile bir renk paketi oluştur. **Otomatik uygula** açıkken en son ayarların yeni videolarda kullanılır.
- **Dışa aktar** ile H.264 MP4 veya 33×33×33 boyutunda bir `.cube` renk tablosu oluştur. Çıktılar `Renk-Ciktilari` klasörüne kaydedilir. Ön izleme sessizde olsa da kaynakta ses varsa MP4'e eklenir.

Ariya Sinematik görünümü, Lumetri değerlerinin ve RGB eğrisinin görsel yaklaşımıdır. Renk kontrolleri SDR videolar için tasarlanmıştır.

## Yerel dosyalar

Stüdyo yalnızca bu bilgisayarda çalışır. İçe aktarılan dosyaların geçici kopyaları ve kayıtlı görünümler `renk-studyo/runtime` içinde tutulur. Tarayıcı sekmeleri kapatıldıktan yaklaşık 30 dakika sonra sunucu kapanır ve geçici kopyaları temizler. Kayıtlı görünümler korunur. Kaynak video ve kişisel ayarlar bu pakete dahil değildir.
