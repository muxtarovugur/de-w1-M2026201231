# Qərar Jurnalı (DECISIONS.md) — Tələbə ID: M2026201231

## Qərar 1: Çirkli `amount` sətirlərini silmək əvəzinə çevirmək
- **Seçim:** Vergüllə yazılmış `amount` dəyərlərini (cəmi **3,443 sətir**) `.replace(",", ".")` ilə `float` tipinə çevirib aqreqasiyaya daxil etmək.
- **Rədd edilən alternativ:** `ValueError` verən sətirləri `try-except` blokunda atmaq (ignore etmək).
- **Səbəb:** 1,148,289 sətirlik datada 3,443 sətir 0.30% təşkil edir və generator kodundan bunun onluq ayırıcı xətası olduğu məlumdur. Onları silmək bütün kateqoriya və mağazalar üzrə cəmi 38,017,037.80 olan gəlirin ~114,000 vahid əskik hesablanmasına səbəb olardı.

## Qərar 2: Analitik saxlama üçün Parquet (`zstd`) seçimi
- **Seçim:** Əsas sıxışdırılmış analitik format kimi `zstd` alqoritmli Parquet istifadə etmək.
- **Rədd edilən alternativ:** JSON Lines (102.20 MB) və sıxışdırılmamış CSV (48.00 MB).
- **Səbəb:** `zstd` həcmi 48.00 MB-dan **5.59 MB**-a endirdi (snappy-nin 8.99 MB-ından da 38% kiçik), tam oxuma müddətini **0.0803 saniyəyə**, yalnız `amount` sütununun oxunmasını isə **0.0208 saniyəyə** saldı. Yazma müddətindəki 0.026 saniyəlik fərq (0.3865 s vs 0.3599 s) yaddaş qənaəti yanında cüzidir.

## Qərar 3: Pandas `chunksize=100,000` ölçüsünün seçilməsi
- **Seçim:** 1,148,289 sətirlik fayl üçün `chunksize=100,000` (~12 hissə) istifadə etmək.
- **Rədd edilən alternativ:** Çox kiçik `chunksize` (məsələn, 1,000) və ya bütün faylı birdəfəlik RAM-a yükləmək.
- **Səbəb:** `100,000` ölçüsü Python pik yaddaşını **8.0847 MB** səviyyəsində saxlayaraq bütün 48 MB-lıq faylı birdəfəlik oxumaqdan qaçındı, eyni zamanda vektorlaşdırılmış `groupby` əməliyyatı ilə saf Python generatorundan (12.5168 s) **3.5 dəfə daha sürətli** (3.5247 s) işlədi.
