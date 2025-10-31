# AB-CBAM ve AB ETS Deniz Taşımacılığının Türkiye'den AB'ye Çimento İhracatında Son Teslim Maliyetine Etkisi (2026-2034)

# (Bu dosya, orijinal raporun görselleştirilmiş ve tablo ile zenginleştirilmiş versiyonudur. Grafik ve tablolar aşağıda eklenecektir.) 

## Öne Çıkan Eğilimler ve Kritik Noktalar

Bu bölümde, 2026-2034 döneminde Türk çimento sektörünün AB'ye ihracatında maliyetleri şekillendiren en önemli eğilimler ve dönüm noktaları özetlenmiştir. Aşağıda, bu eğilimleri görselleştiren grafikler ve açıklayıcı tablolar sunulacaktır.

- Karbon maliyetlerinin toplam maliyet içindeki payı 2026'da %5-6 seviyesindeyken, 2034'te %50-60'a yükselmektedir.
- Klinker teslim maliyeti 2026-2034 arasında 2.5 kat artmaktadır.
- 2029-2030 dönemi, CBAM faz-in oranındaki sıçrama nedeniyle maliyetlerde kırılma noktasıdır.
- Düşük karbonlu ürünlere ve teknolojiye geçiş kritik önemdedir.

Aşağıdaki grafik ve tablolar, bu eğilimleri daha açık şekilde ortaya koyacaktır. 

## Karbon Maliyetlerinin Toplam Maliyet İçindeki Payı (Tablo ve Grafik)

Aşağıdaki tablo, karbon maliyetlerinin toplam maliyet içindeki payını göstermektedir:

| Yıl | Klinker (%) | Çimento (%) |
| :-- | :-- | :-- |
| 2026 | 5.4 | 3.3 |
| 2030 | 38.9 | 28.2 |
| 2034 | 62.3 | 50.3 |

### Karbon Maliyet Payı Grafiği

```python
import matplotlib.pyplot as plt
import numpy as np

labels = ['2026', '2030', '2034']
klinker = [5.4, 38.9, 62.3]
cement = [3.3, 28.2, 50.3]
x = np.arange(len(labels))
width = 0.35

fig, ax = plt.subplots(figsize=(8,6))
rects1 = ax.bar(x - width/2, klinker, width, label='Klinker')
rects2 = ax.bar(x + width/2, cement, width, label='Çimento')

ax.set_ylabel('Karbon Maliyet Payı (%)')
ax.set_title('Karbon Maliyetlerinin Toplam Maliyet İçindeki Payı')
ax.set_xticks(x)
ax.set_xticklabels(labels)
ax.legend()

for rect in rects1 + rects2:
    height = rect.get_height()
    ax.annotate(f'{height:.1f}',
                xy=(rect.get_x() + rect.get_width() / 2, height),
                xytext=(0, 3),
                textcoords="offset points",
                ha='center', va='bottom')

plt.tight_layout()
plt.show()
``` 

## Yıllık Karbon ve Navlun ETS Yükü (Tablo ve Grafik)

Aşağıdaki tablo, 2026-2034 döneminde ürün bazında karbon yüklerinin ve navlun ETS maliyetlerinin yıllık dökümünü sunar:

| Yıl | ETS Fiyatı ($/t CO₂) | CBAM Faktörü | Klinker CBAM $/t | Çimento CBAM $/t | Navlun ETS $/t |
| :-- | :-- | :-- | :-- | :-- | :-- |
| 2026 | 88 | 2.5% | 1.5 | 1.0 | 2.6 |
| 2027 | 97.7 | 5% | 3.4 | 2.3 | 2.9 |
| 2028 | 107.3 | 10% | 7.4 | 5.0 | 3.2 |
| 2029 | 116.8 | 22.5% | 18.2 | 12.3 | 3.5 |
| 2030 | 126.5 | 48.5% | 42.5 | 28.8 | 3.8 |
| 2031 | 136.2 | 61% | 57.6 | 39.0 | 4.1 |
| 2032 | 145.8 | 73.5% | 74.2 | 50.2 | 4.4 |
| 2033 | 155.4 | 86% | 92.6 | 62.7 | 4.7 |
| 2034 | 165 | 100% | 114.3 | 77.4 | 5.0 |

### Yıllık Karbon ve Navlun ETS Yükü Grafiği

```python
import matplotlib.pyplot as plt
import numpy as np

years = np.arange(2026, 2035)
klinker_cbam = [1.5, 3.4, 7.4, 18.2, 42.5, 57.6, 74.2, 92.6, 114.3]
cement_cbam = [1.0, 2.3, 5.0, 12.3, 28.8, 39.0, 50.2, 62.7, 77.4]
freight_ets = [2.6, 2.9, 3.2, 3.5, 3.8, 4.1, 4.4, 4.7, 5.0]

plt.figure(figsize=(10,6))
plt.plot(years, klinker_cbam, marker='o', label='Klinker CBAM ($/t)')
plt.plot(years, cement_cbam, marker='o', label='Çimento CBAM ($/t)')
plt.plot(years, freight_ets, marker='o', label='Navlun ETS ($/t)')
plt.title('Yıllık Karbon ve Navlun ETS Yükü (2026-2034)')
plt.xlabel('Yıl')
plt.ylabel('Maliyet ($/ton)')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()
``` 

## Son Teslim Maliyeti (CFR + CBAM + Navlun ETS) Tablo ve Grafik

Aşağıdaki tablo, AB limanlarına teslim edilen Türk çimento ürünlerinin toplam maliyetini yıllık bazda göstermektedir:

| Yıl | Klinker CFR $ | Dökme Çimento CFR $ | Ambalajlı Çimento CFR $ |
| :-- | :-- | :-- | :-- |
| 2026 | 76.16 | 84.17 | 100.67 |
| 2027 | 78.32 | 85.72 | 102.22 |
| 2028 | 82.65 | 88.75 | 105.25 |
| 2029 | 93.72 | 96.33 | 112.83 |
| 2030 | 118.31 | 113.07 | 129.57 |
| 2031 | 133.65 | 123.55 | 140.05 |
| 2032 | 150.61 | 135.11 | 151.61 |
| 2033 | 169.30 | 147.85 | 164.35 |
| 2034 | 191.29 | 162.83 | 179.33 |

### Son Teslim Maliyeti Grafiği

```python
import matplotlib.pyplot as plt
import numpy as np

years = np.arange(2026, 2035)
klinker_cfr = [76.16, 78.32, 82.65, 93.72, 118.31, 133.65, 150.61, 169.30, 191.29]
bulk_cement_cfr = [84.17, 85.72, 88.75, 96.33, 113.07, 123.55, 135.11, 147.85, 162.83]
bagged_cement_cfr = [100.67, 102.22, 105.25, 112.83, 129.57, 140.05, 151.61, 164.35, 179.33]

plt.figure(figsize=(10,6))
plt.plot(years, klinker_cfr, marker='o', label='Klinker CFR ($/t)')
plt.plot(years, bulk_cement_cfr, marker='o', label='Dökme Çimento CFR ($/t)')
plt.plot(years, bagged_cement_cfr, marker='o', label='Ambalajlı Çimento CFR ($/t)')
plt.title('Son Teslim Maliyeti (2026-2034)')
plt.xlabel('Yıl')
plt.ylabel('Maliyet ($/ton)')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()
``` 