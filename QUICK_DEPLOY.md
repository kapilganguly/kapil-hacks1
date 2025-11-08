# Quick Vercel Deployment

## Step 1: Install Vercel CLI
```bash
npm install -g vercel
```

## Step 2: Login
```bash
vercel login
```

## Step 3: Deploy
```bash
vercel
```

Follow the prompts:
- Set up and deploy? **Yes**
- Which scope? (Select your account)
- Link to existing project? **No**
- Project name? (Press Enter for default or enter a name)
- Directory? (Press Enter for current directory)

## Step 4: Set Environment Variables

After first deployment, go to Vercel Dashboard:
1. Select your project
2. Go to Settings → Environment Variables
3. Add:
   - **Name**: `FLASK_SECRET_KEY`
   - **Value**: Generate one with: `python -c "import secrets; print(secrets.token_hex(32))"`
   - **Environment**: Production, Preview, Development (select all)

## Step 5: Redeploy
```bash
vercel --prod
```

## ⚠️ Important Notes

1. **Data won't persist**: File-based storage (drivers.json, live_data.json) resets on each deployment
2. **Background tasks disabled**: Threading doesn't work in serverless
3. **Consider alternatives**: Railway, Render, or Fly.io for better Flask support

## Your App Will Be Live At:
`https://your-project-name.vercel.app`

