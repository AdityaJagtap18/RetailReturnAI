-- ============================================================
-- Retail Return Authorization System - Sample Data
-- ============================================================

-- RETURN REASONS
INSERT INTO return_reasons (reason_code, reason_description, auto_approve_eligible) VALUES
('DEFECTIVE',     'Product is defective or not working', 1);
INSERT INTO return_reasons (reason_code, reason_description, auto_approve_eligible) VALUES
('WRONG_ITEM',    'Received wrong item', 1);
INSERT INTO return_reasons (reason_code, reason_description, auto_approve_eligible) VALUES
('NOT_AS_DESC',   'Item not as described on website', 1);
INSERT INTO return_reasons (reason_code, reason_description, auto_approve_eligible) VALUES
('SIZE_FIT',      'Wrong size or poor fit', 0);
INSERT INTO return_reasons (reason_code, reason_description, auto_approve_eligible) VALUES
('CHANGED_MIND',  'Changed my mind', 0);
INSERT INTO return_reasons (reason_code, reason_description, auto_approve_eligible) VALUES
('DAMAGED_SHIP',  'Damaged during shipping', 1);
INSERT INTO return_reasons (reason_code, reason_description, auto_approve_eligible) VALUES
('BETTER_PRICE',  'Found better price elsewhere', 0);
INSERT INTO return_reasons (reason_code, reason_description, auto_approve_eligible) VALUES
('GIFT_RETURN',   'Returning unwanted gift', 0);

-- RETURN POLICIES
INSERT INTO return_policies (policy_name, category, max_days, condition_required, policy_text) VALUES
('Electronics Standard Return', 'Electronics', 30, 'GOOD',
'Electronics may be returned within 30 days of purchase in original working condition with all original packaging and accessories. Items showing physical damage, water damage, or tampering will not be accepted. Opened software and downloadable content are non-refundable. A 15% restocking fee applies to opened items. Receipt or order confirmation required. Defective items may qualify for immediate replacement or full refund within 30 days.');

INSERT INTO return_policies (policy_name, category, max_days, condition_required, policy_text) VALUES
('Clothing and Apparel Return', 'Clothing', 60, 'NEW',
'Clothing items may be returned within 60 days with original tags attached and in unworn, unwashed condition. Sale items are final sale and not eligible for return. Underwear, swimwear, and pierced jewelry are non-returnable for hygiene reasons. Items must be free of stains, odors, or alterations. Customer is responsible for return shipping unless item is defective or incorrect. Store credit will be issued for returns without receipt.');

INSERT INTO return_policies (policy_name, category, max_days, condition_required, policy_text) VALUES
('Home and Garden Return', 'Home', 30, 'GOOD',
'Home and garden items may be returned within 30 days of purchase. Items must be in original condition with all parts and accessories included. Assembled furniture cannot be returned unless defective. Seasonal items (holiday decorations, outdoor furniture) cannot be returned after the season ends. Hazardous materials including certain cleaning products and pesticides are non-returnable. Proof of purchase required for all returns.');

INSERT INTO return_policies (policy_name, category, max_days, condition_required, policy_text) VALUES
('Sports and Fitness Return', 'Sports', 45, 'GOOD',
'Sports and fitness equipment may be returned within 45 days in original condition. Exercise equipment must be unassembled and in original packaging. Protective gear including helmets, pads, and guards can only be returned if unused and in original packaging. Team sports equipment that has been used in games or practice is not eligible for return. Personalized or custom items are final sale. Customer must provide order number and reason for return.');

INSERT INTO return_policies (policy_name, category, max_days, condition_required, policy_text) VALUES
('General Merchandise Policy', NULL, 30, 'ANY',
'General merchandise may be returned within 30 days of purchase with valid proof of purchase. Items must be in resalable condition. Manager approval required for returns over $500. High-value customers with GOLD or PLATINUM loyalty status receive extended 45-day return windows. Customers with return rates exceeding 30% of total purchases may have returns flagged for additional review. Fraudulent returns will result in account suspension and possible legal action.');

