from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from enum import Enum
from pydantic import BaseModel, Field, ValidationError, field_validator, model_validator
from collections import defaultdict
import csv
from typing import Any
import json
from settings import Settings
from fastapi import FastAPI, HTTPException

class Currency(str, Enum):
    USD = "USD"
    EUR = "EUR"
    GBP = "GBP"
    TRY = "TRY"

DATE_FORMATS = ["%Y-%m-%d"]
TR_MESSAGES: dict[str, str] = {
    "Value error": "Hata"
}

class LineItem(BaseModel):
    material_no: str
    quantity: int
    price: Decimal

    @property
    def total(self) -> Decimal:
        return self.quantity * self.price

    @field_validator("quantity", mode="before")
    @classmethod
    def check_quantity(cls, v: Any) -> int:
        if isinstance(v, float) and not v.is_integer():
            raise ValueError(f"Miktar tam sayı olmalıdır: {v!r}")
        try:
            return int(v)
        except (TypeError, ValueError):
                raise ValueError(f"Miktar geçerli bir sayı olmalıdır: {v!r}")

class PurchaseOrder(BaseModel):
    po_number: str = Field(pattern=r"^PO-\d{6}$")
    vendor_id: str
    currency: Currency
    order_date: date
    delivery_date: date
    items: list[LineItem]
    total_amount: Decimal

    @field_validator("order_date")
    def check_order_date(cls, v: date) -> date:
        if v > date.today():
            raise ValueError("Sipariş tarihi bugünden sonra olamaz.")
        return v

    @model_validator(mode="after")
    def check_dates(self):
        if self.delivery_date < self.order_date:
            raise ValueError("Teslimat tarihi sipariş tarihinden önce olamaz.")
        return self

    @model_validator(mode="after")
    def check_amounts(self):
        if self.total_amount < Decimal("0.00"):
            raise ValueError("Toplam tutar negatif olamaz.")
        elif self.total_amount != sum(item.total for item in self.items):
            raise ValueError("Toplam tutar, kalemlerin toplamı ile eşleşmiyor.")
        elif any(item.total < Decimal("0.00") for item in self.items):
            raise ValueError("Kalemlerin toplam tutarı negatif olamaz.")
        elif any(item.total != item.quantity * item.price for item in self.items):
            raise ValueError("Kalemlerin toplam tutarı, miktar ve fiyat çarpımı ile eşleşmiyor.")
        elif any(item.quantity <= 0 for item in self.items):
            raise ValueError("Kalemlerin miktarı sıfırdan büyük olmalıdır.")
        elif any(item.price <= Decimal("0.00") for item in self.items):
            raise ValueError("Kalemlerin fiyatı sıfırdan büyük olmalıdır.")
        elif any(len(item.material_no) < 3 for item in self.items):
            raise ValueError("Kalemlerin malzeme numarası 3 haneden kısa olamaz")
        return self

    @field_validator("items", mode="after")
    def check_items(cls, v: list[LineItem]) -> list[LineItem]:
        material_nos = [item.material_no for item in v]
        if len(material_nos) != len(set(material_nos)):
            raise ValueError("Kalemlerin malzeme numaraları benzersiz olmalıdır.")
        return v

    @field_validator("order_date", "delivery_date", mode="before")
    @classmethod
    def parse_dates(cls, v: Any) -> date:
        if isinstance(v, date):
            return v
        if isinstance(v, str):
            for fmt in DATE_FORMATS:
                try:
                    return datetime.strptime(v.strip(), fmt).date()
                except ValueError:
                    continue
        raise ValueError(f"Tarih formatı geçersiz: {v!r}")

    @field_validator("total_amount", mode="before")
    @classmethod
    def check_total_amount(cls, v: Any) -> Decimal:
        try:
            return Decimal(str(v).strip())
        except (InvalidOperation, ValueError):
            raise ValueError(f"Toplam tutar geçerli bir sayı olmalıdır (kalem değerleri hesaplanamadı): {v!r}")

    @field_validator("vendor_id", mode="before")
    @classmethod
    def check_vendor_id(cls, v: Any) -> str:
        if not isinstance(v, str) or not v.strip():
            raise ValueError(f"Tedarikçi ID geçerli bir string olmalıdır: {v!r}")
        return v.strip()

    @field_validator("vendor_id", mode="after")
    @classmethod
    def check_vendor_id_uppercase(cls, v: str) -> str:
        return v.upper()

    @field_validator("po_number", mode="before")
    @classmethod
    def check_po_number(cls, v: Any) -> str:
        if not isinstance(v, str) or not v.strip():
            raise ValueError(f"Sipariş numarası geçerli bir string olmalıdır: {v!r}")
        return v.strip().upper()



