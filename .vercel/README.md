# Vercel Deployment Guide

## Important Notes

⚠️ **Limitations on Vercel:**
1. **File Storage**: File-based storage (drivers.json, live_data.json) won't persist between deployments. Consider using:
   - Environment variables for driver data
   - Vercel KV (Redis) for live trips
   - External database (PostgreSQL, MongoDB)

2. **Background Tasks**: Threading-based background tasks won't work. The stale trip checker is disabled.

3. **Sessions**: Flask-Login sessions work, but consider using serverless-friendly session storage.

## Deployment Steps

1. **Install Vercel CLI** (if not already installed):
   ```bash
   npm i -g vercel
   ```

2. **Login to Vercel**:
   ```bash
   vercel login
   ```

3. **Deploy**:
   ```bash
   vercel
   ```

4. **For production deployment**:
   ```bash
   vercel --prod
   ```

## Environment Variables

Set these in Vercel dashboard:
- `FLASK_SECRET_KEY`: Change from default for production

## Recommended Improvements

1. Use Vercel KV or external database for data persistence
2. Use environment variables for driver credentials
3. Consider serverless-friendly session storage

