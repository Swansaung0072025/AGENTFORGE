# AGENTFORGE Deployment Guide

This guide explains how to deploy AGENTFORGE to Netlify, Cloudflare Pages, or locally with Docker.

## Architecture

AGENTFORGE is a full-stack application:
- **Backend**: Flask REST API with SQLite database
- **Frontend**: HTML5 + Tailwind CSS + vanilla JavaScript
- **Collaboration**: BAND Desktop for multi-agent coordination

**Important**: The Flask backend cannot run on Netlify Pages or Cloudflare Pages (both are static-only). You have two options:

### Option A: Separate Frontend + Backend (Recommended)
- Frontend: Netlify Pages or Cloudflare Pages (static hosting)
- Backend: Railway, Render, Fly.io, or any VPS that supports Python

### Option B: Everything on One Platform
- Deploy everything on Railway, Render, or Fly.io (supports Python/Flask)

---

## Option A: Separate Frontend + Backend

### Step 1: Deploy the Backend

Choose a platform that supports Python/Flask:

**Railway.app** (Recommended):
1. Go to https://railway.app
2. Connect your GitHub account
3. Click "New Project" → "Deploy from GitHub repo"
4. Select your AGENTFORGE repository
5. Set the root directory to `agentforge/backend`
6. Add environment variables:
   - `FLASK_ENV=production`
   - `PORT=5000`
   - `DATABASE_PATH=data/agentforge.db`
7. Railway will build and deploy automatically
8. Copy your backend URL (e.g., `https://agentforge.railway.app`)

**Render.com** (Alternative):
1. Go to https://render.com
2. Create a new Web Service
3. Connect your GitHub repository
4. Set:
   - Runtime: Python 3
   - Build command: `pip install -r backend/requirements.txt`
   - Start command: `cd backend && python app.py`
   - Environment variables: `FLASK_ENV=production`, `PORT=5000`

**Fly.io** (Alternative):
1. Install flyctl: `flyctl auth login`
2. Run: `fly launch` in the project directory
3. Select your region and confirm settings
4. Run: `fly deploy`

### Step 2: Deploy the Frontend

#### Option A.1: Deploy to Netlify Pages

1. Install Netlify CLI:
   ```bash
   npm install -g netlify-cli
   ```

2. Navigate to the frontend directory:
   ```bash
   cd agentforge/frontend
   ```

3. Initialize Netlify:
   ```bash
   netlify init
   ```
   - Select "Create & configure a new site"
   - Give it a name (e.g., `agentforge-frontend`)
   - Build command: (leave empty)
   - Publish directory: `.` (current directory)

4. Deploy:
   ```bash
   netlify deploy --prod
   ```

5. Update the frontend API URL:
   - In `agentforge/frontend/app.js`, change `API_BASE` to your backend URL:
     ```javascript
     const API_BASE = "https://your-backend-url.com";
     ```
   - Redeploy: `netlify deploy --prod`

#### Option A.2: Deploy to Cloudflare Pages

1. Install Wrangler CLI:
   ```bash
   npm install -g wrangler
   ```

2. Log in to Cloudflare:
   ```bash
   wrangler login
   ```

3. Navigate to the frontend directory:
   ```bash
   cd agentforge/frontend
   ```

4. Deploy:
   ```bash
   wrangler pages deploy . --project-name=agentforge
   ```

5. Update the frontend API URL:
   - In `agentforge/frontend/app.js`, change `API_BASE` to your backend URL
   - Redeploy: `wrangler pages deploy . --project-name=agentforge`

---

## Option B: Everything on Railway

1. Go to https://railway.app
2. Connect your GitHub account
3. Click "New Project" → "Deploy from GitHub repo"
4. Select your AGENTFORGE repository
5. Railway will detect it's a Python project
6. Add environment variables:
   - `FLASK_ENV=production`
   - `PORT=5000`
   - `DATABASE_PATH=data/agentforge.db`
7. Railway will build and deploy
8. Your application will be available at `https://agentforge.railway.app`

---

## Updating the Frontend API URL

The frontend uses `API_BASE` to communicate with the backend. Update it in `agentforge/frontend/app.js`:

```javascript
const API_BASE = "https://your-backend-url.com";
```

Or use an environment variable:
```javascript
const API_BASE = (typeof VITE_API_BASE_URL !== 'undefined') 
    ? VITE_API_BASE_URL 
    : "";
```

Then redeploy the frontend.

---

## Local Development

To run locally without deploying:

```bash
cd agentforge/backend
python app.py
```

Then open `http://localhost:5000` in your browser.

Or use Docker:
```bash
docker-compose up -d
```

Then open `http://localhost:5000`.

---

## Deployment Checklist

- [ ] Backend deployed and accessible
- [ ] Frontend deployed to Netlify or Cloudflare Pages
- Frontend API_BASE_URL points to backend
- All 20 tests pass
- Git repository is clean and committed
- README.md is up to date

---

## Troubleshooting

**Frontend can't connect to backend:**
- Check that CORS is enabled (it is, via Flask-CORS)
- Verify the API_BASE URL is correct
- Check browser console for errors
- Verify the backend is running and accessible

**Flask app won't start:**
- Check that Flask and Flask-CORS are installed: `pip install flask flask-cors`
- Check that port 5000 is available
- Check the application log for errors

**Deployment fails:**
- Check that all files are committed to Git
- Check that the build command is correct
- Check the deployment platform logs for errors

---

## Support

If you encounter issues:
1. Check the application logs
2. Verify all environment variables are set
3. Ensure the backend URL is correct in the frontend
4. Check that all dependencies are installed
