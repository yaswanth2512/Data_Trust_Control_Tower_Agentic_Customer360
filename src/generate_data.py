from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

random.seed(42)


FIRST_NAMES = [
    "Aarav",
    "Ananya",
    "Rahul",
    "Priya",
    "Vikram",
    "Sneha",
    "Kiran",
    "Meera",
    "Arjun",
    "Nisha",
    "Rohit",
    "Pooja",
]
LAST_NAMES = [
    "Sharma",
    "Patel",
    "Singh",
    "Reddy",
    "Menon",
    "Iyer",
    "Gupta",
    "Das",
    "Nair",
    "Kumar",
]
CITIES = ["Bengaluru", "Hyderabad", "Chennai", "Pune", "Mumbai", "Delhi", "Kolkata"]
SEGMENTS = ["Retail", "SMB", "Enterprise", "Government"]
CHANNELS = ["Branch", "Web", "Mobile", "Partner"]
PRODUCTS = ["Savings", "Credit Card", "Loan", "Insurance", "Investment"]


def messy_email(first: str, last: str, i: int) -> str:
    domains = ["gmail.com", "outlook.com", "company.in", "mail.com"]
    email = f"{first}.{last}{i}@{random.choice(domains)}".lower()
    if random.random() < 0.04:
        return ""
    if random.random() < 0.05:
        return email.replace("@", "")
    return email


def messy_phone() -> str:
    phone = "9" + "".join(random.choice("0123456789") for _ in range(9))
    if random.random() < 0.05:
        return phone[:8]
    if random.random() < 0.04:
        return ""
    if random.random() < 0.15:
        return f"+91 {phone[:5]} {phone[5:]}"
    return phone


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    customers = []
    for i in range(1, 501):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        city = random.choice(CITIES)
        state = {
            "Bengaluru": "KA",
            "Hyderabad": "TS",
            "Chennai": "TN",
            "Pune": "MH",
            "Mumbai": "MH",
            "Delhi": "DL",
            "Kolkata": "WB",
        }[city]
        signup = date(2023, 1, 1) + timedelta(days=random.randint(0, 900))
        customers.append(
            {
                "source_system": random.choice(["CRM", "CORE_BANKING", "WEB_PORTAL"]),
                "source_customer_id": f"CUST{i:05d}",
                "full_name": f"{first} {last}",
                "email": messy_email(first, last, i),
                "phone": messy_phone(),
                "city": city if random.random() > 0.03 else city.lower(),
                "state": state,
                "segment": random.choice(SEGMENTS),
                "signup_date": signup.isoformat(),
                "kyc_status": random.choice(["Verified", "Pending", "Verified", "Rejected"]),
                "annual_value": random.randint(5_000, 250_000),
            }
        )

    # Add realistic duplicates and conflicting attributes from different systems.
    for original in random.sample(customers, 45):
        duplicate = dict(original)
        duplicate["source_system"] = random.choice(["CRM", "CORE_BANKING", "WEB_PORTAL"])
        duplicate["source_customer_id"] = duplicate["source_customer_id"].replace("CUST", "DUP")
        if random.random() < 0.5:
            duplicate["full_name"] = duplicate["full_name"].upper()
        if random.random() < 0.4:
            duplicate["city"] = duplicate["city"].lower()
        if random.random() < 0.35:
            duplicate["kyc_status"] = "Pending"
        customers.append(duplicate)

    orders = []
    for i in range(1, 1601):
        cust = random.choice(customers)
        order_date = date(2024, 1, 1) + timedelta(days=random.randint(0, 570))
        orders.append(
            {
                "order_id": f"ORD{i:06d}",
                "source_customer_id": cust["source_customer_id"],
                "order_date": order_date.isoformat(),
                "product": random.choice(PRODUCTS),
                "channel": random.choice(CHANNELS),
                "revenue": random.randint(500, 75_000),
                "status": random.choice(["Completed", "Completed", "Completed", "Cancelled", "Returned"]),
            }
        )

    tickets = []
    for i in range(1, 351):
        cust = random.choice(customers)
        created = date(2024, 1, 1) + timedelta(days=random.randint(0, 570))
        tickets.append(
            {
                "ticket_id": f"TCK{i:05d}",
                "source_customer_id": cust["source_customer_id"],
                "created_date": created.isoformat(),
                "issue_type": random.choice(["KYC Update", "Failed Payment", "Address Change", "Duplicate Profile"]),
                "priority": random.choice(["Low", "Medium", "High"]),
                "sla_days": random.randint(1, 10),
                "status": random.choice(["Open", "Closed", "Closed", "In Progress"]),
            }
        )

    write_csv(DATA / "raw_customers.csv", customers)
    write_csv(DATA / "transactions.csv", orders)
    write_csv(DATA / "support_tickets.csv", tickets)


if __name__ == "__main__":
    main()
