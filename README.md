# P2PEvaluator

Procure-to-pay (P2P) surecleri icin siparis-fatura dogrulama ve eslestirme uygulamasi. Satin alma siparislerini (PO) ve faturalari CSV'den okur, Pydantic ile dogrular, gecerli siparisleri faturalarla karsilastirir ve sonuclari JSON olarak yazar.

Ayrintili tasarim icin `mimari.txt` dosyasina bakin.

## Gereksinimler

- Python 3.10+
- pydantic v2 (`pip install -r requirements.txt`)

## Calistirma

```bash
python3 main.py
```

## Girdi ve cikti

| Dosya | Aciklama |
|---|---|
| `orders_test.csv` | Siparis satirlari (ornek test verisi) |
| `invoices_test.csv` | Fatura satirlari (ornek test verisi) |
| `valid_orders.json` | Dogrulamayi gecen siparisler |
| `rejected_orders.json` | Reddedilen siparisler ve sebepleri |
| `rejected_invoices.json` | Reddedilen faturalar ve sebepleri |
| `matching_results.json` | Siparis-fatura eslestirme bulgulari |

Repodaki veriler tamamen sahte test verisidir.
