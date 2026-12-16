# P2PEvaluator

Procure-to-pay (P2P) surecleri icin siparis-fatura dogrulama ve eslestirme uygulamasi. Satin alma siparislerini (PO) ve faturalari CSV'den okur, Pydantic ile dogrular, gecerli siparisleri faturalarla karsilastirir ve sonuclari JSON olarak yazar.

Ayrintili tasarim icin `architecture.txt` dosyasina bakin.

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

---

## English

A purchase order and invoice validation and matching application for procure-to-pay (P2P) processes. It reads purchase orders (PO) and invoices from CSV, validates them with Pydantic, compares valid orders with invoices and writes the results as JSON.

See `architecture.txt` for the detailed design.

### Requirements

- Python 3.10+
- pydantic v2 (`pip install -r requirements.txt`)

### Running

```bash
python3 main.py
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
