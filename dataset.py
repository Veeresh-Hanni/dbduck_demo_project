import csv
import random
import uuid
from faker import Faker

fake = Faker()
TOTAL_RECORDS = 1_000_000_000
BATCH_SIZE = 100_000 
FILE_NAME = "billion_customers.csv"

def generate_batch(start_id, size):
    batch = []
    for i in range(size):
        customer_id = uuid.uuid4().hex
        name = fake.name()
        email = f"user{customer_id}_{uuid.uuid4().hex[:6]}@example.com"
        password = "hashed_password_placeholder"
        active = True
        role = "customer"
        batch.append([customer_id, name, email, password, active, role])
    return batch

print(f"Starting generation of {TOTAL_RECORDS} records...")

# Recommended: Write to CSV first, then use MSSQL 'BULK INSERT'
with open(FILE_NAME, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    # Header
    writer.writerow(['id', 'name', 'email', 'password', 'active', 'role'])
    
    for i in range(0, TOTAL_RECORDS, BATCH_SIZE):
        batch = generate_batch(i + 1, BATCH_SIZE)
        writer.writerows(batch)
        if (i + BATCH_SIZE) % 1_000_000 == 0:
            print(f"Progress: {i + BATCH_SIZE} / {TOTAL_RECORDS}")