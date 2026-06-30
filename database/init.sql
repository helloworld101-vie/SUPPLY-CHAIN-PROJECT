-- ====================================================
-- RESTAURANT SUPPLY CHAIN MANAGEMENT - DATABASE SCHEMA
-- PostgreSQL 15+
-- ====================================================

-- Bật extension cần thiết
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ====================================================
-- ENUM TYPES
-- ====================================================
CREATE TYPE user_role AS ENUM ('admin', 'warehouse_manager', 'chef', 'staff');
CREATE TYPE po_status AS ENUM ('draft', 'submitted', 'approved', 'partially_received', 'received', 'cancelled');
CREATE TYPE transaction_type AS ENUM ('stock_in', 'stock_out', 'adjustment', 'waste', 'transfer');
CREATE TYPE unit_type AS ENUM ('kg', 'g', 'l', 'ml', 'piece', 'box', 'pack');

-- ====================================================
-- TABLE: users
-- ====================================================
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    full_name VARCHAR(150) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    role user_role NOT NULL DEFAULT 'staff',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ====================================================
-- TABLE: suppliers
-- ====================================================
CREATE TABLE suppliers (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(200) NOT NULL,
    contact_person VARCHAR(150),
    phone VARCHAR(30),
    email VARCHAR(150),
    address TEXT,
    tax_code VARCHAR(50),
    rating NUMERIC(2,1) DEFAULT 0 CHECK (rating >= 0 AND rating <= 5),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ====================================================
-- TABLE: ingredient_categories
-- ====================================================
CREATE TABLE ingredient_categories (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT
);

-- ====================================================
-- TABLE: ingredients
-- ====================================================
CREATE TABLE ingredients (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    sku VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(200) NOT NULL,
    category_id UUID REFERENCES ingredient_categories(id),
    default_supplier_id UUID REFERENCES suppliers(id),
    unit unit_type NOT NULL,
    unit_cost NUMERIC(12,2) NOT NULL DEFAULT 0,
    min_stock_level NUMERIC(12,2) NOT NULL DEFAULT 0,
    max_stock_level NUMERIC(12,2),
    shelf_life_days INTEGER,
    is_perishable BOOLEAN NOT NULL DEFAULT TRUE,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_ingredients_category ON ingredients(category_id);
CREATE INDEX idx_ingredients_sku ON ingredients(sku);

-- ====================================================
-- TABLE: purchase_orders
-- ====================================================
CREATE TABLE purchase_orders (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    po_number VARCHAR(50) UNIQUE NOT NULL,
    supplier_id UUID NOT NULL REFERENCES suppliers(id),
    status po_status NOT NULL DEFAULT 'draft',
    order_date DATE NOT NULL DEFAULT CURRENT_DATE,
    expected_delivery_date DATE,
    actual_delivery_date DATE,
    total_amount NUMERIC(14,2) NOT NULL DEFAULT 0,
    created_by UUID REFERENCES users(id),
    approved_by UUID REFERENCES users(id),
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_po_supplier ON purchase_orders(supplier_id);
CREATE INDEX idx_po_status ON purchase_orders(status);

-- ====================================================
-- TABLE: purchase_order_items
-- ====================================================
CREATE TABLE purchase_order_items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    purchase_order_id UUID NOT NULL REFERENCES purchase_orders(id) ON DELETE CASCADE,
    ingredient_id UUID NOT NULL REFERENCES ingredients(id),
    quantity_ordered NUMERIC(12,2) NOT NULL,
    quantity_received NUMERIC(12,2) NOT NULL DEFAULT 0,
    unit_price NUMERIC(12,2) NOT NULL,
    subtotal NUMERIC(14,2) GENERATED ALWAYS AS (quantity_ordered * unit_price) STORED
);

CREATE INDEX idx_poi_po ON purchase_order_items(purchase_order_id);
CREATE INDEX idx_poi_ingredient ON purchase_order_items(ingredient_id);

-- ====================================================
-- TABLE: inventory_batches
-- ====================================================
CREATE TABLE inventory_batches (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    ingredient_id UUID NOT NULL REFERENCES ingredients(id),
    purchase_order_item_id UUID REFERENCES purchase_order_items(id),
    batch_code VARCHAR(50) NOT NULL,
    quantity_received NUMERIC(12,2) NOT NULL,
    quantity_remaining NUMERIC(12,2) NOT NULL,
    unit_cost NUMERIC(12,2) NOT NULL,
    received_date DATE NOT NULL DEFAULT CURRENT_DATE,
    expiry_date DATE,
    storage_location VARCHAR(100),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_batch_ingredient ON inventory_batches(ingredient_id);
CREATE INDEX idx_batch_expiry ON inventory_batches(expiry_date);
CREATE INDEX idx_batch_received_date ON inventory_batches(received_date);

-- ====================================================
-- TABLE: stock_transactions
-- ====================================================
CREATE TABLE stock_transactions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    batch_id UUID NOT NULL REFERENCES inventory_batches(id),
    ingredient_id UUID NOT NULL REFERENCES ingredients(id),
    transaction_type transaction_type NOT NULL,
    quantity NUMERIC(12,2) NOT NULL,
    reason TEXT,
    performed_by UUID REFERENCES users(id),
    transaction_date TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_st_batch ON stock_transactions(batch_id);
CREATE INDEX idx_st_ingredient ON stock_transactions(ingredient_id);
CREATE INDEX idx_st_type ON stock_transactions(transaction_type);
CREATE INDEX idx_st_date ON stock_transactions(transaction_date);

-- ====================================================
-- TABLE: demand_forecasts
-- ====================================================
CREATE TABLE demand_forecasts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    ingredient_id UUID NOT NULL REFERENCES ingredients(id),
    forecast_date DATE NOT NULL,
    forecast_period VARCHAR(20) NOT NULL DEFAULT 'weekly',
    predicted_quantity NUMERIC(12,2) NOT NULL,
    actual_quantity NUMERIC(12,2),
    method VARCHAR(50) DEFAULT 'moving_average',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_forecast_ingredient ON demand_forecasts(ingredient_id);
CREATE INDEX idx_forecast_date ON demand_forecasts(forecast_date);

-- ====================================================
-- TRIGGER: auto update updated_at
-- ====================================================
CREATE OR REPLACE FUNCTION trigger_set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER set_updated_at_users BEFORE UPDATE ON users FOR EACH ROW EXECUTE FUNCTION trigger_set_updated_at();
CREATE TRIGGER set_updated_at_suppliers BEFORE UPDATE ON suppliers FOR EACH ROW EXECUTE FUNCTION trigger_set_updated_at();
CREATE TRIGGER set_updated_at_ingredients BEFORE UPDATE ON ingredients FOR EACH ROW EXECUTE FUNCTION trigger_set_updated_at();
CREATE TRIGGER set_updated_at_po BEFORE UPDATE ON purchase_orders FOR EACH ROW EXECUTE FUNCTION trigger_set_updated_at();
