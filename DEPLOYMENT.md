# Vercel Deployment Guide

## Quick Start

1. **Install Vercel CLI**:
   ```bash
   npm install -g vercel
   ```

2. **Login to Vercel**:
   ```bash
   vercel login
   ```

3. **Deploy**:
   ```bash
   vercel
   ```

4. **For production**:
   ```bash
   vercel --prod
   ```

## Important Limitations

### ⚠️ File Storage
- **drivers.json** and **live_data.json** won't persist between deployments
- Data is lost when the serverless function restarts
- **Solution**: Use environment variables or external database

### ⚠️ Background Tasks
- Threading-based background tasks are disabled
- The stale trip checker won't run
- **Solution**: Use Vercel Cron Jobs or external scheduler

### ⚠️ Sessions
- Flask-Login sessions work but may have limitations
- Consider using serverless-friendly session storage

## Recommended Setup

### 1. Set Environment Variables in Vercel Dashboard

Go to your project settings → Environment Variables:

- `FLASK_SECRET_KEY`: Generate a secure random key
  ```bash
  python -c "import secrets; print(secrets.token_hex(32))"
  ```

### 2. Use External Storage (Recommended)

**Option A: Environment Variables for Drivers**
- Store driver data as JSON in environment variable
- Update `load_databases()` to read from env var

**Option B: Use Vercel KV (Redis)**
- Install Vercel KV
- Store live trips in KV instead of files

**Option C: Use External Database**
- PostgreSQL (Vercel Postgres)
- MongoDB Atlas
- Supabase

### 3. Update Code for Serverless

If using environment variables for drivers:

```python
def load_databases():
    global DRIVER_DB, LIVE_TRIPS, _DB_LOADED
    
    # Try environment variable first (for Vercel)
    drivers_json = os.environ.get('DRIVERS_JSON')
    if drivers_json:
        DRIVER_DB = json.loads(drivers_json)
    else:
        # Fallback to file (for local development)
        try:
            with open('drivers.json', 'r') as f:
                DRIVER_DB = json.load(f)
        except FileNotFoundError:
            DRIVER_DB = {}
    
    LIVE_TRIPS = {}  # Use KV or database instead
    _DB_LOADED = True
```

## Project Structure

```
green_corridor/
├── api/
│   └── index.py          # Vercel serverless handler
├── static/               # Static files (CSS, JS)
├── templates/            # HTML templates
├── app.py                # Flask application
├── vercel.json           # Vercel configuration
├── requirements.txt      # Python dependencies
└── .vercelignore         # Files to ignore
```

## Troubleshooting

### Static files not loading?
- Check `vercel.json` routes configuration
- Ensure files are in `static/` directory

### Import errors?
- Check `api/index.py` path configuration
- Verify `requirements.txt` has all dependencies

### Session issues?
- Check `FLASK_SECRET_KEY` is set
- Consider using Vercel KV for sessions

## Alternative: Use Railway/Render/Fly.io

For better compatibility with Flask apps:
- **Railway**: https://railway.app
- **Render**: https://render.com
- **Fly.io**: https://fly.io

These platforms support:
- Persistent file storage
- Background tasks
- Better Flask compatibility

