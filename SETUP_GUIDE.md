# SAFE Intelligence Platform - Quick Setup

## Prerequisites
- macOS with Homebrew
- Python 3.8+
- PostgreSQL 14+

## Installation Steps

### 1. Install PostgreSQL (5 min)
```bash
brew install postgresql@14
brew services start postgresql@14
```

### 2. Create Database (2 min)
```bash
psql postgres << 'SQL'
CREATE DATABASE safe_platform;
CREATE USER safe_user WITH PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE safe_platform TO safe_user;
SQL
```

### 3. Load Schema (2 min)
```bash
cd ~/Desktop/SAFE
psql safe_platform < database_schema.sql
```

### 4. Install Python Dependencies
```bash
pip3 install psycopg2-binary
```

### 5. Configure Migration Script
Edit `migrate_data.py` line 21 - set your database password

### 6. Run Migration (5 min)
```bash
python3 migrate_data.py
```

### 7. Verify
```bash
psql safe_platform -c "SELECT COUNT(*) FROM harm_patterns;"
# Should show: 20

psql safe_platform -c "SELECT COUNT(*) FROM intelligence_items;"
# Should show: 31
```

## What You Have Now
- ✅ PostgreSQL database with 30+ tables
- ✅ 20 core harm patterns loaded
- ✅ 31 Australian case law intelligence items
- ✅ 400+ pattern detections
- ✅ Risk assessments
- ✅ Review workflow ready

## Next Steps
- **Day 2**: Build FastAPI REST API
- **Day 3**: Build web dashboard
- **Day 4**: Advanced queries and analytics

## Troubleshooting

**Connection refused**: `brew services restart postgresql@14`

**Permission denied**: 
```bash
psql safe_platform
GRANT ALL ON SCHEMA public TO safe_user;
```

**Migration errors**: Check password in migrate_data.py

---

**Database foundation complete!** Ready for API layer. 🚀
