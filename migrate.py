import os
from DBDuck import UDOM
from models import Customer, Profile, Product, Order, OrderItem, Tag, OrderTag

db = UDOM(url=os.environ["DATABASE_URL"])
db.migrate_models(Customer, Profile, Product, Order, OrderItem, Tag, OrderTag)
