---
name: sinematik-renk
description: Kullanıcı "sinematik video oluştur", "sinematik renkleri olan bir video oluştur", "sinematik renk uygula", "sinematik paket" veya eşdeğer bir video renk düzenleme isteğinde bulunduğunda Ariya’nın Premiere Pro Lumetri ayarlarını kullan. Projeler arası geçerlidir.
---

# Ariya Sinematik Renk Paketi

Video hazırlarken veya renklendirirken [Lumetri değerlerini](references/lumetri.json) oku. Kullanıcının güncel talebiyle farklı bir görünüm belirttiği durumlarda güncel talebi izle. Sadece ayarları sorduğunda video üretme.

Premiere Pro'da hedef çekimleri kapsayan bir ayarlama katmanına Lumetri Color ekle. Katmanı görüntülerin üzerinde, logo ve yazıların altında tut. Aynı paket zaten uygulanmışsa iki kez uygulama. Basic Correction alanlarını JSON'daki sayılarla ayarla. Input LUT seçme. Ardından Curves > RGB Curves bölümündeki beyaz ana eğride iki uç noktayı koru. Tek ara kontrol noktasını grafiğin soldan yaklaşık %85, alttan %79 konumuna yerleştir. Orta gri girişinin yaklaşık %41 çıkışa geldiğini kontrol et. Örnek noktalar grafiğin şeklini tarif eder. Hue vs Sat düz kalır. Görünmeyen bölümlere varsayımsal ayarlar ekleme.

Premiere dışındaki araçlarda temel düzeltmeleri karşılık gelen kontrollerle uygula ve ardından beyaz eğriyi tüm RGB kanallarında ortak, düzgün ve monoton biçimde örnekle. Başka yazılımlardaki sonuçları görsel yaklaşım olarak tanımla. Sayısal birimler Adobe ile farklı olabilir. Kaynak görüntüyü ve çıkışı karşılaştırarak gölge ayrıntılarını, yüzleri ve parlak alanları kontrol et. Kullanıcının istediği görünümden sapman gerekirse belirt.

Kaynak görüntüler [temel düzeltme](references/basic.png) ve [eğri](references/curves.png).
