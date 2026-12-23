from sqlalchemy import create_engine, Column, Integer, String, ForeignKey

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
    date_updated = Column(String)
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

if __name__ == "__main__":
    Base.metadata.create_all(engine)