class Invoice(BaseModel):
    invoice_number: str = Field(pattern=r"^INV-\d{6}$")
    po_number: str = Field(pattern=r"^PO-\d{6}$")
    vendor_id: str
    buyer_id: str
    currency: Currency
    order_date: date
    invoice_date: date
    items: list[LineItem]
    total_amount: Decimal

    @field_validator("po_number", mode="before")
    @classmethod
    def normalize_po_number(cls, v: Any) -> Any:
        return v.strip().upper() if isinstance(v, str) else v

    @field_validator("invoice_date", "order_date", mode="before")
    @classmethod
    def parse_dates(cls, v: Any) -> date:
        if isinstance(v, date):
            return v
        if isinstance(v, str):
            for fmt in DATE_FORMATS:
                try:
                    return datetime.strptime(v.strip(), fmt).date()
                except ValueError:
                    continue
        raise ValueError(f"Tarih formatı geçersiz: {v!r}")

    @field_validator("order_date")
    def check_order_date(cls, v: date) -> date:
        if v > date.today():
            raise ValueError("Sipariş tarihi bugünden sonra olamaz.")
        return v

    @field_validator("order_date", mode="before")
    @classmethod
    def parse_order_date(cls, v: Any) -> date:
        if isinstance(v, date):
            return v
        if isinstance(v, str):
            for fmt in DATE_FORMATS:
                try:
                    return datetime.strptime(v.strip(), fmt).date()
                except ValueError:
                    continue
        raise ValueError(f"Tarih formatı geçersiz: {v!r}")

    @field_validator("invoice_date")
    @classmethod
    def check_invoice_date(cls, v: date) -> date:
        if v > date.today():
            raise ValueError("Fatura tarihi bugünden sonra olamaz.")
        return v

    @model_validator(mode="after")
    def check_dates(self):
        if self.invoice_date < self.order_date:
            raise ValueError("Fatura tarihi sipariş tarihinden önce olamaz.")
        return self

    @model_validator(mode="after")
    def check_amounts(self):
        if self.total_amount < Decimal("0.00"):
            raise ValueError("Toplam tutar negatif olamaz.")
        elif self.total_amount != sum(item.total for item in self.items):
            raise ValueError("Toplam tutar, kalemlerin toplamı ile eşleşmiyor.")
        elif any(item.total < Decimal("0.00") for item in self.items):
            raise ValueError("Kalemlerin toplam tutarı negatif olamaz.")
        elif any(item.total != item.quantity * item.price for item in self.items):
            raise ValueError("Kalemlerin toplam tutarı, miktar ve fiyat çarpımı ile eşleşmiyor.")
        elif any(item.quantity <= 0 for item in self.items):
            raise ValueError("Kalemlerin miktarı sıfırdan büyük olmalıdır.")
        elif any(item.price <= Decimal("0.00") for item in self.items):
            raise ValueError("Kalemlerin fiyatı sıfırdan büyük olmalıdır.")
        elif any(len(item.material_no) < 3 for item in self.items):
            raise ValueError("Kalemlerin malzeme numarası 3 haneden kısa olamaz")
        return self

    @field_validator("vendor_id", "buyer_id", mode="after")
    @classmethod
    def check_ids(cls, v: str) -> str:
        if not v.strip():
            raise ValueError(f"ID geçerli bir string olmalıdır: {v!r}")
        return v.strip()

    @field_validator("vendor_id", "buyer_id", mode="after")
    @classmethod
    def check_ids_uppercase(cls, v: str) -> str:
        return v.upper()

with open("orders_test.csv", mode="r", newline="", encoding="utf-8") as file:
    order_rows = list(csv.DictReader(file))

with open("invoices_test.csv", mode="r", newline="", encoding="utf-8") as file:
    invoice_rows = list(csv.DictReader(file))

grouped: defaultdict[str, list[dict[str, str]]] = defaultdict(list)
for row in order_rows:
    grouped[row["po_number"]].append(row)

