-- ====================================================
-- COMPREHENSIVE SEED DATA
-- ====================================================

-- 1. USERS
INSERT INTO users (full_name, email, hashed_password, role) VALUES
('Super Admin', 'admin@scm.com', crypt('admin123', gen_salt('bf')), 'admin'),
('Quản trị viên', 'admin@restaurant.vn', crypt('admin123', gen_salt('bf')), 'admin'),
('Trần Quản Lý', 'warehouse@restaurant.vn', crypt('warehouse123', gen_salt('bf')), 'warehouse_manager'),
('Bếp Trưởng Gordon', 'chef@restaurant.vn', crypt('chef123', gen_salt('bf')), 'chef'),
('Nhân Viên Kho A', 'staff.a@restaurant.vn', crypt('staff123', gen_salt('bf')), 'staff'),
('Nhân Viên Kho B', 'staff.b@restaurant.vn', crypt('staff123', gen_salt('bf')), 'staff');

-- 2. CATEGORIES
INSERT INTO ingredient_categories (name, description) VALUES
('Rau củ', 'Các loại rau, củ, quả tươi sống'),
('Thịt', 'Thịt bò, heo, gà, cừu nhập khẩu và nội địa'),
('Hải sản', 'Cá, tôm, mực, cua hoàng đế'),
('Gia vị', 'Muối, đường, nước mắm, hạt tiêu, tương ớt'),
('Đồ uống', 'Bia, rượu vang, nước ngọt, soda'),
('Sữa & Phô mai', 'Sữa tươi, bơ sữa, phô mai Mozzarella'),
('Đồ khô', 'Gạo, mì ý, bún khô, miến');

-- 3. SUPPLIERS
INSERT INTO suppliers (name, contact_person, phone, email, address, rating, is_active) VALUES
('Công ty TNHH Thực phẩm Sạch ABC', 'Nguyễn Văn A', '0901234567', 'contact@abc.vn', 'Quận 1, TP.HCM', 4.5, true),
('Hợp tác xã Rau sạch Đà Lạt', 'Trần Thị B', '0907654321', 'sales@dalatveggie.vn', 'Đà Lạt, Lâm Đồng', 4.8, true),
('Công ty Hải sản Vũng Tàu', 'Lê Văn C', '0912345678', 'info@vthaisan.vn', 'Vũng Tàu', 4.2, true),
('Kho Rượu Nhập Khẩu Vin', 'Hoàng Vang', '0988777666', 'sales@vin.com', 'Quận 2, TP.HCM', 4.9, true),
('Nhà phân phối Gia Vị Chợ Lớn', 'Chú Ba', '0933222111', 'cholon@giavi.vn', 'Quận 5, TP.HCM', 3.9, true);

-- 4. INGREDIENTS
INSERT INTO ingredients (sku, name, category_id, default_supplier_id, unit, unit_cost, min_stock_level, shelf_life_days)
SELECT 'ING-001', 'Thịt Bò Mỹ (Tenderloin)', id, (SELECT id FROM suppliers WHERE name = 'Công ty TNHH Thực phẩm Sạch ABC'), 'kg', 450000, 20, 15
FROM ingredient_categories WHERE name = 'Thịt';

INSERT INTO ingredients (sku, name, category_id, default_supplier_id, unit, unit_cost, min_stock_level, shelf_life_days)
SELECT 'ING-002', 'Cà chua Cherry Đà Lạt', id, (SELECT id FROM suppliers WHERE name = 'Hợp tác xã Rau sạch Đà Lạt'), 'kg', 35000, 10, 5
FROM ingredient_categories WHERE name = 'Rau củ';

INSERT INTO ingredients (sku, name, category_id, default_supplier_id, unit, unit_cost, min_stock_level, shelf_life_days)
SELECT 'ING-003', 'Tôm Hùm Alaska', id, (SELECT id FROM suppliers WHERE name = 'Công ty Hải sản Vũng Tàu'), 'kg', 1250000, 15, 3
FROM ingredient_categories WHERE name = 'Hải sản';

INSERT INTO ingredients (sku, name, category_id, default_supplier_id, unit, unit_cost, min_stock_level, shelf_life_days)
SELECT 'ING-004', 'Nước Mắm Phú Quốc 40 Độ Đạm', id, (SELECT id FROM suppliers WHERE name = 'Nhà phân phối Gia Vị Chợ Lớn'), 'l', 85000, 50, 365
FROM ingredient_categories WHERE name = 'Gia vị';