-- CUSTOMERS
INSERT INTO retail_customers (name, email, phone, loyalty_tier, total_purchases, return_count, risk_score, profile_json) VALUES
('Alice Johnson', 'alice.johnson@email.com', '555-0101', 'PLATINUM', 12500.00, 2, 0.050,
'{"preferred_categories": ["Electronics","Home"], "member_since": "2019-03-15", "notes": "VIP customer"}');

INSERT INTO retail_customers (name, email, phone, loyalty_tier, total_purchases, return_count, risk_score, profile_json) VALUES
('Bob Smith', 'bob.smith@email.com', '555-0102', 'GOLD', 5800.00, 4, 0.150,
'{"preferred_categories": ["Sports","Clothing"], "member_since": "2020-07-22", "notes": "Regular customer"}');

INSERT INTO retail_customers (name, email, phone, loyalty_tier, total_purchases, return_count, risk_score, profile_json) VALUES
('Carol White', 'carol.white@email.com', '555-0103', 'SILVER', 2200.00, 6, 0.280,
'{"preferred_categories": ["Clothing"], "member_since": "2021-01-10", "notes": "High return rate"}');

INSERT INTO retail_customers (name, email, phone, loyalty_tier, total_purchases, return_count, risk_score, profile_json) VALUES
('David Brown', 'david.brown@email.com', '555-0104', 'BRONZE', 450.00, 5, 0.600,
'{"preferred_categories": ["Electronics"], "member_since": "2022-09-05", "notes": "New customer, multiple returns"}');

INSERT INTO retail_customers (name, email, phone, loyalty_tier, total_purchases, return_count, risk_score, profile_json) VALUES
('Emma Davis', 'emma.davis@email.com', '555-0105', 'GOLD', 7200.00, 1, 0.080,
'{"preferred_categories": ["Home","Sports"], "member_since": "2020-02-18", "notes": "Low risk customer"}');

INSERT INTO retail_customers (name, email, phone, loyalty_tier, total_purchases, return_count, risk_score, profile_json) VALUES
('Frank Wilson', 'frank.wilson@email.com', '555-0106', 'BRONZE', 320.00, 8, 0.750,
'{"preferred_categories": ["Electronics"], "member_since": "2023-04-01", "notes": "High risk - flagged for review"}');

INSERT INTO retail_customers (name, email, phone, loyalty_tier, total_purchases, return_count, risk_score, profile_json) VALUES
('Grace Lee', 'grace.lee@email.com', '555-0107', 'PLATINUM', 18000.00, 3, 0.030,
'{"preferred_categories": ["Clothing","Home"], "member_since": "2018-11-25", "notes": "Long-term VIP"}');

INSERT INTO retail_customers (name, email, phone, loyalty_tier, total_purchases, return_count, risk_score, profile_json) VALUES
('Henry Martinez', 'henry.martinez@email.com', '555-0108', 'SILVER', 1800.00, 3, 0.200,
'{"preferred_categories": ["Sports"], "member_since": "2021-06-14", "notes": "Average risk"}');

INSERT INTO retail_customers (name, email, phone, loyalty_tier, total_purchases, return_count, risk_score, profile_json) VALUES
('Isabella Taylor', 'isabella.taylor@email.com', '555-0109', 'GOLD', 6500.00, 2, 0.090,
'{"preferred_categories": ["Electronics","Clothing"], "member_since": "2019-08-30", "notes": "Trusted customer"}');

INSERT INTO retail_customers (name, email, phone, loyalty_tier, total_purchases, return_count, risk_score, profile_json) VALUES
('James Anderson', 'james.anderson@email.com', '555-0110', 'BRONZE', 180.00, 4, 0.550,
'{"preferred_categories": ["Home"], "member_since": "2023-01-20", "notes": "New high-return customer"}');

