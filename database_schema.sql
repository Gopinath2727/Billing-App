-- =====================================================
-- BILLING APP - SUPABASE DATABASE SCHEMA
-- =====================================================
-- Copy and paste this entire file into Supabase SQL Editor
-- Then click "Run" to create all tables and indexes
-- =====================================================

-- Drop existing tables if they exist (for fresh setup)
DROP TABLE IF EXISTS bills CASCADE;
DROP TABLE IF EXISTS companies CASCADE;

-- =====================================================
-- COMPANIES TABLE
-- =====================================================
-- Stores company/client information
CREATE TABLE companies (
    id BIGSERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Add comment for documentation
COMMENT ON TABLE companies IS 'Stores company/client information for billing';
COMMENT ON COLUMN companies.id IS 'Unique company identifier';
COMMENT ON COLUMN companies.name IS 'Company name';
COMMENT ON COLUMN companies.created_at IS 'Timestamp when company was added';

-- =====================================================
-- BILLS TABLE
-- =====================================================
-- Stores individual bill/invoice records
CREATE TABLE bills (
    id BIGSERIAL PRIMARY KEY,
    company_id BIGINT NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
    date DATE NOT NULL DEFAULT CURRENT_DATE,
    bill_no TEXT,
    vehicle_no TEXT,
    liters DECIMAL(10, 2) DEFAULT 0,
    rate DECIMAL(10, 2) DEFAULT 0,
    total_amount DECIMAL(10, 2) NOT NULL DEFAULT 0,
    received_amount DECIMAL(10, 2) NOT NULL DEFAULT 0,
    balance DECIMAL(10, 2) NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Add comments for documentation
COMMENT ON TABLE bills IS 'Stores individual bill/invoice records';
COMMENT ON COLUMN bills.id IS 'Unique bill identifier';
COMMENT ON COLUMN bills.company_id IS 'Reference to company (foreign key)';
COMMENT ON COLUMN bills.date IS 'Bill date';
COMMENT ON COLUMN bills.bill_no IS 'Bill/invoice number';
COMMENT ON COLUMN bills.vehicle_no IS 'Vehicle registration number';
COMMENT ON COLUMN bills.liters IS 'Fuel quantity in liters';
COMMENT ON COLUMN bills.rate IS 'Price per liter';
COMMENT ON COLUMN bills.total_amount IS 'Total bill amount (liters × rate)';
COMMENT ON COLUMN bills.received_amount IS 'Amount received/paid';
COMMENT ON COLUMN bills.balance IS 'Outstanding balance (total - received)';

-- =====================================================
-- INDEXES FOR PERFORMANCE
-- =====================================================
-- Speed up queries by company
CREATE INDEX idx_bills_company_id ON bills(company_id);

-- Speed up date-based queries and sorting
CREATE INDEX idx_bills_date ON bills(date DESC);

-- Speed up balance queries (find pending bills)
CREATE INDEX idx_bills_balance ON bills(balance) WHERE balance > 0;

-- Composite index for company + date queries
CREATE INDEX idx_bills_company_date ON bills(company_id, date DESC);

-- =====================================================
-- ROW LEVEL SECURITY (RLS)
-- =====================================================
-- Enable RLS for data protection
ALTER TABLE companies ENABLE ROW LEVEL SECURITY;
ALTER TABLE bills ENABLE ROW LEVEL SECURITY;

-- =====================================================
-- SECURITY POLICIES
-- =====================================================
-- For single-user app: Allow all operations
-- For multi-user app: Replace with user-specific policies

-- Companies policies
CREATE POLICY "Allow all operations on companies" 
    ON companies
    FOR ALL 
    USING (true) 
    WITH CHECK (true);

-- Bills policies
CREATE POLICY "Allow all operations on bills" 
    ON bills
    FOR ALL 
    USING (true) 
    WITH CHECK (true);

-- =====================================================
-- FUNCTIONS FOR AUTOMATIC UPDATES
-- =====================================================

-- Function to update 'updated_at' timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger for companies table
CREATE TRIGGER update_companies_updated_at
    BEFORE UPDATE ON companies
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Trigger for bills table
CREATE TRIGGER update_bills_updated_at
    BEFORE UPDATE ON bills
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- =====================================================
-- USEFUL VIEWS (OPTIONAL)
-- =====================================================

-- View to see company summaries with totals
CREATE OR REPLACE VIEW company_summary AS
SELECT 
    c.id,
    c.name,
    c.created_at,
    COUNT(b.id) AS total_bills,
    COALESCE(SUM(b.total_amount), 0) AS total_amount,
    COALESCE(SUM(b.received_amount), 0) AS received_amount,
    COALESCE(SUM(b.balance), 0) AS balance,
    COUNT(CASE WHEN b.balance > 0 THEN 1 END) AS pending_bills
FROM companies c
LEFT JOIN bills b ON c.id = b.company_id
GROUP BY c.id, c.name, c.created_at
ORDER BY c.name;

COMMENT ON VIEW company_summary IS 'Summary view showing company totals and statistics';

-- View to see pending bills only
CREATE OR REPLACE VIEW pending_bills AS
SELECT 
    b.*,
    c.name AS company_name
FROM bills b
JOIN companies c ON b.company_id = c.id
WHERE b.balance > 0
ORDER BY b.date DESC;

COMMENT ON VIEW pending_bills IS 'Shows only bills with outstanding balance';

-- =====================================================
-- SAMPLE DATA (OPTIONAL - FOR TESTING)
-- =====================================================
-- Uncomment below to insert sample data for testing

/*
-- Insert sample companies
INSERT INTO companies (name) VALUES 
    ('ABC Transport Ltd'),
    ('XYZ Logistics'),
    ('Quick Delivery Co');

-- Insert sample bills
INSERT INTO bills (company_id, date, bill_no, vehicle_no, liters, rate, total_amount, received_amount, balance) VALUES
    (1, '2026-02-01', 'INV-001', 'MH-01-AB-1234', 100.50, 95.00, 9547.50, 5000.00, 4547.50),
    (1, '2026-02-05', 'INV-002', 'MH-01-AB-1234', 75.25, 96.00, 7224.00, 7224.00, 0.00),
    (2, '2026-02-03', 'INV-003', 'DL-02-CD-5678', 150.00, 94.50, 14175.00, 10000.00, 4175.00),
    (3, '2026-02-10', 'INV-004', 'KA-03-EF-9012', 200.75, 97.00, 19472.75, 0.00, 19472.75);
*/

-- =====================================================
-- VERIFICATION QUERIES
-- =====================================================
-- Run these to verify setup

-- Check companies
-- SELECT * FROM companies;

-- Check bills
-- SELECT * FROM bills;

-- Check company summary
-- SELECT * FROM company_summary;

-- Check pending bills
-- SELECT * FROM pending_bills;

-- =====================================================
-- SUCCESS MESSAGE
-- =====================================================
DO $$
BEGIN
    RAISE NOTICE '✓ Database schema created successfully!';
    RAISE NOTICE '✓ Tables: companies, bills';
    RAISE NOTICE '✓ Indexes: Created for performance';
    RAISE NOTICE '✓ RLS: Enabled with policies';
    RAISE NOTICE '✓ Views: company_summary, pending_bills';
    RAISE NOTICE '';
    RAISE NOTICE 'Next steps:';
    RAISE NOTICE '1. Go to Settings → API in Supabase dashboard';
    RAISE NOTICE '2. Copy your Project URL and anon key';
    RAISE NOTICE '3. Update index.html with your credentials';
    RAISE NOTICE '4. Open index.html in browser and test!';
END $$;