INSERT INTO ingredients (sku, name, category_id, default_supplier_id, unit, unit_cost, min_stock_level, shelf_life_days)
SELECT 'ING-005', 'Rượu Vang Đỏ Cabernet', id, (SELECT id FROM suppliers WHERE name = 'Kho Rượu Nhập Khẩu Vin'), 'piece', 550000, 30, 1000
FROM ingredient_categories WHERE name = 'Đồ uống';

-- Thêm nhiều nguyên liệu khác
INSERT INTO ingredients (sku, name, category_id, default_supplier_id, unit, unit_cost, min_stock_level, shelf_life_days)
SELECT 'ING-006', 'Cá Hồi Na Uy', id, (SELECT id FROM suppliers WHERE name = 'Công ty Hải sản Vũng Tàu'), 'kg', 380000, 10, 5
FROM ingredient_categories WHERE name = 'Hải sản';

INSERT INTO ingredients (sku, name, category_id, default_supplier_id, unit, unit_cost, min_stock_level, shelf_life_days)
SELECT 'ING-007', 'Xà lách Romaine', id, (SELECT id FROM suppliers WHERE name = 'Hợp tác xã Rau sạch Đà Lạt'), 'kg', 25000, 5, 3
FROM ingredient_categories WHERE name = 'Rau củ';

-- 5. PURCHASE ORDERS & ITEMS
-- Đơn hàng 1: Đã nhận
INSERT INTO purchase_orders (po_number, supplier_id, status, total_amount, created_by)
SELECT 'PO-2026-001', (SELECT id FROM suppliers WHERE name = 'Công ty TNHH Thực phẩm Sạch ABC'), 'received', 9000000, (SELECT id FROM users WHERE role='admin');

INSERT INTO purchase_order_items (purchase_order_id, ingredient_id, quantity_ordered, quantity_received, unit_price)
SELECT (SELECT id FROM purchase_orders WHERE po_number = 'PO-2026-001'), (SELECT id FROM ingredients WHERE sku = 'ING-001'), 20, 20, 450000;

-- Đơn hàng 2: Đang chờ (Submitted)
INSERT INTO purchase_orders (po_number, supplier_id, status, total_amount, created_by)
SELECT 'PO-2026-002', (SELECT id FROM suppliers WHERE name = 'Hợp tác xã Rau sạch Đà Lạt'), 'submitted', 1050000, (SELECT id FROM users WHERE role='warehouse_manager');

INSERT INTO purchase_order_items (purchase_order_id, ingredient_id, quantity_ordered, quantity_received, unit_price)
SELECT (SELECT id FROM purchase_orders WHERE po_number = 'PO-2026-002'), (SELECT id FROM ingredients WHERE sku = 'ING-002'), 30, 0, 35000;

-- 6. INVENTORY BATCHES
INSERT INTO inventory_batches (ingredient_id, purchase_order_item_id, batch_code, quantity_received, quantity_remaining, unit_cost, expiry_date, storage_location)
SELECT 
    (SELECT id FROM ingredients WHERE sku = 'ING-001'),
    (SELECT id FROM purchase_order_items WHERE quantity_received > 0 LIMIT 1),
    'BATCH-2026-01-A', 
    20, 
    12, -- Đã dùng 8
    450000, 
    CURRENT_DATE + INTERVAL '10 days',
    'Kho Lạnh A1';

INSERT INTO inventory_batches (ingredient_id, batch_code, quantity_received, quantity_remaining, unit_cost, expiry_date, storage_location)
SELECT 
    (SELECT id FROM ingredients WHERE sku = 'ING-004'),
    'BATCH-2025-12-Z', 
    100, 
    45, 
    85000, 
    CURRENT_DATE + INTERVAL '180 days',
    'Kho Khô K2';

-- 7. STOCK TRANSACTIONS
INSERT INTO stock_transactions (batch_id, ingredient_id, transaction_type, quantity, reason, performed_by)
SELECT 
    (SELECT id FROM inventory_batches WHERE batch_code = 'BATCH-2026-01-A'),
    (SELECT id FROM ingredients WHERE sku = 'ING-001'),
    'stock_out', 
    8, 
    'Xuất thịt bò phục vụ tiệc cưới cuối tuần',
    (SELECT id FROM users WHERE role='chef');

INSERT INTO stock_transactions (batch_id, ingredient_id, transaction_type, quantity, reason, performed_by)
SELECT 
    (SELECT id FROM inventory_batches WHERE batch_code = 'BATCH-2025-12-Z'),
    (SELECT id FROM ingredients WHERE sku = 'ING-004'),
    'waste', 
    5, 
    'Bể chai nước mắm trong quá trình vận chuyển',
    (SELECT id FROM users WHERE role='staff' LIMIT 1);