-- PRODUCTS
INSERT INTO products (name, category, brand, price, return_policy_days, is_returnable) VALUES
('Samsung 65" 4K QLED TV', 'Electronics', 'Samsung', 1299.99, 30, 1);
INSERT INTO products (name, category, brand, price, return_policy_days, is_returnable) VALUES
('Apple AirPods Pro 2nd Gen', 'Electronics', 'Apple', 249.99, 30, 1);
INSERT INTO products (name, category, brand, price, return_policy_days, is_returnable) VALUES
('Nike Air Max 270', 'Clothing', 'Nike', 150.00, 60, 1);
INSERT INTO products (name, category, brand, price, return_policy_days, is_returnable) VALUES
('Adidas Running Shorts', 'Clothing', 'Adidas', 45.00, 60, 1);
INSERT INTO products (name, category, brand, price, return_policy_days, is_returnable) VALUES
('KitchenAid Stand Mixer', 'Home', 'KitchenAid', 449.99, 30, 1);
INSERT INTO products (name, category, brand, price, return_policy_days, is_returnable) VALUES
('Dyson V15 Vacuum', 'Home', 'Dyson', 699.99, 30, 1);
INSERT INTO products (name, category, brand, price, return_policy_days, is_returnable) VALUES
('Peloton Bike+', 'Sports', 'Peloton', 2495.00, 45, 1);
INSERT INTO products (name, category, brand, price, return_policy_days, is_returnable) VALUES
('Wilson Tennis Racket', 'Sports', 'Wilson', 89.99, 45, 1);
INSERT INTO products (name, category, brand, price, return_policy_days, is_returnable) VALUES
('Sony WH-1000XM5 Headphones', 'Electronics', 'Sony', 349.99, 30, 1);
INSERT INTO products (name, category, brand, price, return_policy_days, is_returnable) VALUES
('Levi 501 Jeans', 'Clothing', 'Levis', 69.99, 60, 1);
INSERT INTO products (name, category, brand, price, return_policy_days, is_returnable) VALUES
('Instant Pot Duo 7-in-1', 'Home', 'Instant Pot', 99.99, 30, 1);
INSERT INTO products (name, category, brand, price, return_policy_days, is_returnable) VALUES
('Under Armour Training Gloves', 'Sports', 'Under Armour', 29.99, 45, 1);
INSERT INTO products (name, category, brand, price, return_policy_days, is_returnable) VALUES
('iPad Air 5th Gen', 'Electronics', 'Apple', 599.99, 30, 1);
INSERT INTO products (name, category, brand, price, return_policy_days, is_returnable) VALUES
('North Face Winter Jacket', 'Clothing', 'North Face', 299.99, 60, 1);
INSERT INTO products (name, category, brand, price, return_policy_days, is_returnable) VALUES
('Roomba i7+ Robot Vacuum', 'Home', 'iRobot', 599.99, 30, 1);

-- RETURN REQUESTS (20 entries with varied statuses and scenarios)
INSERT INTO return_requests (customer_id, product_id, reason_id, purchase_date, return_requested_date, item_condition, status) VALUES
(1, 1, 1, DATE '2024-05-01', DATE '2024-05-20', 'GOOD', 'APPROVED');

INSERT INTO return_requests (customer_id, product_id, reason_id, purchase_date, return_requested_date, item_condition, status) VALUES
(2, 3, 4, DATE '2024-04-10', DATE '2024-05-05', 'NEW', 'APPROVED');

INSERT INTO return_requests (customer_id, product_id, reason_id, purchase_date, return_requested_date, item_condition, status) VALUES
(3, 4, 5, DATE '2024-03-15', DATE '2024-05-10', 'GOOD', 'DENIED');

INSERT INTO return_requests (customer_id, product_id, reason_id, purchase_date, return_requested_date, item_condition, status) VALUES
(4, 2, 1, DATE '2024-05-01', DATE '2024-05-12', 'POOR', 'REQUEST_INFO');

