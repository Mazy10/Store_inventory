import csv
from datetime import date
from decimal import Decimal


from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, Date

from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker, relationship

engine = create_engine("sqlite:///inventory.db", echo=False)
Session = sessionmaker(bind=engine)
session = Session()
Base = declarative_base()

class Brand(Base):
    __tablename__ = "brands"

    brand_id = Column(Integer, primary_key=True)
    brand_name = Column(String)

    def __repr__(self):
        return f"""
    Brand {self.brand_id}
    Name = {self.brand_name}
    """
class Product(Base):
    __tablename__ = "products"

    product_id = Column(Integer, primary_key=True)
    product_name = Column(String)
    product_quantity = Column(Integer)
    product_price = Column(Integer)
    date_updated = Column(Date)
    brand_id = Column(Integer, ForeignKey("brands.brand_id"))

    brand = relationship("Brand", backref="products")

    def __repr__(self):
        return f"""
    Product {self.product_id}
    Product Name = {self.product_name}
    Product Quantity = {self.product_quantity}
    Product Price = {self.product_price}
    Date Updated = {self.date_updated}
    Brand ID = {self.brand_id}
    """



Base.metadata.create_all(engine)

new_brands = []

with open("brands.csv", newline="") as csvfile:
    reader = csv.DictReader(csvfile)

    for row in reader:
        brand = Brand(
            brand_name=row["brand_name"].strip()
        )

        new_brands.append(brand)

if session.query(Brand).first() is None:
    session.add_all(new_brands)
    session.commit()

brands = {
    brand.brand_name: brand.brand_id
    for brand in session.query(Brand)
}

new_products = []

with open("inventory.csv", newline="") as csvfile:
    reader = csv.DictReader(csvfile, delimiter=",")

    for row in reader:
        product = Product(
            product_name=row["product_name"].strip(),
            product_quantity=int(row["product_quantity"]),
            product_price=int(Decimal(row["product_price"].replace("$", "")) * 100),
            date_updated=date.strptime(row["date_updated"], "%m/%d/%Y"),
            brand_id=brands[row["brand_name"].strip()]
        )

        new_products.append(product)

if session.query(Product).first() is None:
    session.add_all(new_products)
    session.commit()

