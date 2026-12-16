# P2PEvaluator

Procure-to-pay (P2P) süreçleri için sipariş-fatura doğrulama ve eşleştirme uygulaması. Satın alma siparşlerini (PO) ve faturaları CSV'den okur, Pydantic ile doğrular, geçerli siparişleri faturalarla karşılaştırır ve sonuçları JSON olarak yazar.

Ayrıntılı tasarım için `mimari.txt` dosyasına bakın.

## Gereksinimler

- Python 3.10+
- pydantic v2 (`pip install -r requirements.txt`)

## Çalıştırma

```bash
python3 main.py
```

## Girdi ve çıktı

| Dosya | Açıklama |
|---|---|
| `orders_test.csv` | Sipariş satırları (örnek test verisi) |
| `invoices_test.csv` | Fatura satırları (örnek test verisi) |
| `valid_orders.json` | Doğrulamayı geçen siparişler |
| `rejected_orders.json` | Reddedilen siparişler ve sebepleri |
| `rejected_invoices.json` | Reddedilen faturalar ve sebepleri |
| `matching_results.json` | Sipariş-fatura eşleştirme bulguları |

Repodaki veriler tamamen sahte test verisidir.
