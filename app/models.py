from sqlalchemy.sql import func

from app.database import Base
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Numeric,
    DateTime,
    Boolean,
    ForeignKey,
    CheckConstraint
)
from sqlalchemy.orm import relationship



class Product(Base):
    __tablename__ = "products"

    __table_args__ = (
        CheckConstraint("price > 0", name="ck_products_price_positive"),
        CheckConstraint(
            "stock_quantity >= 0",
            name="ck_products_stock_nonnegative"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(100), nullable=False)
    price = Column(Numeric(10, 2), nullable=False)
    stock_quantity = Column(Integer, default=0, nullable=False)

    is_active = Column(
        Boolean,
        default=True,
        nullable=False
    )

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    image_url = Column(String(500), nullable=True)


class InventoryMovement(Base):
    __tablename__ = "inventory_movements"

    __table_args__ = (
        CheckConstraint(
            "previous_quantity >= 0 AND new_quantity >= 0",
            name="ck_inventory_movements_stock_nonnegative"
        ),
        CheckConstraint(
            "quantity_change = new_quantity - previous_quantity",
            name="ck_inventory_movements_quantity_consistency"
        ),
        CheckConstraint(
            "movement_type IN ('sale', 'restock', 'correction', 'opening')",
            name="ck_inventory_movements_type_valid"
        ),
        CheckConstraint(
            "(movement_type = 'sale' AND quantity_change < 0) OR "
            "(movement_type = 'restock' AND quantity_change > 0) OR "
            "(movement_type = 'correction') OR "
            "(movement_type = 'opening' "
            "AND previous_quantity = 0 AND quantity_change > 0)",
            name="ck_inventory_movements_direction_valid"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    product_id = Column(
        Integer,
        ForeignKey("products.id"),
        nullable=False,
        index=True
    )

    movement_type = Column(String(30), nullable=False)
    quantity_change = Column(Integer, nullable=False)
    previous_quantity = Column(Integer, nullable=False)
    new_quantity = Column(Integer, nullable=False)
    reason = Column(String(255), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )




class Sale(Base):
    __tablename__ = "sales"

    __table_args__ = (
        CheckConstraint("total_amount >= 0", name="ck_sales_total_nonnegative"),
    )

    id = Column(Integer, primary_key=True, index=True)

    total_amount = Column(
        Numeric(12, 2),
        nullable=False,
        default=0
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    items = relationship(
        "SaleItem",
        back_populates="sale",
        cascade="all, delete-orphan"
    )
    customer_id = Column(
    Integer,
    ForeignKey("customers.id"),
    nullable=True,
    index=True
   )

    customer = relationship("Customer", back_populates="sales")



class SaleItem(Base):
    __tablename__ = "sale_items"

    __table_args__ = (
        CheckConstraint("quantity > 0", name="ck_sale_items_quantity_positive"),
        CheckConstraint("unit_price >= 0", name="ck_sale_items_unit_price_nonnegative"),
        CheckConstraint("subtotal >= 0", name="ck_sale_items_subtotal_nonnegative"),
        CheckConstraint(
            "subtotal = quantity * unit_price",
            name="ck_sale_items_subtotal_consistent"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    sale_id = Column(
        Integer,
        ForeignKey("sales.id"),
        nullable=False,
        index=True
    )

    product_id = Column(
        Integer,
        ForeignKey("products.id"),
        nullable=False,
        index=True
    )

    quantity = Column(Integer, nullable=False)

    unit_price = Column(Numeric(10, 2), nullable=False)

    subtotal = Column(Numeric(12, 2), nullable=False)

    sale = relationship(
        "Sale",
        back_populates="items"

    )



class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(150), nullable=False)
    phone = Column(String(30), nullable=True)
    email = Column(String(150), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    sales = relationship("Sale", back_populates="customer")


class User(Base):
    __tablename__ = "staff_users"

    __table_args__ = (
        CheckConstraint(
            "role IN ('admin', 'cashier')",
            name="ck_staff_users_role_valid"
        ),
    )        

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="cashier")
    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )


