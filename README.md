# P2PEvaluator

Procure-to-pay (P2P) süreçleri için sipariş-fatura doğrulama ve eşleştirme uygulaması. Satın alma siparişlerini (PO) ve faturaları CSV'den okur, Pydantic ile doğrular, geçerli siparişleri faturalarla karşılaştırır ve sonuçları JSON olarak yazar.

Ayrıntılı tasarım için `architecture.txt` dosyasına bakın.

## Gereksinimler

- Python 3.10+
- pydantic v2, pydantic-settings, fastapi (`pip install -r requirements.txt`)

## Çalıştırma

```bash
python3 main.py
```

API'yi başlatmak için uvicorn ayrıca kurulmalıdır:

```bash
pip install uvicorn
uvicorn main:app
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

---

## English

A purchase order and invoice validation and matching application for procure-to-pay (P2P) processes. It reads purchase orders (PO) and invoices from CSV, validates them with Pydantic, compares valid orders with invoices and writes the results as JSON.

See `architecture.txt` for the detailed design.

### Requirements

- Python 3.10+
- pydantic v2, pydantic-settings, fastapi (`pip install -r requirements.txt`)

### Running

```bash
python3 main.py
```

To start the API, uvicorn must be installed separately:

```bash
pip install uvicorn
uvicorn main:app
```

### Input and output

| File | Description |
|---|---|
| `orders_test.csv` | Order lines (sample test data) |
| `invoices_test.csv` | Invoice lines (sample test data) |
| `valid_orders.json` | Orders that passed validation |
| `rejected_orders.json` | Rejected orders and reasons |
| `rejected_invoices.json` | Rejected invoices and reasons |
| `matching_results.json` | Order-invoice matching findings |

All data in the repository is entirely fake test data.
