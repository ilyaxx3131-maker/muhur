# Mühür ve Story otomasyonu

## Ne yapmak istiyoruz?

Dr. Kord kliniğinde geçen bir iş gününü beş ayrı dikey Story ile anlatmak istiyoruz. İzleyen kişi bir Story’yi tek başına açtığında anlamlı bir an görmeli. Arka arkaya dokunduğunda ise aynı kurgunun içinde kalmalı. İlk kontrolümüz şu sorudur. Bir klibin son karesi ile diğerinin ilk karesini yan yana koyunca göz nereye gidiyor?

Otomasyon tekrar eden işleri üstlenir. Hangi bakışı tutacağımıza, ritmin nerede değişeceğine ve rengin ne kadar ileri gideceğine görüntüye bakarak karar veririz. Son renk kararı kullanıcıda kalır. Mühür bu yüzden var.

## Buraya nasıl geldik?

1. **İlk Reels.** Referansımız kullanıcının kendi çektiği sade diş çekimi videosuydu. Anestezi altında yapılan ilk ameliyatın hazırlığını ve ekibin duygusunu anlatırken yaklaşık 17 saniyelik müzikli bir kurgu denedik. Kameranın ekranı ve hemşirenin gülüşü önemliydi. Kameraman yer değiştiriyorsa hareketini tamamlayacak kadar süre bırakmak gerektiğini gördük.
2. **Ritmi aradık.** Bas öncesinde kısa bir siyah boşluk, tekrar eden müzik bölümleri ve yankı denedik. Tekrar noktasında yarım kalan bir vokal duyulunca müziği ayrı dinledik. Bu deneyden kalan alışkanlık, sorunlu bölümü tek başına kontrol etmek. Her videoya siyah kesme ya da yankı eklemiyoruz.
3. **Kapanışı sadeleştirdik.** Hemşirenin gülüşünü logonun gülüş çizgisiyle eşleştirme fikrini, parlamayı ve kararmayı değerlendirdik. Siyah logo çıkışından vazgeçtik. İfadeyi kesmemek ve hareketi dondurmamak öncelik kazandı. Premiere’de sonradan müdahale edilebilmesi için kaynak ve katmanları ayırmayı benimsedik.
4. **Farsça Story.** İranlı izleyici için sağdan sola yazılan “یک روز کاری در کلینیک دندانپزشکی دکتر کرد” başlığını ve daktilo sesini denedik. Tek Story’de iyi çalışan bir efektin beş kez tekrarlanınca müzikle yarışabileceğini fark ettik. Logo için önce #6194a6 ve beyaz kontür denendi. Serideki son tercih sol üstte sade siyah logo.
5. **Beş parçalık seri.** B Yekan’dan sonra açılış ve kapanış için B Lotus Bold seçildi. Beşinci çekim IMG_8241.mp4 ile değiştirildi. Sırayı bir iş günü, ayrıntılar, tedavi odası, yakın plan ve günün devamı olarak kurduk. Maskeli geçişleri hareketin doğal bir sınır verdiği noktalarda denedik.
6. **Mühür.** Renk ayarlarını tek tek yeniden tarif etmek yerine öncesini ve sonrasını karşılaştırabildiğimiz yerel bir stüdyo geliştirdik. Tam ekrandan çıkış ve geri dönünce ayarların korunması önemli hale geldi. Aynı renk ayarını beş videoya aktarırken yazı ve logo renklerinin değişmemesi için önce görüntüyü renklendirip sonra grafikleri bindiriyoruz.

## Bir sonraki çalışmada

- Önce isteği kendi cümlelerinle kısa anlat. Kullanıcı yalnızca fikir istiyorsa üretime geçme. Onay verdiğinde aynı izni tekrar sorma. Son açık tercih eski denemenin önüne geçer.
- Süreyi ve bütçeyi koru. Bir geçiş tartışılıyorsa iki komşu planı, bir ses tartışılıyorsa yalnızca ilgili aralığı örnekle. Video istenince gereksiz görsel üretme.
- Işık ferah kalsın. Patlayan beyazları kontrol et, siyahları hafif belirginleştir. Gölgeleri kapatma. Yeşil bir renk baskısı, plastik cilt ve aşırı stabilizasyon önceki denemelerde rahatsız etti. Gürültü azaltmayı yakın planda orijinalle karşılaştır.
- Doğal hız ve temiz kesme ile başla. Maske için kadrajdan geçen bir omuz veya benzer hareket bul. Maskeyi kapatınca akış düzeliyorsa çıkar. İlk ve son kareyi telefonda ileri dokunarak da kontrol et.
- Yeni yazı için yerel fontlarda Farsça harf birleşimlerini kontrol et. Yeni bir seçim gerekiyorsa aynı karede üç seçenek göster. Başlığı sağa hizala. Daktiloyu açılışta tut, ara planlara boşluk bırak.
- Instagram’dan müzik eklenecekse şarkıyı çıktıya gömme. Beş MP4’ü ayrı kontrol et. Müzik olmadan da kesmelerin akması gerekir.
- Son kontrolde tam ekranı açıp kapat, ayarları doğrula, önce ve sonra çizgisini dene. Ortak ayarı uyguladıktan sonra en açık ve en karanlık sahneyi ayrıca incele.

## Dosya haritası

- [Mühür kurulumu](Story-Otomasyon/renk-studyo/README.md) ve Windows başlatıcısı Story-Otomasyon/Renk Studyosu.cmd. Komut satırında Story-Otomasyon içinden `python renk-studyo/studio.py` çalıştırılır.
- `renk-studyo/color.js` renk hesaplarını, `studio.js` arayüzü, `studio.py` yerel sunucu ve çıktıyı, `seri.py` seri birleştirmeyi yönetir.
- `work/story-edit/series.py` sıra ve süreleri, `masks.py` maske denemelerini içerir. Seri modu için `work/story-edit/layers` içinde beş klibin her birine ait MP4, WebM ve MOV gerekir.
- `work/story27` ilk Story çalışmalarını, `work` altındaki sürüm betikleri Reels deneylerini, `skills` çalışma yöntemlerini içerir. Eski betikler yerel dosya adlarına ve araçlara bağlıdır. Bunları çalıştırmadan önce yolları kontrol et.
- Klinik çekimleri, müzik, font dosyaları, özel çıktı arşivleri ve kurulu araçlar kaynak paketine dahil değildir. Kendi videonla Mühür’ü bağımsız kullanabilirsin.

## Sıradaki hedef

Yeni bir çekim grubunda dosya adlarını elle düzenleme ihtiyacını azaltmak. Önce dosya, font ve katman eksiklerini gösteren bir kontrol, ardından kısa geçiş önizlemesi ve onaylanan ayarla beş ayrı çıktı. Başarı ölçütümüz, bir plan değiştiğinde diğer dört planı ve kullanıcının rengini koruyabilmek.
