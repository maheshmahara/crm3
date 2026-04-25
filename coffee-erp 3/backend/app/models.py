from sqlalchemy import Column, Integer, String, Numeric, Boolean, Date, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100))
    role = Column(String(20), default="viewer")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class InputParameter(Base):
    __tablename__ = "input_parameters"
    id = Column(Integer, primary_key=True)
    batch_name = Column(String(100), nullable=False)
    batch_date = Column(Date, default=func.current_date())
    created_by = Column(Integer, ForeignKey("users.id"))

    fresh_cherry_qty = Column(Numeric(12,3), default=0)
    fresh_cherry_price = Column(Numeric(12,2), default=0)
    dry_cherry_qty = Column(Numeric(12,3), default=0)
    dry_cherry_price = Column(Numeric(12,2), default=0)
    parchment_qty = Column(Numeric(12,3), default=0)
    parchment_price = Column(Numeric(12,2), default=0)
    green_bean_qty = Column(Numeric(12,3), default=0)
    green_bean_price = Column(Numeric(12,2), default=0)

    fresh_to_parchment_yield = Column(Numeric(6,4), default=0.30)
    dry_to_green_yield = Column(Numeric(6,4), default=0.50)
    parchment_to_green_yield = Column(Numeric(6,4), default=0.75)
    green_to_roasted_yield = Column(Numeric(6,4), default=0.85)
    cups_per_kg_roasted = Column(Numeric(8,2), default=50)

    transport_cost_per_kg = Column(Numeric(10,2), default=30)
    fresh_processing_cost_per_kg = Column(Numeric(10,2), default=20)
    dry_cleaning_cost_per_kg = Column(Numeric(10,2), default=10)
    hulling_electricity_per_kg = Column(Numeric(10,2), default=25)
    hulling_labour_per_kg = Column(Numeric(10,2), default=10)
    roasting_electricity_per_kg = Column(Numeric(10,2), default=25)
    roasting_labour_per_kg = Column(Numeric(10,2), default=10)
    packaging_cost_per_kg = Column(Numeric(10,2), default=60)
    cafe_variable_cost_per_cup = Column(Numeric(10,2), default=30)
    cup_selling_price = Column(Numeric(10,2), default=130)
    annual_fixed_cost = Column(Numeric(14,2), default=416000)

    status = Column(String(20), default="draft")
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    costing_result = relationship("CostingResult", back_populates="batch", uselist=False)

class Procurement(Base):
    __tablename__ = "procurement"
    id = Column(Integer, primary_key=True)
    batch_id = Column(Integer, ForeignKey("input_parameters.id"))
    source_type = Column(String(20), nullable=False)
    supplier_name = Column(String(100))
    quantity_kg = Column(Numeric(12,3), nullable=False)
    price_per_kg = Column(Numeric(10,2), nullable=False)
    purchase_date = Column(Date, default=func.current_date())
    invoice_ref = Column(String(50))
    transport_cost = Column(Numeric(12,2), default=0)
    notes = Column(Text)
    created_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ProcessingStage(Base):
    __tablename__ = "processing_stages"
    id = Column(Integer, primary_key=True)
    batch_id = Column(Integer, ForeignKey("input_parameters.id"))
    stage = Column(String(30), nullable=False)
    input_qty_kg = Column(Numeric(12,3))
    output_qty_kg = Column(Numeric(12,3))
    actual_yield = Column(Numeric(6,4))
    electricity_cost = Column(Numeric(12,2), default=0)
    labour_cost = Column(Numeric(12,2), default=0)
    other_cost = Column(Numeric(12,2), default=0)
    process_date = Column(Date, default=func.current_date())
    operator_name = Column(String(100))
    notes = Column(Text)
    created_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class CostingResult(Base):
    __tablename__ = "costing_results"
    id = Column(Integer, primary_key=True)
    batch_id = Column(Integer, ForeignKey("input_parameters.id"), unique=True)
    source_type = Column(String(20), nullable=False)
    roasted_output_kg = Column(Numeric(12,4))
    cups_produced = Column(Numeric(12,2))
    procurement_cost = Column(Numeric(14,2))
    transport_cost = Column(Numeric(14,2))
    processing_cost = Column(Numeric(14,2))
    hulling_cost = Column(Numeric(14,2))
    roasting_cost = Column(Numeric(14,2))
    packaging_cost = Column(Numeric(14,2))
    total_variable_cost = Column(Numeric(14,2))
    cost_per_roasted_kg = Column(Numeric(12,4))
    coffee_cost_per_cup = Column(Numeric(12,4))
    cup_sales_revenue = Column(Numeric(14,2))
    cafe_variable_cost = Column(Numeric(14,2))
    contribution_before_fixed = Column(Numeric(14,2))
    annual_fixed_cost = Column(Numeric(14,2))
    net_profit = Column(Numeric(14,2))
    net_margin = Column(Numeric(8,6))
    breakeven_cups_per_day = Column(Numeric(10,4))
    calculated_at = Column(DateTime(timezone=True), server_default=func.now())

    batch = relationship("InputParameter", back_populates="costing_result")

class Inventory(Base):
    __tablename__ = "inventory"
    id = Column(Integer, primary_key=True)
    item_type = Column(String(30), nullable=False)
    quantity_kg = Column(Numeric(12,3), default=0)
    location = Column(String(100), default="Main Warehouse")
    batch_ref = Column(String(50))
    last_updated = Column(DateTime(timezone=True), server_default=func.now())
    updated_by = Column(Integer, ForeignKey("users.id"))

class Sale(Base):
    __tablename__ = "sales"
    id = Column(Integer, primary_key=True)
    sale_date = Column(Date, default=func.current_date())
    product_type = Column(String(50), default="cafe_cup")
    quantity_cups = Column(Integer, default=0)
    quantity_kg = Column(Numeric(10,3), default=0)
    unit_price = Column(Numeric(10,2), nullable=False)
    customer_type = Column(String(50), default="retail")
    notes = Column(Text)
    recorded_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Expense(Base):
    __tablename__ = "expenses"
    id = Column(Integer, primary_key=True)
    expense_date = Column(Date, default=func.current_date())
    main_title = Column(String(100), nullable=False)
    sub_title = Column(String(100))
    gl_group = Column(String(50))
    amount = Column(Numeric(14,2), nullable=False)
    batch_id = Column(Integer, ForeignKey("input_parameters.id"))
    reference_no = Column(String(50))
    notes = Column(Text)
    recorded_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
