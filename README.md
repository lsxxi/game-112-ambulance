# 112 Acil Ambulans: kodla üretilmiş, sürülebilir 3B ambulans

> 🇬🇧 A short English summary is at the [end of this page](#english).

![Ambulans, 112 istasyonunun önünde](docs/img/kapak.jpg)

![Godot](https://img.shields.io/badge/Godot_4.7-478CBF?style=flat-square&logo=godotengine&logoColor=white)
![GDScript](https://img.shields.io/badge/GDScript-355570?style=flat-square&logo=godotengine&logoColor=white)
![Blender](https://img.shields.io/badge/Blender_5.3-E87D0D?style=flat-square&logo=blender&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)

Bu depo, Türkiye'deki 112 ambulanslarının görünümünde bir **Mercedes-Benz Sprinter** modelini ve onu sürebileceğiniz küçük bir Godot dünyasını içerir. Kapılar açılır, camlar iner, silecekler camın kavisini izleyerek siler, farlar yolu aydınlatır, tepe lambaları çakar, siren üç ayrı tonda çalar. Hasta bölmesindeki monitörde canlı bir EKG eğrisi akar.

Modelin bir özelliği daha var: **hiçbir parçası elle modellenmedi.** Gövdeden vites topuzuna, serum askısından jantın on altı deliğine kadar her yüzey, `tools/ambulans/` klasöründeki Python koduyla hesaplanır. Sesler ve arazi de aynı şekilde kodla üretilir.

| | |
|---|---|
| **Üçgen / köşe sayısı** | 1.861.354 / 2.684.865 |
| **Ayrı parça (mesh)** | 80 |
| **Malzeme** | 87 |
| **Açılan bölüm** | 7 (dördü menteşeli kapı, ikisi sürgülü kapı, biri kaput) |
| **Model dosyası** | `models/ambulans.glb`, 98,5 MiB |
| **Motor** | Godot 4.7.2, Forward+, Jolt Physics, saniyede 120 fizik adımı |
| **Otomatik test** | 63 kontrol, hepsi geçiyor |

> **Ücretsizdir.** Bu proje, oyun yapmayı öğrenen genç yazılımcılara destek olmak için paylaşıldı. İndirebilir, inceleyebilir, değiştirebilir ve ticari olanlar dahil kendi oyununuzda kullanabilirsiniz. Başlamak için: [Kendi projenizde kullanma](#14-modeli-kendi-projenizde-kullanma) · [Lisans](#lisans).

## İçindekiler

1. [Çalıştırma](#1-çalıştırma)
2. [Kontroller](#2-kontroller)
3. [Ölçüler](#3-ölçüler)
4. [Dış gövde](#4-dış-gövde)
5. [Açılan parçalar](#5-açılan-parçalar)
6. [Işıklar ve siren](#6-işıklar-ve-siren)
7. [Sürücü kabini](#7-sürücü-kabini)
8. [Hasta bölmesi](#8-hasta-bölmesi)
9. [Motor bölmesi ve alt takım](#9-motor-bölmesi-ve-alt-takım)
10. [Model nasıl üretiliyor?](#10-model-nasıl-üretiliyor)
11. [Malzemeler ve gölgelendiriciler](#11-malzemeler-ve-gölgelendiriciler)
12. [Sürüş fiziği](#12-sürüş-fiziği)
13. [Dünya, hava ve ses](#13-dünya-hava-ve-ses)
14. [Modeli kendi projenizde kullanma](#14-modeli-kendi-projenizde-kullanma)
15. [Yeniden üretme ve test](#15-yeniden-üretme-ve-test)
16. [Klasörler](#16-klasörler)
17. [Bilinen sınırlar](#17-bilinen-sınırlar)
18. [Kaynaklar, markalar ve lisans](#18-kaynaklar-markalar-ve-lisans)

---

## 1. Çalıştırma

Git bilmiyorsanız [projeyi ZIP olarak indirip](https://github.com/lsxxi/game-112-ambulance/archive/refs/heads/main.zip) bir klasöre çıkarın. Git kullanıyorsanız:

```bash
git clone https://github.com/lsxxi/game-112-ambulance.git
cd game-112-ambulance
```

| Sistem | Yapılacak |
|---|---|
| **Windows** | `112 Ambulans Baslat.bat` dosyasına çift tıklayın. |
| **Linux / macOS** | `bash baslat.sh` |
| **Godot kuruluysa** | Projeyi Godot 4.7 ile açıp <kbd>F5</kbd> tuşuna basın. |

Başlatıcı, Godot'yu bulamazsa resmî sürümünü (Windows'ta yaklaşık 86 MB) bir kereye mahsus indirir, SHA-512 özetini doğrular ve proje içindeki `motor` klasörüne açar. Sisteme kurulum yapmaz. İlk açılışta Godot 98 MB'lık modeli içe aktarır; bu biraz sürebilir, sonraki açılışlar hızlıdır.

**Gereksinim:** Vulkan veya Direct3D 12 destekleyen bir ekran kartı. Model yüksek ayrıntılı olduğu için ayrı (harici) bir ekran kartı önerilir.

## 2. Kontroller

<table>
<tr><th>Sürüş</th><th>Kapılar ve camlar</th></tr>
<tr><td>

| Tuş | İşlev |
|---|---|
| <kbd>W</kbd> / <kbd>S</kbd> | Gaz / fren, geri |
| <kbd>A</kbd> / <kbd>D</kbd> | Direksiyon |
| <kbd>Boşluk</kbd> | El freni |
| <kbd>G</kbd> | Otomatik / manuel vites |
| <kbd>Z</kbd> / <kbd>X</kbd> | Vites küçült / büyüt |
| <kbd>P</kbd> | Motoru çalıştır / durdur |
| <kbd>M</kbd> | Fareyle sürüş |
| <kbd>R</kbd> | Aracı düzelt |

</td><td>

| Tuş | İşlev |
|---|---|
| <kbd>1</kbd> / <kbd>2</kbd> | Sol / sağ ön kapı |
| <kbd>3</kbd> / <kbd>4</kbd> | Sol / sağ sürgülü kapı |
| <kbd>5</kbd> | Arka kapılar |
| <kbd>6</kbd> | Motor kaputu |
| <kbd>0</kbd> | Hepsini aç / kapat |
| <kbd>7</kbd> | Ön camlar |

</td></tr>
<tr><th>Işık, siren, silecek</th><th>Kamera ve ortam</th></tr>
<tr><td>

| Tuş | İşlev |
|---|---|
| <kbd>F</kbd> | Tepe lambaları |
| <kbd>B</kbd> / <kbd>J</kbd> | Siren / siren tonu |
| <kbd>U</kbd> | Beyaz çalışma lambaları |
| <kbd>O</kbd> / <kbd>I</kbd> | Hasta bölmesi / kabin ışığı |
| <kbd>L</kbd> / <kbd>K</kbd> | Park, kısa far / uzun far |
| <kbd>Q</kbd> / <kbd>E</kbd> / <kbd>H</kbd> | Sol, sağ sinyal / dörtlü |
| <kbd>V</kbd> | Silecek: aralıklı, yavaş, hızlı |
| <kbd>N</kbd> | Korna |

</td><td>

| Tuş | İşlev |
|---|---|
| <kbd>C</kbd> | Kamera değiştir (6 görünüm) |
| <kbd>T</kbd> | Gündüz, gün batımı, gece |
| <kbd>Y</kbd> | Yağmur |
| <kbd>F2</kbd> | Beyaz stüdyo |
| <kbd>F1</kbd> | Yardımı göster / gizle |
| <kbd>F11</kbd> | Tam ekran |

</td></tr>
</table>

**Fare:** Sürükleyerek aracın çevresinde dönün, tekerlekle yaklaşın. Kapıya, kaputa, fara, tepe lambasına, kabindeki siren düğmesine veya direksiyona (korna) tıklayarak doğrudan kullanabilirsiniz.

Altı kamera: takip, sürücü koltuğu, hasta bölmesi, kaput üstü, tekerlek ve serbest inceleme.

## 3. Ölçüler

![Dört görünüş ve ölçüler](docs/img/olculer.jpg)

Bu ölçüler model dosyasındaki köşe koordinatlarından hesaplandı; gerçek aracın üretici verisi değildir.

| Ölçü | Değer |
|---|---|
| Uzunluk (arka basamak dahil) | 6147 mm |
| Gövde genişliği | 1986 mm |
| Genişlik (aynalar dahil) | 2308 mm |
| Yükseklik (tepe lambası üstü) | 2609 mm |
| Yükseklik (anten ucu) | 2814 mm |
| Dingil mesafesi | 3665 mm |
| İz genişliği | 1690 mm |
| Lastik | 235/65 R16 C, dış çap 738 mm |

Dosyada 1 birim 1 metredir. Ön aks `z = 0`, arka aks `z = 3,665`, zemin `y = 0` düzlemindedir ve araç `-Z` yönüne bakar.

## 4. Dış gövde

| Ön çapraz | Arka çapraz |
|---|---|
| ![Ön çapraz görünüş](docs/img/on_capraz.jpg) | ![Arka çapraz görünüş](docs/img/arka_capraz.jpg) |

Gövde, birbirine eklenmiş kutulardan değil **tek bir matematiksel yüzeyden** oluşur. Kod, uzaydaki bir noktanın bu yüzeyin içinde mi dışında mı kaldığını söyleyen bir fonksiyon tanımlar. Kapılar, kaput, camlar ve çamurluklar bu yüzeyden kesilerek çıkarılır. Kapı ile gövde bu yüzden aynı kavisi paylaşır ve aralarındaki derz her yerde düzgün kalır.

| Far grubu | Stop grubu |
|---|---|
| ![Far yakın plan](docs/img/ayrinti_far.jpg) | ![Stop yakın plan](docs/img/ayrinti_stop.jpg) |
| Saydam camın arkasında kısa far, uzun far, gündüz farı ve sinyal ayrı parçalardır. | Stop, fren, sinyal ve geri vites ayrı ayrı yanar. Plaka lambası da çalışır. |
| **Jant ve lastik** | **Ayna** |
| ![Jant yakın plan](docs/img/ayrinti_jant.jpg) | ![Ayna yakın plan](docs/img/ayrinti_ayna.jpg) |
| On altı delikli gümüş çelik jant, siyah göbek kapağı ve desenli lastik. | Gövdesinde sinyal bulunan, altta geniş açılı ikinci camı olan kapı aynası. |

### Kaplama (kırmızı şeritler ve yazılar)

![Kaplama maskeleri](docs/img/kaplama_maskeleri.jpg)

Şeritler, yazılar ve amblem hazır bir fotoğraftan alınmadı; `livery.py` bunları çizerek beş maske dokusu üretir. Maskedeki her renk bir görev taşır:

- **Kırmızı kanal:** kırmızı film (şerit, yazı, hilal)
- **Yeşil kanal:** turkuaz film (figür ve bakanlık yazısı)
- **Mavi kanal:** kapı kolunun arkasındaki gri çukur

Boya gölgelendiricisi bu maskeyi okuyup filmi vernik altındaki boyanın üstüne basar. Kaputtaki **AMBULANS** yazısı, öndeki sürücü dikiz aynasından düz okuyabilsin diye terstir.

## 5. Açılan parçalar

| Önden | Arkadan |
|---|---|
| ![Bütün kapılar açık, önden](docs/img/kapilar_on.jpg) | ![Bütün kapılar açık, arkadan](docs/img/kapilar_arka.jpg) |

| Parça | Hareket | Miktar |
|---|---|---|
| Sol ve sağ ön kapı | Menteşe | 68° |
| Sol ve sağ sürgülü kapı | Önce 8,5 cm dışarı, sonra ray boyunca geriye | 1,33 m |
| Sol ve sağ arka kapı | Menteşe | 112° |
| Motor kaputu | Menteşe, iki gazlı amortisörle | 52° |
| Ön camlar | Kapının içine iner | 56 cm |

Her kapının dönme noktası, modeldeki menteşenin gerçek yerindedir. Kapılar yay ve sönüm hesabıyla hareket ettiği için hızla açılır, sona doğru yavaşlar. Kapı açılınca ilgili bölümün iç ışığı yanar; araç yaklaşık 14 km/s hızı geçerse açık kapılar kendiliğinden kapanır.

### Parçalara ayrılmış görünüm

![Parçalara ayrılmış ambulans](docs/img/sema_patlatilmis.jpg)

| No | Parça | No | Parça |
|---|---|---|---|
| 1 | Motor kaputu | 7 | Tekerlek |
| 2 | Ön cam | 8 | Sol sürgülü kapı |
| 3 | Motor grubu | 9 | Ana gövde |
| 4 | Tepe lambasının mavi camları | 10 | Arka kapılar |
| 5 | Tepe lambasının iç reflektörleri | 11 | Sedye |
| 6 | Sol ön kapı | 12 | Ön tampon (gövdeyle tek parça) |

### Silecekler neden özel?

Ön cam düz değildir. Sabit bir eksende dönen düz bir silecek, camın ortasında cama gömülür, kenarında havada kalır. Bu yüzden Python kodu süpürme hareketini **3 derecelik adımlarla** önceden çözer. Her adımda sileceğin küçük yatma açısını ve lastiğin 12 noktadaki esnemesini hesaplar, sonucu `ambulans.json` dosyasına yazar. Oyun bu tablo arasında geçiş yapar. İki silecek 89° ve 79° süpürür. Yağmurda cam gölgelendiricisi aynı hareketi izler ve silinen alanı kurutur.

## 6. Işıklar ve siren

![Gece, tepe lambaları açık](docs/img/oyun_gece.jpg)

| | |
|---|---|
| ![Tepe lambası yakın plan](docs/img/isik_tepe.jpg) | ![Kısa ve uzun farlar](docs/img/isik_uzun.jpg) |
| **Tepe lambaları.** Önde ve arkada birer bar. | **Kısa ve uzun farlar.** Her far zemine gerçek ışık düşürür. |
| ![Dörtlü flaşör](docs/img/isik_sinyal.jpg) | ![Fren ve geri vites](docs/img/isik_fren.jpg) |
| **Sinyaller.** Ön, arka ve ayna sinyali birlikte yanar. | **Fren ve geri vites.** Üçüncü fren lambası da çalışır. |
| ![Çalışma lambaları](docs/img/isik_calisma.jpg) | ![Gece arkadan](docs/img/oyun_gece_arka.jpg) |
| **Çalışma lambaları.** Barların ortasındaki beyaz ışık çevreyi aydınlatır. | **Gece arkadan.** Mavi ışık gövdeye ve zemine yansır. |

- **Tepe lambaları** 0,84 saniyelik bir döngüde çalışır. Her taraf art arda **iki kez** çakar, sonra sıra öbür tarafa geçer; ön ve arka bar birbirinden kaydırılmıştır.
- **Sekiz mavi lamba** vardır: barlarda dört, sol yan gövdede dört flaşör.
- **Siren** üç ton çalar: uzun yükselip alçalan *wail*, hızlı *yelp* ve iki tonlu. Siren açılınca tepe lambaları da açılır, lambalar kapatılınca siren susar.
- **Sinyaller** 0,36 saniyede bir yanıp söner ve direksiyon toplanınca kendiliğinden kapanır.
- Lambalar yalnızca parlayan doku değildir: farlar, stoplar, sinyaller, barlar ve çalışma lambaları çevreye **gerçek ışık** verir.

## 7. Sürücü kabini

![Numaralı kokpit](docs/img/sema_kokpit.jpg)

| No | Parça | No | Parça |
|---|---|---|---|
| 1 | Direksiyon (tekerleklerle birlikte döner) | 7 | Havalandırma ızgarası |
| 2 | Devir göstergesi | 8 | Klima düğmeleri |
| 3 | Hız göstergesi | 9 | Dörtlü flaşör ve düğme sırası |
| 4 | Tepe lambası ve siren paneli | 10 | Vites kolu |
| 5 | Radyo ve telsiz ekranı | 11 | Torpido gözü |
| 6 | Kıvrık kablolu el telsizi | 12 | Silecekler |

| Canlı göstergeler | Yağmurda sürücü gözünden |
|---|---|
| ![Gösterge paneli](docs/img/ayrinti_gosterge.jpg) | ![Sürücü gözünden yağmur](docs/img/oyun_surucu.jpg) |

Gösterge paneli resim değildir; her karede yeniden çizilir. Devir, hız, vites, saat, toplam kilometre, yakıt ve uyarı ışıkları o anki değerleri gösterir. ABS ve ESP ışıkları da sistem gerçekten devreye girdiğinde yanar.

**Aynalar çalışır.** Sürücü koltuğundayken iki kapı aynası, onların geniş açılı alt camları ve iç dikiz aynası, arkadaki sahneyi beş ayrı kamerayla gösterir. Bilgisayarı yormamak için her karede yalnızca biri yenilenir.

| Kabin grubu | Direksiyon |
|---|---|
| ![Kabin iç parçaları](docs/img/grup_kabin_ic.jpg) | ![Direksiyon](docs/img/grup_direksiyon.jpg) |

## 8. Hasta bölmesi

![Numaralı hasta bölmesi](docs/img/sema_hasta.jpg)

| No | Parça | No | Parça |
|---|---|---|---|
| 1 | Camlı üst dolaplar ve malzeme kutuları | 9 | Sedye |
| 2 | Hasta başı monitörü | 10 | Görevli koltuğu |
| 3 | Defibrilatör | 11 | Uzun yan koltuk |
| 4 | Çekmeceli dolap | 12 | Tutunma rayı |
| 5 | Aspiratör | 13 | Tavan aydınlatması |
| 6 | Acil müdahale çantası | 14 | Sürücü kabinine açılan ara cam |
| 7 | Elektrik ve tıbbi gaz çıkışları | 15 | Alt raflar |
| 8 | Serum torbası ve hortumu | | |

| Monitör | Defibrilatör |
|---|---|
| ![Hasta başı monitörü](docs/img/ayrinti_monitor.jpg) | ![Defibrilatör](docs/img/ayrinti_defib.jpg) |
| EKG, nabız dalgası ve solunum eğrisi canlı akar. EKG'nin P, Q, R, S ve T dalgaları beş ayrı eğrinin toplamıyla çizilir. | Kendi ekranında ikinci bir EKG, nabız, SpO₂ ve seçili enerji görünür. |
| **Oksijen tüpleri** | **Yan koltuk ve sedye** |
| ![Oksijen tüpleri](docs/img/ayrinti_oksijen.jpg) | ![Yan koltuk](docs/img/ayrinti_koltuk.jpg) |
| Kelepçeli tüpler, vanalar ve sarı tutunma kolu. | Emniyet kemerleri, katlanan yan korkuluklar, eğik baş yastığı. |

> Ekranlardaki değerler (nabız 72 civarı, SpO₂ %98, tansiyon 120/80, 36,6 °C) sahne süsüdür; gerçek bir hastadan alınmadı ve tıbbi amaçla kullanılamaz.

| Bölme donanımı | Sedye |
|---|---|
| ![Hasta bölmesi donanımı](docs/img/grup_hasta_ic.jpg) | ![Sedye](docs/img/grup_sedye.jpg) |

Sedyenin üç bölümlü döşeği, bağlama kemerleri, çapraz ayakları, kırmızı frenli tekerlekleri ve altındaki kızağı vardır. Sedye ayrı bir parçadır, yani kendi projenizde dışarı çıkarıp hareket ettirebilirsiniz.

## 9. Motor bölmesi ve alt takım

![Numaralı motor bölmesi](docs/img/sema_motor.jpg)

| No | Parça | No | Parça |
|---|---|---|---|
| 1 | Motor kapağı (CDI) | 7 | Cam suyu dolum ağzı |
| 2 | Yağ dolum kapağı | 8 | Akü |
| 3 | Enjektörler ve boruları | 9 | Fren hidroliği kabı |
| 4 | Hava filtresi kutusu | 10 | Sigorta kutusu |
| 5 | Hava emiş hortumu | 11 | Amortisör kulesi |
| 6 | Soğutma suyu kabı | 12 | Kaput amortisörü |

![Aracın altı](docs/img/ayrinti_alt.jpg)

Alt tarafta ön salıncaklar, akslar ve rot kolları, arkada yaprak yaylar, amortisörler ve diferansiyel bulunur. Kardan mili, egzoz hattı (katalizör, susturucu ve çıkış borusu), yakıt deposu ve stepne taşıyıcısı da modellenmiştir.

## 10. Model nasıl üretiliyor?

![Üretim akışı: yüzey ve araçlar altı parça modülünü besler, build.py bunları birleştirir, sonuç kaplama maskeleriyle birlikte Godot içinde kullanılır](docs/img/uretim_akisi.svg)

1. **Yüzey.** `surface.py` gövdenin biçimini sayı tablolarıyla tanımlar. Tablolardaki değerler, aracın dört yönden görünüşünü veren bir referans sayfasından okunmuştur.
2. **Paneller.** Kapı, cam ve kaput sınırları yan, ön ve arka görünüşte çizilir, sonra yüzeyin üstüne düşürülür. Her panel gerçek bir sac gibi kalınlık ve yuvarlatılmış kenar alır.
3. **Parçalar.** Altı modül birbirinden bağımsız çalışır ve aynı anda üretilir. Sonuçlar önbelleğe yazıldığı için yalnızca değişen modül yeniden hesaplanır.
4. **Birleştirme.** `build.py` parçaları adlandırılmış gruplara toplar, kapı ve sileceklere doğru dönme noktalarını verir, ters dönmüş üçgenleri düzeltir.
5. **Gölge pişirme.** Koltuk altı, kapı içi ve ızgara arası gibi yerlerin doğal karanlığı Blender Cycles ile hesaplanıp **köşe renklerine** yazılır. Böylece ek gölge dokusu gerekmez. İç bölmeler yalnızca yakın çevreleriyle hesaplanır ki tavan yüzünden bütün kabin kararmasın.
6. **Çıktı.** Geometri `ambulans.glb` dosyasına, menteşeler, silecek tabloları ve teker merkezleri `ambulans.json` dosyasına yazılır.

![Tel kafes görünümü](docs/img/ayrinti_tel_kafes.jpg)

### Üçgenler nereye gidiyor?

| Grup | Üçgen | Pay |
|---|---:|---:|
| Dört tekerlek | 361.892 | %19,4 |
| Dış gövde | 306.526 | %16,5 |
| Hasta bölmesinin yapısı | 287.680 | %15,5 |
| Sürücü kabini ve direksiyon | 265.799 | %14,3 |
| Altı kapı | 236.539 | %12,7 |
| Hasta bölmesinin donanımı | 182.608 | %9,8 |
| Camlar, lambalar, ayna, silecek, ekran | 80.596 | %4,3 |
| Alt takım | 46.336 | %2,5 |
| Kaput | 33.900 | %1,8 |
| Sedye | 29.820 | %1,6 |
| Motor | 29.658 | %1,6 |
| **Toplam** | **1.861.354** | **%100** |

## 11. Malzemeler ve gölgelendiriciler

Modelde kaplama maskeleri dışında **resim dokusu yoktur.** Plastiğin damarı, kumaşın örgüsü ve zeminin benekleri gölgelendirici içinde hesaplanır; bu yüzden yakından bakıldığında bulanıklaşmaz.

| Dosya | Görevi |
|---|---|
| `paint.gdshader` | Vernikli beyaz boya, kaplama filmi, kapı kolu çukuru |
| `part.gdshader` | Diğer bütün opak parçalar: damar, örgü, pişmiş gölge, yanan lamba |
| `glass.gdshader` | Renkli cam, yağmur damlaları, sileceğin temizlediği alan |
| `mirror.gdshader` | Çalışan ayna görüntüsü |
| `road.gdshader`, `terrain.gdshader`, `grass.gdshader`, `tree.gdshader` | Asfalt, arazi, çimen ve ağaçlar |
| `rain.gdshader`, `sky.gdshader` | Yağmur çizgileri, bulutlu ve yıldızlı gökyüzü |
| `studio_floor.gdshader`, `studio_sky.gdshader` | Beyaz fotoğraf stüdyosu |

Koyu filmli camlar dışarıdan neredeyse siyah görünür; kamera içeri girince cam açılır, böylece içeriden dışarısı rahat görülür.

## 12. Sürüş fiziği

![Yolda sürüş](docs/img/oyun_yol.jpg)

Araç, Godot'nun hazır araç düğümünü kullanmaz. `vehicle.gd` süspansiyonu, lastiği, debriyajı ve vites kutusunu kendisi hesaplar.

| Özellik | Değer |
|---|---|
| Kütle | 3150 kg |
| Ağırlık merkezi yüksekliği | 0,88 m |
| Çekiş | Arkadan itiş |
| En yüksek tork | 360 Nm, 2400 dev/dk |
| En yüksek güç (tork eğrisinden) | Yaklaşık 121 kW (164 PS), 3800 dev/dk |
| Vites oranları | 5,08 / 2,61 / 1,52 / 1,00 / 0,79 / 0,68, geri 4,72 |
| Diferansiyel oranı | 3,92 |
| Yol tutuş katsayısı | Asfalt 0,90, arazi 0,62; yağmurda asfaltta %26 daha az |

**Test pistinde ölçülen sonuçlar** (düz ve kuru asfalt, `perf` testi):

| Ölçüm | Sonuç |
|---|---|
| 0–50 km/s | 5,1 s |
| 0–80 km/s | 11,6 s |
| 0–100 km/s | 18,4 s |
| 0–120 km/s | 28,1 s |
| Azami hız | 148 km/s |
| 100–0 km/s fren mesafesi | 46,8 m |
| Tam direksiyonda yanal ivme | 0,69 g, 2,4° yatma, devrilme yok |

- **Süspansiyon:** Her teker için yay, sönümleyici ve viraj demiri vardır. Araç frende öne, virajda yana yatar.
- **Lastik:** Kayma arttıkça tutuş önce yükselir, sınırı geçince azalır. Kuvvet anında değil, lastik biraz yol aldıktan sonra oluşur.
- **Yardımcılar:** ABS, çekiş kontrolü ve hafif bir savrulma önleyici bulunur.
- **Direksiyon:** İç teker dış tekerden daha fazla döner (Ackermann). Hız arttıkça en büyük direksiyon açısı 38 dereceden 6 dereceye iner.

> Değerler oynanış için seçilmiş yaklaşık sayılardır; gerçek bir Sprinter'ın teknik verisi olarak kullanılmamalıdır.

## 13. Dünya, hava ve ses

| Gün batımı | Yağmur |
|---|---|
| ![Gün batımı](docs/img/oyun_gunbatimi.jpg) | ![Yağmur](docs/img/oyun_yagmur.jpg) |

Dünya yaklaşık **1 km × 1 km** boyutunda tepelik bir arazidir. İçinden **2,53 km'lik kapalı bir yol** geçer; başlangıç noktasında bir 112 istasyonu vardır. Çimenler kameranın çevresinde yer değiştiren 52.000 tutamdan oluşur, uzaktaki ağaçlar 170 metreden sonra sade kopyalarına döner. Yağmurda yol ıslanır, tutuş azalır, sis artar ve ışıklar zeminde yansır.

**Sesler** kayıt değildir: 23 WAV dosyasının tamamını `make_sounds.py` hesaplar. Motor sesi dört ayrı devirde üretilmiş döngülerin birbirine karıştırılmasıyla oluşur; gaza basınca yük, hızlanınca yol ve rüzgâr sesi artar. Kabin içindeyken dışarıdan gelen sesler kısılır.

## 14. Modeli kendi projenizde kullanma

### Sürülebilir ambulans (hazır örnek)

1. Godot 4.7'de Forward+ ile yeni bir proje açın.
2. Bu depodan `models`, `textures`, `shaders`, `sounds` ve `scripts` klasörlerini projenizin ana klasörüne kopyalayın. Klasör adlarını değiştirmeyin, çünkü kod dosyaları bu yollardan yükler. Model 98,5 MiB olduğu için ilk içe aktarma biraz sürebilir.
3. Yeni bir 3B sahne oluşturun, kök düğüme (`Node3D`) şu betiği ekleyin ve <kbd>F6</kbd> ile çalıştırın:

```gdscript
extends Node3D

var ambulans := Vehicle.new()
var ekranlar := Screens.new()
var ses := CarAudio.new()
var kamera := Camera3D.new()

func _ready() -> void:
	# Sürüş fiziği saniyede 120 adıma göre ayarlandı
	Engine.physics_ticks_per_second = 120

	# Zemin
	var zemin := CSGBox3D.new()
	zemin.size = Vector3(400, 1, 400)
	zemin.position.y = -0.5
	zemin.use_collision = true
	add_child(zemin)

	# Güneş ve gökyüzü
	var gunes := DirectionalLight3D.new()
	gunes.rotation_degrees = Vector3(-50, -40, 0)
	gunes.shadow_enabled = true
	add_child(gunes)
	var ortam := WorldEnvironment.new()
	ortam.environment = Environment.new()
	ortam.environment.background_mode = Environment.BG_SKY
	ortam.environment.sky = Sky.new()
	ortam.environment.sky.sky_material = ProceduralSkyMaterial.new()
	add_child(ortam)

	# Ambulans, ekranları ve sesleri
	ambulans.position.y = 0.05
	add_child(ambulans)
	add_child(ekranlar)
	ekranlar.attach(ambulans.body, ambulans)
	ses.car = ambulans
	add_child(ses)

	ambulans.body.beacon = true       # tepe lambaları
	ambulans.body.low_beam = true     # kısa farlar
	ambulans.body.toggle("Slide_R")   # sağ sürgülü kapı

	add_child(kamera)

func _physics_process(_delta: float) -> void:
	var ileri := Input.get_action_strength("ui_up")
	var geri := Input.get_action_strength("ui_down")

	# Araç dururken vitesi seç: 0 geri, 2 birinci vites
	if ambulans.shift_t <= 0.0:
		if geri > 0.0 and ambulans.gear != 0 and ambulans.speed < 0.5:
			ambulans.select(0)
		elif ileri > 0.0 and ambulans.gear < 2 and ambulans.speed > -0.6:
			ambulans.select(2)

	var geri_viteste := ambulans.gear == 0
	ambulans.throttle = geri if geri_viteste else ileri
	ambulans.brake = ileri if geri_viteste else geri
	ambulans.steer_in = Input.get_axis("ui_right", "ui_left")

	kamera.position = ambulans.position + Vector3(6, 3.5, -8)
	kamera.look_at(ambulans.position + Vector3.UP)
```

Ok tuşlarıyla sürebilirsiniz.

### Yalnızca görünüm

Fizik gerekmiyorsa `Vehicle` yerine `CarBody` kullanın. Malzemeleri, lambaları, kapıları ve silecekleri kendisi kurar:

```gdscript
var govde := CarBody.new()
add_child(govde)
```

### Kapılar, ışıklar, silecekler

Aşağıdakiler `CarBody` içindir; `Vehicle` kullanıyorsanız aynı nesneye `ambulans.body` ile ulaşırsınız.

| Kod | İş |
|---|---|
| `toggle("Door_FL")` | Parçayı açar, kapatır: `Door_FL`, `Door_FR`, `Slide_L`, `Slide_R`, `Door_BL`, `Door_BR`, `Hood` |
| `low_beam`, `high_beam`, `tail` | Kısa far, uzun far, park lambaları (`true` / `false`) |
| `beacon`, `alley` | Tepe lambaları, beyaz çalışma lambaları |
| `siren` | Siren; sesi `CarAudio` çalar, tonu `ses.tone` (0, 1, 2) seçer |
| `wiper_mode` | 0 kapalı, 1 aralıklı, 2 yavaş, 3 hızlı |
| `window_target.FL = 1.0` | Sol ön camı indirir (`FR` sağ, `0.0` kapalı) |

**Nereden okumaya başlamalı?** `scripts/main.gd` tuşları ve sahneyi, `scripts/vehicle.gd` sürüş fiziğini, `scripts/car_body.gd` kapı ve ışıkları kurar. Bir sayıyı değiştirip oyunu yeniden çalıştırmak öğrenmenin en kolay yoludur.

<details>
<summary><b>Model içindeki düğüm adları</b></summary>

| Düğüm | İçerik |
|---|---|
| `Ext` | Sabit dış gövde, tamponlar, ızgara, tavan |
| `Int`, `Steering` | Sürücü kabini, direksiyon |
| `Pat`, `PatFit`, `Stretcher` | Hasta bölmesinin yapısı, donanımı, sedye |
| `Engine`, `Under` | Motor bölmesi, alt takım |
| `P_Door_FL`, `P_Door_FR`, `P_Slide_L`, `P_Slide_R`, `P_Door_BL`, `P_Door_BR`, `P_Hood` | Açılan parçaların dönme noktaları |
| `Wheel_*`, `Hub_*` | Dönen tekerlek, yalnızca direksiyonla dönen göbek (`FL`, `FR`, `RL`, `RR`) |
| `Wiper_1`, `Wiper_2` | Silecekler |
| `Glass_*` | Camlar |
| `L_Low_*`, `L_High_*`, `L_DRL_*`, `L_IndFront_*` | Ön lambalar |
| `L_Tail_*`, `L_Brake_*`, `L_IndRear_*`, `L_Rev_*`, `L_Brake3`, `L_Plate` | Arka lambalar |
| `L_BcnA*`, `L_BcnB*`, `L_BcnS_*`, `L_AlleyF`, `L_AlleyR` | Tepe lambaları, yan flaşörler, çalışma lambaları |
| `MirU_*`, `MirD_*`, `MirrorIn` | Ayna camları |
| `ScreenCluster`, `ScreenRadio`, `ScreenMon`, `ScreenMon2` | Ekran yüzeyleri |

</details>

`ambulans.glb` dosyasını Blender'da veya başka bir motorda da açabilirsiniz. Orada malzemeler düz görünür, çünkü boya, cam ve damar etkileri Godot gölgelendiricilerindedir.

## 15. Yeniden üretme ve test

Yalnızca sürmek için bu bölüme gerek yoktur; hazır model depoda bulunur. Modeli koddan yeniden üretmek için **Blender 5.3**, **Git Bash** (Windows) ve gölge pişirme için **OptiX destekli bir NVIDIA kartı** gerekir. Kaplama betiği Windows'taki Arial yazı tiplerini kullanır.

```bash
# 1. Parçaları üret (en çok dördü aynı anda)
bash tools/ambulans/run.sh "exterior,details,wheels,inner,cabin,patient" -

# 2. Birleştir, gölgeleri pişir, models/ambulans.glb dosyasını yaz
bash tools/ambulans/build.sh full

# 3. Godot'ya yeniden aktar ve hataları listele
bash tools_dev/imp.sh
```

Programlar başka bir yerdeyse `BLENDER=...` ve `GODOT=...` ortam değişkenleriyle yolu verin. Önbellek `.cache/` klasörüne yazılır.

```bash
# Bütün tuşları, fare tıklamalarını ve lambaları gerçek girişlerle dener
bash tools_dev/game.sh "func=doors" "func=lamps" "func=drive"

# Hızlanma, fren ve viraj ölçümü
bash tools_dev/game.sh "perf"
```

| Test | Kontrol sayısı | Sonuç |
|---|---:|---|
| Kapılar, camlar, fareyle tıklama | 19 | Hepsi geçti |
| Lambalar, silecek, siren, korna, motor | 24 | Hepsi geçti |
| Sürüş, vites, kamera, hava, stüdyo | 20 | Hepsi geçti |

Bu sayfadaki stüdyo görsellerini `tools_dev/makale.tscn` sahnesi çeker.

## 16. Klasörler

```text
game-112-ambulance/
├── 112 Ambulans Baslat.bat   Windows başlatıcı
├── baslat.sh                 Linux / macOS başlatıcı
├── main.tscn                 ana sahne
├── models/                   ambulans.glb ve ambulans.json (koddan üretilir)
├── textures/                 beş kaplama maskesi (koddan üretilir)
├── scripts/                  araç, gövde, kamera, ekranlar, aynalar, ses, dünya
├── shaders/                  12 gölgelendirici
├── sounds/                   23 ses (koddan üretilir)
├── world/                    arazi, yol, ağaç verisi (koddan üretilir)
├── tools/
│   ├── ambulans/             modeli üreten Python ve Blender kodu
│   └── world/                arazi, ağaç ve ses üreten kod
├── tools_dev/                testler ve ekran görüntüsü sahneleri
├── araclar/                  Windows başlatıcısının betiği
└── docs/img/                 bu sayfadaki görseller
```

`models/`, `textures/`, `sounds/` ve `world/` elle düzenlenmemelidir. Değişikliği `tools/` altındaki kodda yapıp dosyaları yeniden üretin.

## 17. Bilinen sınırlar

- Model yakından incelemek için yapıldı ve ağırdır. Godot'nun otomatik ayrıntı düzeyleri dışında elle hazırlanmış hafif bir sürümü bu depoda yoktur; aynı sahnede çok sayıda kullanmak yavaşlatır.
- Çarpışmada gövde ezilmez.
- Araçta sürücü, ekip veya hasta karakteri yoktur.
- Yan mavi flaşörler yalnızca sol taraftadır.
- Kabindeki düğmelerden yalnızca siren düğmesi fareyle çalışır; öbür işlevler klavyeden kullanılır.

## 18. Kaynaklar, markalar ve lisans

- **Model, kaplama, sesler, arazi ve kod** bu proje için üretildi. Hazır 3B model, doku paketi veya ses kaydı kullanılmadı.
- **Biçim ve ölçüler** bir referans görsel sayfasından okundu. O görsellerin dağıtım hakkı bilinmediği için depoya eklenmedi.
- **Yazı tipi:** Kaplama ve üç boyutlu yazılar Arial ile üretildi. Yazı tipi dosyası depoda yoktur.
- **Motor:** [Godot Engine](https://godotengine.org/license/), MIT lisansı. Başlatıcı onu resmî GitHub sürümünden indirir.

> **Bağımsız proje.** Mercedes-Benz, Sprinter ve yıldız amblemi Mercedes-Benz Group AG'nin; Sağlık Bakanlığı adı ve amblemi T.C. Sağlık Bakanlığı'nındır. Bu proje bu kurumlarla bağlantılı değildir, onlar tarafından desteklenmez veya onaylanmaz. Araçtaki plaka yalnızca görsel amaçlıdır.

### Lisans

| Ne | Lisans | Kısaca |
|---|---|---|
| Kod: `scripts/`, `shaders/`, `tools/`, `tools_dev/`, `araclar/` ve öbür proje dosyaları | [MIT](LICENSE) | Serbestçe kullanın; kodu paylaşırken lisans metnini koruyun. |
| 3B model, doku, ses, arazi ve görseller: `models/`, `textures/`, `sounds/`, `world/`, `docs/img/` | [CC BY 4.0](LICENSE-ASSETS) | Serbestçe kullanın ve değiştirin; kaynağı ve değişiklik yaptıysanız bunu belirtin. |

Oyununuzun "Emeği geçenler" bölümüne şunu yazmanız yeterlidir:

> 112 Acil Ambulans: lsxxi, https://github.com/lsxxi/game-112-ambulance, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)

Bu lisanslar Mercedes-Benz, Sprinter ve T.C. Sağlık Bakanlığı adlarını, amblemlerini ve logolarını kapsamaz; o haklar sahiplerinindir. Oyununuzu yayımlayacaksanız bunları kendi tasarımınızla değiştirmeniz önerilir. Bakanlık amblemi ve yazılar `textures/livery_*.png` dosyalarındadır; Mercedes-Benz yıldızı ise modelin parçasıdır.

---

## English

**Free to use.** Shared to support young developers who are learning to make games. Code is [MIT](LICENSE); the model, textures, sounds, landscape and pictures are [CC BY 4.0](LICENSE-ASSETS), so credit "lsxxi" with a link to this repository. Commercial use is allowed.

**A drivable 112 emergency ambulance for Godot 4.7, generated entirely by code.** The vehicle looks like a Mercedes-Benz Sprinter in Turkish 112 livery. Every surface is computed by the Python scripts in `tools/ambulans/` and assembled in Blender; sounds and landscape are generated as well.

**Highlights**

- 1,861,354 triangles in 80 separate parts, with a complete cab, patient compartment, engine bay and underbody
- Hinged doors, sliding doors, bonnet and front windows that open, with real pivot points
- Wipers that follow the curved windscreen and clear the rain
- Working headlights, indicators, brake lights, work lights and blue strobes; three siren tones
- Live instrument cluster, patient monitor, defibrillator screen and mirrors
- Custom vehicle physics: ray-cast suspension, slip-based tyres, clutch, six gears, ABS and traction control
- 63 automated checks, all passing

**Run it:** double-click `112 Ambulans Baslat.bat` on Windows or run `bash baslat.sh` on Linux / macOS. If Godot is missing, the launcher downloads the official 4.7.2 release once and verifies its SHA-512 hash. You can also open the project in Godot 4.7 and press <kbd>F5</kbd>.

**Main keys:** <kbd>W</kbd><kbd>A</kbd><kbd>S</kbd><kbd>D</kbd> drive · <kbd>1</kbd>–<kbd>6</kbd> doors and bonnet · <kbd>F</kbd> beacons · <kbd>B</kbd> siren · <kbd>L</kbd> lights · <kbd>V</kbd> wipers · <kbd>C</kbd> camera · <kbd>T</kbd> time of day · <kbd>Y</kbd> rain · <kbd>F2</kbd> white studio · <kbd>F1</kbd> help

**Use the model:** `CarBody.new()` in `scripts/car_body.gd` sets up materials, lamps, doors and wipers; `Vehicle` in `scripts/vehicle.gd` adds the physics. See [section 14](#14-modeli-kendi-projenizde-kullanma) for a tested example script.

**Notice:** this is an independent project. It is not affiliated with or endorsed by Mercedes-Benz Group AG or the Turkish Ministry of Health; their names, emblems and logos belong to their owners and are not covered by the licences above. Medical values on the screens are decorative.