grouped_invoices: defaultdict[str, list[dict[str, str]]] = defaultdict(list)
for row in invoice_rows:
    grouped_invoices[row["invoice_number"]].append(row)

def safe_total(items: list[dict[str, str]]) -> Decimal | None:
    """Kalem toplamını hesaplar; çevrilemeyen değer varsa None döner (hatayı Pydantic raporlar)."""
    try:
        return sum((Decimal(r["quantity"]) * Decimal(r["unit_price"]) for r in items), Decimal("0"))
    except (InvalidOperation, TypeError):
        return None


orders_data: list[dict[str, Any]] = [
    {
        "po_number": po_number,
        "vendor_id": items[0]["vendor_id"],
        "currency": items[0]["currency"],
        "order_date": items[0]["order_date"],
        "delivery_date": items[0]["delivery_date"],
        "total_amount": safe_total(items),
        "items": [
            {
                "material_no": r["material_no"],
                "quantity": r["quantity"],
                "price": r["unit_price"],
            }
            for r in items
        ],
    }
    for po_number, items in grouped.items()
]

invoices_data: list[dict[str, Any]] = [
    {
        "invoice_number": invoice_number,
        "po_number": inv_items[0]["po_number"],
        "vendor_id": inv_items[0]["vendor_id"],
        "buyer_id": inv_items[0]["buyer_id"],
        "currency": inv_items[0]["currency"],
        "order_date": inv_items[0]["order_date"],
        "invoice_date": inv_items[0]["invoice_date"],
        "total_amount": safe_total(inv_items),
        "items": [
            {
                "material_no": r["material_no"],
                "quantity": r["quantity"],
                "price": r["unit_price"],
            }
            for r in inv_items
        ],
    }
    for invoice_number, inv_items in grouped_invoices.items()
]

valid_orders: list[PurchaseOrder] = []
rejected_orders: list[dict[str, Any]] = []

valid_invoices: list[Invoice] = []
rejected_invoices: list[dict[str, Any]] = []

for data in orders_data:
    try:
        order = PurchaseOrder.model_validate(data)
        valid_orders.append(order)
    except ValidationError as e:
        rejected_orders.append({"data": data, "errors": e.errors()})

for data in invoices_data:
    try:
        invoice = Invoice.model_validate(data)
        valid_invoices.append(invoice)
    except ValidationError as e:
        rejected_invoices.append({"data": data, "errors": e.errors()})

def check_invoice_match(po_valid: PurchaseOrder, inv_valid: Invoice, tolerance: Decimal = Settings.match_tolerance) -> list[str]:
    issues: list[str] = []

    if po_valid.po_number != inv_valid.po_number:
        issues.append("Sipariş numarası eşleşmiyor")

    if po_valid.order_date != inv_valid.order_date:
        issues.append("Sipariş tarihi eşleşmiyor")

    if po_valid.currency != inv_valid.currency:
        issues.append("Para birimi eşleşmiyor")

    if po_valid.vendor_id != inv_valid.vendor_id:
        issues.append("Tedarikçi ID eşleşmiyor")

    diff = abs(po_valid.total_amount - inv_valid.total_amount)
    if diff > po_valid.total_amount * tolerance:
        issues.append(f"Toplam tutar farkı toleransı aşıyor: {diff}")

    po_items = {i.material_no: i for i in po_valid.items}
    inv_items = {i.material_no: i for i in inv_valid.items}

    for mat in po_items.keys() | inv_items.keys():
        p, v = po_items.get(mat), inv_items.get(mat)
        if p is None:
            issues.append(f"{mat}: faturada var, siparişte yok")
        elif v is None:
            issues.append(f"{mat}: siparişte var, faturada yok")
        elif p.quantity != v.quantity or p.price != v.price:
            issues.append(f"{mat}: miktar veya fiyat farklı")

    return issues

print("İnceleme Özeti\n")
print(f"Geçerli Siparişler: {len(valid_orders)}, Reddedilen Siparişler: {len(rejected_orders)}\n")
print(f"Geçerli Faturalar: {len(valid_invoices)}, Reddedilen Faturalar: {len(rejected_invoices)}\n")
print("Reddedilen Siparişleri Sebepleriyle Birlikte Ekli Dosyada Bulabilirsiniz.\n")
print("Reddedilen Faturaları Sebepleriyle Birlikte Ekli Dosyada Bulabilirsiniz.\n")
print("Geçerli Siparişler ve Faturalar Arasındaki Eşleşme Kontrolü Sonuçlarını Ekte Bulabilirsiniz.\n")

