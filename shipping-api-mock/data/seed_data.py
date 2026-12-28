import json
from pathlib import Path
from random import choice, randint, seed
from datetime import date, timedelta

seed(42)

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)

branches = [
    {"branch_id": "BR-001", "name": "Riyadh", "city": "Riyadh", "manager": "Fahad Al-Qahtani"},
    {"branch_id": "BR-002", "name": "Jeddah", "city": "Jeddah", "manager": "Sara Al-Harbi"},
    {"branch_id": "BR-003", "name": "Dammam", "city": "Dammam", "manager": "Nasser Al-Dossari"},
    {"branch_id": "BR-004", "name": "Madinah", "city": "Madinah", "manager": "Maha Al-Otaibi"},
    {"branch_id": "BR-005", "name": "Abha", "city": "Abha", "manager": "Omar Al-Zahrani"},
]

customers = [
    {"customer_id": f"CUST-{i:04d}", "name": name, "city": city, "phone": f"+9665{randint(10000000, 99999999)}"}
    for i, (name, city) in enumerate(
        [
            ("Ahmed Ali", "Riyadh"),
            ("Sara Mohammed", "Jeddah"),
            ("Khaled Hassan", "Dammam"),
            ("Noura Saleh", "Riyadh"),
            ("Omar Fahad", "Abha"),
            ("Lina Sami", "Madinah"),
            ("Yousef Adel", "Jeddah"),
            ("Huda Nasser", "Dammam"),
            ("Majed Saeed", "Riyadh"),
            ("Reem Abdullah", "Madinah"),
            ("Faisal Hamad", "Abha"),
            ("Mona Ibrahim", "Jeddah"),
        ],
        start=1,
    )
]

statuses = ["delivered", "in_transit", "delayed", "returned", "cancelled"]
payment_methods = ["cash", "card", "wallet"]
return_reasons = ["customer_rejected", "wrong_address", "damaged_item", "delivery_failed"]

shipments = []
payments = []
returns = []

start_date = date(2026, 7, 1)

for i in range(1, 81):
    branch = choice(branches)
    customer = choice(customers)
    status = choice(statuses)
    created_at = start_date + timedelta(days=randint(0, 14))
    expected_delivery = created_at + timedelta(days=randint(1, 4))

    delivered_at = None
    if status == "delivered":
        delivered_at = expected_delivery + timedelta(days=choice([0, 0, 1]))
    elif status == "delayed":
        delivered_at = None
    elif status == "returned":
        delivered_at = None

    amount = randint(45, 350)

    shipment = {
        "shipment_id": f"SHP-{1000 + i}",
        "customer_id": customer["customer_id"],
        "customer_name": customer["name"],
        "branch_id": branch["branch_id"],
        "branch_name": branch["name"],
        "origin_city": branch["city"],
        "destination_city": customer["city"],
        "status": status,
        "created_at": created_at.isoformat(),
        "expected_delivery": expected_delivery.isoformat(),
        "delivered_at": delivered_at.isoformat() if delivered_at else None,
        "amount": float(amount),
        "weight_kg": round(randint(1, 20) + randint(0, 9) / 10, 1),
    }

    shipments.append(shipment)

    if status not in ["cancelled"]:
        payment_status = "paid" if status in ["delivered", "in_transit"] else choice(["paid", "pending", "refunded"])
        payments.append(
            {
                "payment_id": f"PAY-{5000 + i}",
                "shipment_id": shipment["shipment_id"],
                "branch_id": branch["branch_id"],
                "branch_name": branch["name"],
                "amount": shipment["amount"],
                "method": choice(payment_methods),
                "status": payment_status,
                "paid_at": shipment["delivered_at"] if payment_status == "paid" else None,
            }
        )

    if status == "returned":
        returns.append(
            {
                "return_id": f"RET-{7000 + i}",
                "shipment_id": shipment["shipment_id"],
                "branch_id": branch["branch_id"],
                "branch_name": branch["name"],
                "reason": choice(return_reasons),
                "created_at": (expected_delivery + timedelta(days=randint(1, 3))).isoformat(),
                "refund_amount": shipment["amount"] if choice([True, False]) else 0.0,
            }
        )


def save_json(filename: str, data):
    path = DATA_DIR / filename
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


save_json("branches.json", branches)
save_json("customers.json", customers)
save_json("shipments.json", shipments)
save_json("payments.json", payments)
save_json("returns.json", returns)

print("Data files generated successfully.")
print(f"branches: {len(branches)}")
print(f"customers: {len(customers)}")
print(f"shipments: {len(shipments)}")
print(f"payments: {len(payments)}")
print(f"returns: {len(returns)}")