INSERT INTO return_requests (customer_id, product_id, reason_id, purchase_date, return_requested_date, item_condition, status) VALUES
(5, 5, 2, DATE '2024-04-20', DATE '2024-05-01', 'NEW', 'APPROVED');

INSERT INTO return_requests (customer_id, product_id, reason_id, purchase_date, return_requested_date, item_condition, status) VALUES
(6, 9, 7, DATE '2024-04-01', DATE '2024-05-15', 'GOOD', 'DENIED');

INSERT INTO return_requests (customer_id, product_id, reason_id, purchase_date, return_requested_date, item_condition, status) VALUES
(7, 6, 6, DATE '2024-05-10', DATE '2024-05-18', 'GOOD', 'APPROVED');

INSERT INTO return_requests (customer_id, product_id, reason_id, purchase_date, return_requested_date, item_condition, status) VALUES
(8, 8, 3, DATE '2024-04-25', DATE '2024-05-08', 'NEW', 'APPROVED');

INSERT INTO return_requests (customer_id, product_id, reason_id, purchase_date, return_requested_date, item_condition, status) VALUES
(9, 13, 1, DATE '2024-05-05', DATE '2024-05-22', 'FAIR', 'REQUEST_INFO');

INSERT INTO return_requests (customer_id, product_id, reason_id, purchase_date, return_requested_date, item_condition, status) VALUES
(10, 11, 5, DATE '2024-03-01', DATE '2024-05-20', 'POOR', 'DENIED');

INSERT INTO return_requests (customer_id, product_id, reason_id, purchase_date, return_requested_date, item_condition, status) VALUES
(1, 9, 3, DATE '2024-05-15', DATE '2024-05-28', 'NEW', 'PENDING');

INSERT INTO return_requests (customer_id, product_id, reason_id, purchase_date, return_requested_date, item_condition, status) VALUES
(2, 7, 5, DATE '2024-02-01', DATE '2024-05-10', 'GOOD', 'DENIED');

INSERT INTO return_requests (customer_id, product_id, reason_id, purchase_date, return_requested_date, item_condition, status) VALUES
(3, 10, 4, DATE '2024-04-01', DATE '2024-05-15', 'GOOD', 'PENDING');

INSERT INTO return_requests (customer_id, product_id, reason_id, purchase_date, return_requested_date, item_condition, status) VALUES
(4, 12, 8, DATE '2024-05-01', DATE '2024-05-20', 'NEW', 'PENDING');

INSERT INTO return_requests (customer_id, product_id, reason_id, purchase_date, return_requested_date, item_condition, status) VALUES
(5, 15, 1, DATE '2024-05-08', DATE '2024-05-25', 'GOOD', 'PENDING');

INSERT INTO return_requests (customer_id, product_id, reason_id, purchase_date, return_requested_date, item_condition, status) VALUES
(6, 2, 1, DATE '2024-05-10', DATE '2024-05-20', 'POOR', 'PENDING');

INSERT INTO return_requests (customer_id, product_id, reason_id, purchase_date, return_requested_date, item_condition, status) VALUES
(7, 14, 4, DATE '2024-04-15', DATE '2024-05-10', 'NEW', 'APPROVED');

INSERT INTO return_requests (customer_id, product_id, reason_id, purchase_date, return_requested_date, item_condition, status) VALUES
(8, 11, 6, DATE '2024-05-01', DATE '2024-05-12', 'FAIR', 'REQUEST_INFO');

INSERT INTO return_requests (customer_id, product_id, reason_id, purchase_date, return_requested_date, item_condition, status) VALUES
(9, 3, 5, DATE '2024-04-20', DATE '2024-05-20', 'GOOD', 'PENDING');

INSERT INTO return_requests (customer_id, product_id, reason_id, purchase_date, return_requested_date, item_condition, status) VALUES
(10, 5, 3, DATE '2024-05-05', DATE '2024-05-22', 'NEW', 'PENDING');

COMMIT;