valid_orders_json = json.dumps([order.model_dump(mode="json") for order in valid_orders], indent=4, ensure_ascii=False)

rejected_orders_json = json.dumps(
    [
        {
            "po_number": r["data"]["po_number"],
            "errors": [
                f"Hata: {err['ctx']['error']}" if err["type"] == "value_error" else TR_MESSAGES.get(err["type"], err["msg"])
                for err in r["errors"]
            ],
        }
        for r in rejected_orders
    ],
    indent=4,
    ensure_ascii=False,
)

rejected_invoices_json = json.dumps(
    [
        {
            "invoice_number": r["data"]["invoice_number"],
            "errors": [
                f"Hata: {err['ctx']['error']}" if err["type"] == "value_error" else TR_MESSAGES.get(err["type"], err["msg"])
                for err in r["errors"]
            ],
        }
        for r in rejected_invoices
    ],
    indent=4,
    ensure_ascii=False,
)

matching_results_json = json.dumps(
    [
        {
            "po_number": po_valid.po_number,
            "invoice_number": inv_valid.invoice_number,
            "issues": check_invoice_match(po_valid, inv_valid),
        }
        for po_valid in valid_orders
        for inv_valid in valid_invoices
        if po_valid.po_number == inv_valid.po_number
    ],
    indent=4,
    ensure_ascii=False,
)

with open("valid_orders.json", "w", encoding="utf-8") as f:
    f.write(valid_orders_json)

with open("rejected_orders.json", "w", encoding="utf-8") as f:
    f.write(rejected_orders_json)

with open("matching_results.json", "w", encoding="utf-8") as f:
    f.write(matching_results_json)

with open("rejected_invoices.json", "w", encoding="utf-8") as f:
    f.write(rejected_invoices_json)

schema = PurchaseOrder.model_json_schema()
with open("purchase_order_schema.json", "w", encoding="utf-8") as f:
    json.dump(schema, f, indent=2, ensure_ascii=False)

app = FastAPI(title="P2P Evaluator API", version="1.0.0")
@app.post("/validate_purchase_order")
def validate_purchase_order(po_data: dict[str, Any]) -> dict[str, str]:
    try:
        po_valid = PurchaseOrder.model_validate(po_data)
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=e.errors(include_url=False, include_context=False))
    return {"status": "valid", "po_number": po_valid.po_number}

@app.post("/validate_invoice")
def validate_invoice(inv_data: dict[str, Any]) -> dict[str, str]:
    try:
        inv_valid = Invoice.model_validate(inv_data)
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=e.errors(include_url=False, include_context=False))
    return {"status": "valid", "invoice_number": inv_valid.invoice_number}

@app.post("/match_invoice")
def match_invoice(po_data: dict[str, Any], inv_data: dict[str, Any]) -> dict[str, Any]:
    try:
        po_valid = PurchaseOrder.model_validate(po_data)
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=e.errors(include_url=False, include_context=False))

    try:
        inv_valid = Invoice.model_validate(inv_data)
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=e.errors(include_url=False, include_context=False))

    issues = check_invoice_match(po_valid, inv_valid)
    return {
        "po_number": po_valid.po_number,
        "invoice_number": inv_valid.invoice_number,
        "issues": issues
    }

@app.post("/match_request")
def match_request(request_data: dict[str, Any]) -> dict[str, Any]:
    po_data = request_data.get("purchase_order")
    inv_data = request_data.get("invoice")

    if not po_data or not inv_data:
        raise HTTPException(status_code=400, detail="Hem purchase_order hem de invoice verisi sağlanmalıdır.")

    try:
        po_valid = PurchaseOrder.model_validate(po_data)
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=e.errors(include_url=False, include_context=False))

    try:
        inv_valid = Invoice.model_validate(inv_data)
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=e.errors(include_url=False, include_context=False))

    issues = check_invoice_match(po_valid, inv_valid)
    return {
        "po_number": po_valid.po_number,
        "invoice_number": inv_valid.invoice_number,
        "issues": issues
    }