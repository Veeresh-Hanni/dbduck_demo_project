import time
from uuid import uuid4

from DBDuck import UDOM
from sqlalchemy import create_engine, text

from core.config import get_env, get_int_env
from models import Customer


URL = get_env("APP_DB_URL", "")
engine = create_engine(URL)
hash_db = UDOM(
    url=URL,
    log_level="ERROR",
    bcrypt_rounds=get_int_env("DBDUCK_BCRYPT_ROUNDS", 12),
)

TOTAL_RECORDS = 1_000_000
BATCH_SIZE = 1000


def seed_1_million():
    print("🚀 Starting 1 Million Record Ingestion...")
    start_time = time.time()

    conn = engine.connect()
    trans = conn.begin()
    try:
        for i in range(0, TOTAL_RECORDS, BATCH_SIZE):
            # please dont insert duplicate values for therwise it will fail due to unique constraint
            batch = [
                Customer._protect_sensitive_fields(
                    {
                        "id": uuid4().hex,
                        "name": f"Customer_Name_{j}",
                        "email": f"user_{j}@dbducktest.app",
                        "password": "plain_password_123",
                        "active": True,
                        "role": "customer",
                    },
                    hash_db,
                )
                for j in range(i + 1, min(i + BATCH_SIZE, TOTAL_RECORDS) + 1)
            ]

            conn.execute(
                text(
                    "INSERT INTO customers (id, name, email, password, active, role) "
                    "VALUES (:id, :name, :email, :password, :active, :role)"
                ),
                batch,
            )
            elapsed = time.time() - start_time
            print(f"✅ Inserted {i + len(batch)} / {TOTAL_RECORDS} | Elapsed: {elapsed:.2f}s")

        trans.commit()

    except KeyboardInterrupt:
        user = input("want to save inserted data? (y/n): ")
        if user.lower() == "y":
            print("Saving data before exit...")
            trans.commit()
            print("Data saved successfully. Exiting now.")
            print(f"TOTAL COUNT OF ROWS {Customer.query(hash_db).count()} | Total time: {time.time() - start_time:.2f} seconds")
        else:
            print("Exiting without saving...")
            trans.rollback()
    except Exception as e:
        trans.rollback()
        print(f"❌ Error during insertion: {e}")
        return
    finally:
        conn.close()
    
    print(f"🏁 Finished! Total time: {time.time() - start_time:.2f} seconds")


if __name__ == "__main__":
    seed_1_million()
