"""Database bootstrap and binding for the full stack DBDuck showcase app."""

from __future__ import annotations

from typing import Type
from uuid import uuid4

from DBDuck import UDOM
from DBDuck.models import UModel

from core.config import get_env
from core.time import utc_sql_timestamp
from models import ALL_MODELS, Customer, Order, OrderItem, OrderTag, Product, Profile, Tag
from services.identity import normalize_email



def build_db() -> UDOM:
    return UDOM(
            db_type=get_env("APP_DB_TYPE", "sql"),
            db_instance=get_env("APP_DB_INSTANCE", "sqlite"),
            url=get_env("APP_DB_URL", ""),
            log_level=get_env("APP_LOG_LEVEL", "ERROR"),
    )


def bind_models(db: UDOM) -> None:
    for model in ALL_MODELS:
        model.bind(db)


# def bootstrap_schema(db: UDOM) -> None:
#     db.execute(
#         """
#         CREATE TABLE IF NOT EXISTS customers (
#             id INTEGER PRIMARY KEY,
#             name TEXT NOT NULL,
#             email TEXT NOT NULL UNIQUE,
#             password TEXT NOT NULL,
#             active INTEGER DEFAULT 1,
#             role TEXT DEFAULT 'customer'
#         )
#         """
#     )
#     try:
#         db.execute("ALTER TABLE customers ADD COLUMN role TEXT DEFAULT 'customer'")
#     except Exception:
#         pass
#     try:
#         db.execute("UPDATE customers SET role = 'customer' WHERE role IS NULL")
#     except Exception:
#         pass
#     db.execute(
#         """
#         CREATE TABLE IF NOT EXISTS profiles (
#             id INTEGER PRIMARY KEY,
#             customer_id INTEGER NOT NULL,
#             bio TEXT NOT NULL,
#             avatar TEXT NOT NULL DEFAULT 'None',
#             FOREIGN KEY (customer_id) REFERENCES customers (id)
#         )
#         """
#     )
#     try:
#         db.execute("ALTER TABLE profiles ADD COLUMN avatar TEXT NOT NULL DEFAULT 'None'")
#     except Exception:
#         pass
#     try:
#         db.execute("UPDATE profiles SET avatar = 'None' WHERE avatar IS NULL")
#     except Exception:
#         pass
#     db.execute(
#         """
#         CREATE TABLE IF NOT EXISTS products (
#             id INTEGER PRIMARY KEY,
#             name TEXT NOT NULL,
#             price REAL NOT NULL,
#             active INTEGER DEFAULT 1
#         )
#         """
#     )
#     db.execute(
#         """
#         CREATE TABLE IF NOT EXISTS orders (
#             id INTEGER PRIMARY KEY,
#             customer_id INTEGER NOT NULL,
#             paid INTEGER DEFAULT 0,
#             status TEXT DEFAULT 'pending',
#             created_at TEXT,
#             payment_provider TEXT DEFAULT '',
#             payment_order_id TEXT DEFAULT '',
#             payment_id TEXT DEFAULT '',
#             FOREIGN KEY (customer_id) REFERENCES customers (id)
#         )
#         """
#     )
#     for statement in (
#         "ALTER TABLE orders ADD COLUMN payment_provider TEXT DEFAULT ''",
#         "ALTER TABLE orders ADD COLUMN payment_order_id TEXT DEFAULT ''",
#         "ALTER TABLE orders ADD COLUMN payment_id TEXT DEFAULT ''",
#     ):
#         try:
#             db.execute(statement)
#         except Exception:
#             pass
#     db.execute(
#         """
#         CREATE TABLE IF NOT EXISTS orderitems (
#             id INTEGER PRIMARY KEY,
#             order_id INTEGER NOT NULL,
#             product_id INTEGER NOT NULL,
#             quantity INTEGER NOT NULL DEFAULT 1,
#             FOREIGN KEY (order_id) REFERENCES orders (id),
#             FOREIGN KEY (product_id) REFERENCES products (id)
#         )
#         """
#     )
#     db.execute(
#         """
#         CREATE TABLE IF NOT EXISTS tags (
#             id INTEGER PRIMARY KEY,
#             name TEXT NOT NULL UNIQUE
#         )
#         """
#     )
#     db.execute(
#         """
#         CREATE TABLE IF NOT EXISTS ordertags (
#             id INTEGER PRIMARY KEY,
#             order_id INTEGER NOT NULL,
#             tag_id INTEGER NOT NULL,
#             FOREIGN KEY (order_id) REFERENCES orders (id),
#             FOREIGN KEY (tag_id) REFERENCES tags (id)
#         )
#         """
#     )


def next_id(db: UDOM, model_cls: Type[UModel]) -> int:
    row = model_cls.query(db).order("id", "DESC").first()
    return int(row.id) + 1 if row else 1


def seed_demo_data(db: UDOM) -> None:
    if Customer.query(db).count() > 0:
        existing_customers = Customer.query(db).order("id", "ASC").find()
        if not any(normalize_email(item.email.lower()) == "admin@dbduck.app" for item in existing_customers):
            admin_id = uuid4().hex
            profile_id = uuid4().hex
            Customer(
                id=admin_id,
                name="DBDuck Admin",
                email="admin@dbduck.app",
                password="admin123",
                active=True,
                role="admin",
            ).save(db=db)
            Profile(id=profile_id, customer_id=admin_id, bio="Admin account for the showcase app").save(db=db)
        return

    with db.transaction():
        customer_1_id = uuid4().hex
        customer_2_id = uuid4().hex
        customer_3_id = uuid4().hex

        Customer(id=customer_1_id, name="Asha", email="asha@example.com", password="secret123", active=True, role="customer").save(db=db)
        Profile(id=uuid4().hex, customer_id=customer_1_id, bio="Loves clean APIs and SQLite demos").save(db=db)

        Customer(id=customer_2_id, name="Ishan", email="ishan@example.com", password="secret123", active=True, role="customer").save(db=db)
        Profile(id=uuid4().hex, customer_id=customer_2_id, bio="Builds internal tools with FastAPI").save(db=db)

        Customer(id=customer_3_id, name="DBDuck Admin", email="admin@dbduck.app", password="admin123", active=True, role="admin").save(db=db)
        Profile(id=uuid4().hex, customer_id=customer_3_id, bio="Admin account for the showcase app").save(db=db)

        Product(id=1, name="DBDuck Mug", price=299.0, active=True).save(db=db)
        Product(id=2, name="DBDuck Hoodie", price=1499.0, active=True).save(db=db)
        Product(id=3, name="DBDuck Stickers", price=99.0, active=True).save(db=db)

        Order(id=1, customer_id=customer_1_id, paid=True, status="completed", created_at=utc_sql_timestamp()).save(db=db)
        OrderItem(id=1, order_id=1, product_id=1, quantity=2).save(db=db)
        OrderItem(id=2, order_id=1, product_id=3, quantity=1).save(db=db)

        Order(id=2, customer_id=customer_2_id, paid=False, status="pending", created_at=utc_sql_timestamp()).save(db=db)
        OrderItem(id=3, order_id=2, product_id=2, quantity=1).save(db=db)

        Tag(id=1, name="priority").save(db=db)
        Tag(id=2, name="gift").save(db=db)
        OrderTag(id=1, order_id=1, tag_id=1).save(db=db)
        OrderTag(id=2, order_id=2, tag_id=2).save(db=db)
