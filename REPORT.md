# Həftə 1 Hesabatı — Mühit, Formatlar və Böyük Fayllar

- **Tələbə:** Ugur Muxtarov (ID: `M2026201231`)
- **Qrup:** M656a
- **Dataset:** `sales_2026201231.csv` — **1,148,289 sətir** (başlıqla birlikdə 1,148,290), fayl ölçüsü: **48.00 MB**

## (a) Formatların Müqayisəsi və Ən Səmərəli Format

| Format | Fayl ölçüsü (MB) | Yazma müddəti (s) | Tam oxunma (s) | Yalnız `amount` oxunması (s) |
| :--- | :---: | :---: | :---: | :---: |
| CSV (orijinal) | 48.00 | — | 0.1097 | 0.1779 |
| JSON Lines | 102.20 | 4.1239 | 6.0595 | 5.9534 |
| Parquet (snappy) | 8.99 | 0.3599 | 0.0836 | 0.0169 |
| Parquet (zstd) | 5.59 | 0.3865 | 0.0803 | 0.0208 |

**Nəticə:** Mənim datamda saxlama və analitik sorğular üçün ən səmərəli format **Parquet (`zstd`)** oldu. O, orijinal CSV-dən (48.00 MB) təxminən **8.6 dəfə**, JSON Lines formatından (102.20 MB) isə **18.3 dəfə** kiçikdir (**5.59 MB**). JSON Lines hər sətirdə açar adlarını (`"category"`, `"amount"` və s.) təkrarladığı üçün ölçünü ikiqatdan çox böyüdür və oxumanı 6 saniyənin üzərinə çıxarır. Parquet isə sütun yönümlü (columnar) struktur, lüğət kodlaşdırması (cəmi 6 unikal kateqoriya və 4 mağaza) və `zstd` sıxışdırması sayəsində həm yaddaşa qənaət edir, həm də yalnız `amount` sütununu oxuyarkən digər 4 sütunu diskdən oxumayaraq (column pruning) oxuma müddətini **0.0208 saniyəyə** (CSV-dən ~8.5 dəfə sürətli) endirir.

## (b) `store` Sütunundakı Vergül və CSV Strukturu
`store` sütunundakı `"Bakı, Nərimanov"` dəyərində vergül simvolu var. Python-un `csv.writer` modulu RFC 4180 standartına uyğun olaraq içərisində ayırıcı simvol (`,`) olan mətn sahələrini avtomatik ikiqat dırnaq işarəsi içərisinə (`"Bakı, Nərimanov"`) alır. Oxuma mərhələsində `csv.DictReader` və `pandas` dırnaq daxilindəki vergülü sütun ayırıcısı kimi deyil, dəyərin hissəsi kimi qəbul etdiyi üçün sütunlar sürüşmür.

## (c) Çirkli Datanın Emalı və Nəticəyə Təsiri
`sales_2026201231.csv` faylında **3,443 sətirdə** (ümumi 1,148,289 sətrin **0.30%-i**) `amount` dəyəri nöqtə əvəzinə vergüllə yazıldığı üçün birbaşa `float()` çevrilməsində `ValueError` verir. Bu sətirlər atılmadı, `replace(",", ".")` ilə düzəldilərək aqreqasiyaya daxil edildi. Ümumi satış dövriyyəsi **38,017,037.80** təşkil edir; əgər bu 3,443 sətir silinsəydi, ümumi məbləğ təxminən **114,000** vahid (~0.3%) əskik hesablanacaqdı.

## Üç Emal Üsulunun Müqayisəsi və Alətlərdən Öyrəndiklərim

| Üsul | İcra müddəti (s) | Python Peak RAM (MB) |
| :--- | :---: | :---: |
| Python Generator (`csv`) | 12.5168 | 0.1912 |
| Pandas (`chunksize=100,000`) | 3.5247 | 8.0847 |
| DuckDB SQL | 0.3299 | 0.0099 |

*(Qeyd: Üç üsulun nəticələri 2 onluq dəqiqliklə tam eynidir. DuckDB C++ mühərrikində işlədiyi üçün `tracemalloc` yalnız Python tərəfindəki 0.0099 MB yaddaşı qeydə alır.)*

- **CLI alətləri (`wc -l`, `ls -lh`):** 1,148,289 sətirlik (48.00 MB) faylı açmadan bir neçə millisaniyəyə dəqiq sətir sayını və həcmini öyrənməyi təmin etdi.
- **Parquet metadata (`ParquetFile.metadata`):** 5.59 MB-lıq `zstd` faylının daxilində **2 Row Group** və **1,148,289 sətir** saxlandığını birbaşa faylın başlığından oxumağı öyrətdi.
