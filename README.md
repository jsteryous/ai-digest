# AI Digest — Python Backend

Scrapes AI news daily, scores with Claude, sends a clean email digest at 7am.

## Deploy to Railway

### Step 1 — GitHub repo
```bash
cd ai-digest
git init
git add .
git commit -m "initial"
git remote add origin https://github.com/YOUR_USERNAME/ai-digest.git
git push -u origin master
```

### Step 2 — Railway
1. railway.app → New Project → Deploy from GitHub → select ai-digest
2. Railway auto-detects Python and builds it

### Step 3 — Environment variables
In Railway → your service → Variables, add:

```
ANTHROPIC_API_KEY=sk-ant-...
RESEND_API_KEY=re_...
DIGEST_EMAIL=your@email.com
DIGEST_FROM=digest@yourdomain.com
DASHBOARD_SECRET=make-up-any-secret-string
```

### Step 4 — Resend domain
In Resend → Domains → add your domain → follow DNS instructions
OR use their sandbox (onboarding@resend.dev) to test first

### Step 5 — Test it
Hit your Railway URL + /send-now with header x-secret: your-secret
Or just wait for 7am

## Add "Send Digest Now" button to dashboard
In your Next.js app, add this to pages/index.js and point it at your Railway URL.

## Updating
```bash
git add . && git commit -m "update" && git push
```
Railway auto-redeploys.
