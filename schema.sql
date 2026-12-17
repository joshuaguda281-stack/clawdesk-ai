CREATE TABLE IF NOT EXISTS businesses (id TEXT PRIMARY KEY,name TEXT NOT NULL,slug TEXT NOT NULL UNIQUE,email TEXT NOT NULL UNIQUE COLLATE NOCASE,password_hash TEXT NOT NULL,phone TEXT NOT NULL DEFAULT '',address TEXT NOT NULL DEFAULT '',timezone TEXT NOT NULL DEFAULT 'UTC',created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS sessions (token_hash TEXT PRIMARY KEY,business_id TEXT NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,csrf_token TEXT NOT NULL,expires_at TEXT NOT NULL,created_at TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS sessions_business_idx ON sessions(business_id);
CREATE TABLE IF NOT EXISTS services (id TEXT PRIMARY KEY,business_id TEXT NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,name TEXT NOT NULL,description TEXT NOT NULL DEFAULT '',duration_min INTEGER NOT NULL CHECK(duration_min BETWEEN 5 AND 480),price_cents INTEGER NOT NULL DEFAULT 0 CHECK(price_cents>=0),active INTEGER NOT NULL DEFAULT 1 CHECK(active IN (0,1)),created_at TEXT NOT NULL,UNIQUE(business_id,name));
CREATE TABLE IF NOT EXISTS staff (id TEXT PRIMARY KEY,business_id TEXT NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,name TEXT NOT NULL,email TEXT NOT NULL DEFAULT '',active INTEGER NOT NULL DEFAULT 1 CHECK(active IN (0,1)),created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS staff_services (business_id TEXT NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,staff_id TEXT NOT NULL REFERENCES staff(id) ON DELETE CASCADE,service_id TEXT NOT NULL REFERENCES services(id) ON DELETE CASCADE,PRIMARY KEY(staff_id,service_id));
CREATE TABLE IF NOT EXISTS business_hours (business_id TEXT NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,weekday INTEGER NOT NULL CHECK(weekday BETWEEN 0 AND 6),open_time TEXT NOT NULL,close_time TEXT NOT NULL,enabled INTEGER NOT NULL DEFAULT 1,PRIMARY KEY(business_id,weekday),CHECK(open_time<close_time));
CREATE TABLE IF NOT EXISTS staff_hours (business_id TEXT NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,staff_id TEXT NOT NULL REFERENCES staff(id) ON DELETE CASCADE,weekday INTEGER NOT NULL CHECK(weekday BETWEEN 0 AND 6),open_time TEXT NOT NULL,close_time TEXT NOT NULL,enabled INTEGER NOT NULL DEFAULT 1,PRIMARY KEY(staff_id,weekday),CHECK(open_time<close_time));
CREATE TABLE IF NOT EXISTS bookings (id TEXT PRIMARY KEY,business_id TEXT NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,service_id TEXT NOT NULL REFERENCES services(id),staff_id TEXT NOT NULL REFERENCES staff(id),customer_name TEXT NOT NULL,customer_email TEXT NOT NULL DEFAULT '',customer_phone TEXT NOT NULL DEFAULT '',starts_at TEXT NOT NULL,ends_at TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'confirmed' CHECK(status IN ('confirmed','cancelled')),source TEXT NOT NULL DEFAULT 'dashboard' CHECK(source IN ('dashboard','sandbox_assistant')),created_at TEXT NOT NULL,CHECK(starts_at<ends_at));
CREATE INDEX IF NOT EXISTS booking_window_idx ON bookings(business_id,staff_id,status,starts_at,ends_at);
CREATE TABLE IF NOT EXISTS conversations (id TEXT PRIMARY KEY,business_id TEXT NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,customer_name TEXT NOT NULL DEFAULT 'Guest',created_at TEXT NOT NULL,updated_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS messages (id TEXT PRIMARY KEY,business_id TEXT NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,conversation_id TEXT NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,role TEXT NOT NULL CHECK(role IN ('customer','assistant','system')),body TEXT NOT NULL CHECK(length(body)<=4000),sandbox INTEGER NOT NULL DEFAULT 1 CHECK(sandbox IN (0,1)),created_at TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS messages_conversation_idx ON messages(business_id,conversation_id,created_at);
CREATE TABLE IF NOT EXISTS escalations (id TEXT PRIMARY KEY,business_id TEXT NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,conversation_id TEXT NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,customer_name TEXT NOT NULL DEFAULT 'Guest',reason TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'open' CHECK(status IN ('open','resolved')),created_at TEXT NOT NULL,resolved_at TEXT);

CREATE UNIQUE INDEX IF NOT EXISTS conversations_business_id_uq ON conversations(business_id,id);
CREATE TABLE IF NOT EXISTS products (
 id TEXT PRIMARY KEY,business_id TEXT NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
 sku TEXT NOT NULL,name TEXT NOT NULL,description TEXT NOT NULL DEFAULT '',price_cents INTEGER NOT NULL CHECK(price_cents>=0),
 stock_qty INTEGER NOT NULL CHECK(stock_qty>=0),active INTEGER NOT NULL DEFAULT 1 CHECK(active IN (0,1)),created_at TEXT NOT NULL,
 UNIQUE(business_id,sku),UNIQUE(business_id,id)
);
CREATE INDEX IF NOT EXISTS products_business_active_idx ON products(business_id,active,name);
CREATE TABLE IF NOT EXISTS orders (
 id TEXT PRIMARY KEY,business_id TEXT NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
 customer_name TEXT NOT NULL,customer_email TEXT NOT NULL DEFAULT '',total_cents INTEGER NOT NULL CHECK(total_cents>=0),
 status TEXT NOT NULL DEFAULT 'sandbox_accepted' CHECK(status IN ('sandbox_accepted','cancelled')),
 source TEXT NOT NULL DEFAULT 'sandbox_assistant' CHECK(source IN ('dashboard','sandbox_assistant')),created_at TEXT NOT NULL,
 UNIQUE(business_id,id)
);
CREATE INDEX IF NOT EXISTS orders_business_created_idx ON orders(business_id,created_at);
CREATE TABLE IF NOT EXISTS order_items (
 id TEXT PRIMARY KEY,business_id TEXT NOT NULL,order_id TEXT NOT NULL,product_id TEXT NOT NULL,
 product_name TEXT NOT NULL,quantity INTEGER NOT NULL CHECK(quantity BETWEEN 1 AND 100),unit_price_cents INTEGER NOT NULL CHECK(unit_price_cents>=0),
 FOREIGN KEY(business_id,order_id) REFERENCES orders(business_id,id) ON DELETE CASCADE,
 FOREIGN KEY(business_id,product_id) REFERENCES products(business_id,id)
);
CREATE INDEX IF NOT EXISTS order_items_order_idx ON order_items(business_id,order_id);
CREATE TABLE IF NOT EXISTS listings (
 id TEXT PRIMARY KEY,business_id TEXT NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
 title TEXT NOT NULL,description TEXT NOT NULL DEFAULT '',city TEXT NOT NULL DEFAULT '',price_cents INTEGER NOT NULL CHECK(price_cents>=0),
 status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active','inactive','sold')),created_at TEXT NOT NULL,
 UNIQUE(business_id,id)
);
CREATE INDEX IF NOT EXISTS listings_business_status_idx ON listings(business_id,status,created_at);
CREATE TABLE IF NOT EXISTS viewing_inquiries (
 id TEXT PRIMARY KEY,business_id TEXT NOT NULL,listing_id TEXT NOT NULL,conversation_id TEXT NOT NULL,
 customer_name TEXT NOT NULL,customer_email TEXT NOT NULL DEFAULT '',preferred_date TEXT NOT NULL DEFAULT '',message TEXT NOT NULL,
 status TEXT NOT NULL DEFAULT 'open' CHECK(status IN ('open','contacted','closed')),created_at TEXT NOT NULL,
 FOREIGN KEY(business_id,listing_id) REFERENCES listings(business_id,id),
 FOREIGN KEY(business_id,conversation_id) REFERENCES conversations(business_id,id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS viewing_inquiries_business_idx ON viewing_inquiries(business_id,status,created_at);
CREATE TRIGGER IF NOT EXISTS staff_services_tenant_guard BEFORE INSERT ON staff_services
WHEN (SELECT business_id FROM staff WHERE id=NEW.staff_id) IS NOT NEW.business_id OR (SELECT business_id FROM services WHERE id=NEW.service_id) IS NOT NEW.business_id
BEGIN SELECT RAISE(ABORT,'tenant mismatch'); END;
CREATE TRIGGER IF NOT EXISTS bookings_tenant_guard BEFORE INSERT ON bookings
WHEN (SELECT business_id FROM services WHERE id=NEW.service_id) IS NOT NEW.business_id OR (SELECT business_id FROM staff WHERE id=NEW.staff_id) IS NOT NEW.business_id
BEGIN SELECT RAISE(ABORT,'tenant mismatch'); END;
CREATE TRIGGER IF NOT EXISTS messages_tenant_guard BEFORE INSERT ON messages
WHEN (SELECT business_id FROM conversations WHERE id=NEW.conversation_id) IS NOT NEW.business_id
BEGIN SELECT RAISE(ABORT,'tenant mismatch'); END;
CREATE TRIGGER IF NOT EXISTS escalations_tenant_guard BEFORE INSERT ON escalations
WHEN (SELECT business_id FROM conversations WHERE id=NEW.conversation_id) IS NOT NEW.business_id
BEGIN SELECT RAISE(ABORT,'tenant mismatch'); END;

CREATE TRIGGER IF NOT EXISTS staff_services_tenant_update_guard BEFORE UPDATE ON staff_services
WHEN (SELECT business_id FROM staff WHERE id=NEW.staff_id) IS NOT NEW.business_id OR (SELECT business_id FROM services WHERE id=NEW.service_id) IS NOT NEW.business_id
BEGIN SELECT RAISE(ABORT,'tenant mismatch'); END;
CREATE TRIGGER IF NOT EXISTS staff_hours_tenant_guard BEFORE INSERT ON staff_hours
WHEN (SELECT business_id FROM staff WHERE id=NEW.staff_id) IS NOT NEW.business_id
BEGIN SELECT RAISE(ABORT,'tenant mismatch'); END;
CREATE TRIGGER IF NOT EXISTS staff_hours_tenant_update_guard BEFORE UPDATE ON staff_hours
WHEN (SELECT business_id FROM staff WHERE id=NEW.staff_id) IS NOT NEW.business_id
BEGIN SELECT RAISE(ABORT,'tenant mismatch'); END;
CREATE TRIGGER IF NOT EXISTS bookings_tenant_update_guard BEFORE UPDATE ON bookings
WHEN (SELECT business_id FROM services WHERE id=NEW.service_id) IS NOT NEW.business_id OR (SELECT business_id FROM staff WHERE id=NEW.staff_id) IS NOT NEW.business_id
BEGIN SELECT RAISE(ABORT,'tenant mismatch'); END;
CREATE TRIGGER IF NOT EXISTS messages_tenant_update_guard BEFORE UPDATE ON messages
WHEN (SELECT business_id FROM conversations WHERE id=NEW.conversation_id) IS NOT NEW.business_id
BEGIN SELECT RAISE(ABORT,'tenant mismatch'); END;
CREATE TRIGGER IF NOT EXISTS escalations_tenant_update_guard BEFORE UPDATE ON escalations
WHEN (SELECT business_id FROM conversations WHERE id=NEW.conversation_id) IS NOT NEW.business_id
BEGIN SELECT RAISE(ABORT,'tenant mismatch'); END;

CREATE TABLE IF NOT EXISTS agent_tool_calls (
 id TEXT PRIMARY KEY,business_id TEXT NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
 tool_name TEXT NOT NULL CHECK(tool_name IN ('clawdesk_services','clawdesk_availability','clawdesk_book_appointment')),
 result_ref TEXT NOT NULL,created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS agent_tool_calls_business_created_idx ON agent_tool_calls(business_id,created_at);

CREATE TABLE IF NOT EXISTS onboarding (
 business_id TEXT PRIMARY KEY REFERENCES businesses(id) ON DELETE CASCADE,
 draft_json TEXT NOT NULL DEFAULT '{}', completed_at TEXT, updated_at TEXT NOT NULL
);
