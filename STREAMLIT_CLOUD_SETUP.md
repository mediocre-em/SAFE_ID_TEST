# Deploying SAFE Dashboard to Streamlit Cloud

## Important: Database Connectivity

⚠️ **Your PostgreSQL database is currently running locally on your Mac.** Streamlit Cloud (running on remote servers) **cannot connect to localhost**.

## Options for Deployment

### Option 1: Use Streamlit Cloud Secrets (Recommended for Demo)

If you have a **cloud-hosted PostgreSQL database** (AWS RDS, Heroku, etc.):

1. Go to your Streamlit Cloud app settings
2. Click "Secrets" 
3. Add your database credentials:

```toml
[database]
dbname = "safe_platform"
user = "safe_user"
password = "your_password"
host = "your-cloud-db-host.com"
port = 5432
```

4. Update `dashboard.py` to use secrets:
```python
import streamlit as st

@st.cache_resource
def get_database_connection():
    return psycopg2.connect(
        dbname=st.secrets["database"]["dbname"],
        user=st.secrets["database"]["user"],
        password=st.secrets["database"]["password"],
        host=st.secrets["database"]["host"],
        port=st.secrets["database"]["port"]
    )
```

### Option 2: Deploy Database to Cloud

**Free PostgreSQL Hosting Options:**
- **Supabase** (easiest): https://supabase.com (free tier)
- **Neon**: https://neon.tech (free tier)
- **ElephantSQL**: https://www.elephantsql.com (free tier up to 20MB)
- **Railway**: https://railway.app (free trial)

**Steps:**
1. Create account on chosen platform
2. Create new PostgreSQL database
3. Get connection details (host, port, user, password)
4. Load your schema: `psql -h <cloud-host> -U <user> <dbname> < database_schema.sql`
5. Run migration: update `migrate_data.py` with cloud credentials and run it
6. Update dashboard with cloud credentials

### Option 3: Static Data Demo (Quick Alternative)

If you just want to demo the dashboard without live database:

1. Export data to CSV files
2. Load from CSV instead of PostgreSQL
3. No database required on Streamlit Cloud

Let me know which option you'd like and I can help configure it!

## Current Setup

Right now your setup is:
- ✅ Dashboard code deployed to Streamlit Cloud
- ✅ Database running locally on your Mac
- ❌ Streamlit Cloud cannot reach your local database

You'll see the module import error until database connectivity is configured.
