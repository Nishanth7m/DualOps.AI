# DUALOPS.AI — Free Deployment Guide (Render.com)

Since Google Cloud billing has ended, you can host your DUALOPS.AI Docker container **completely for free** on **Render.com**. Follow this step-by-step guide to transition the hosting.

---

## Step 1: Sign Up and Connect GitHub to Render

1. Visit [Render.com](https://render.com) and click **Sign Up**.
2. Select **GitHub** to register using your GitHub account (`Nishanth7m`).
3. Once logged in, click the **New +** button in the top right and select **Web Service**.
4. Render will ask for repository access. Connect your **`Nishanth7m/DualOps.AI`** repository.

---

## Step 2: Configure Web Service Settings

Render will scan your repository and automatically detect the `Dockerfile` at the root. Set up the following configurations on the creation screen:

1. **Name**: `dualops-app` (or any unique name you prefer, this determines your URL).
2. **Region**: Select the closest region (e.g., `Singapore` or `Oregon`).
3. **Branch**: `main`
4. **Runtime**: `Docker` (automatically selected).
5. **Instance Type**: Select **Free** ($0/month).

---

## Step 3: Add Environment Variables

Scroll down and click **Advanced** -> **Add Environment Variable**. Add the following keys:

| Key | Value |
| :--- | :--- |
| `DEBUG` | `True` *(or `False` if configuring a custom secret)* |
| `SECRET_KEY` | `YOUR_SECURE_SECRET_KEY` |
| `DATABASE_URL` | `sqlite+aiosqlite:///./dualops.db` |
| `GOOGLE_CLIENT_ID` | `YOUR_GOOGLE_CLIENT_ID` |
| `GOOGLE_CLIENT_SECRET` | `YOUR_GOOGLE_CLIENT_SECRET` |
| `GITHUB_CLIENT_ID` | `YOUR_GITHUB_CLIENT_ID` |
| `GITHUB_CLIENT_SECRET` | `YOUR_GITHUB_CLIENT_SECRET` |
| `FRONTEND_URL` | `https://your-app-name.onrender.com` *(Replace this with your actual Render URL once generated)* |


Click **Create Web Service**. Render will begin building your container image.

---

## Step 4: Update OAuth Callback Configurations

Since the application URL has changed from Google Cloud to Render (`https://your-app-name.onrender.com`), you must update your OAuth provider settings so redirects function correctly:

### 1. Update GitHub OAuth App Settings
1. Go to your **GitHub Settings** -> **Developer Settings** -> **OAuth Apps** -> Select **DUALOPS.AI**.
2. Update the following fields:
   * **Homepage URL**: `https://your-app-name.onrender.com`
   * **Authorization callback URL**: `https://your-app-name.onrender.com/api/auth/github/callback`
3. Click **Update application**.

### 2. Update Google OAuth Client Settings
1. Open the [Google Cloud Console Credentials Page](https://console.cloud.google.com/apis/credentials).
2. Click the edit icon (pencil) next to your **DUALOPS.AI** OAuth Client ID.
3. Update the fields under:
   * **Authorized JavaScript origins**: `https://your-app-name.onrender.com`
   * **Authorized redirect URIs**: `https://your-app-name.onrender.com/api/auth/google/callback`
4. Click **Save**.

---

## Step 5: Update the FRONTEND_URL Variable on Render
1. Once the deployment on Render finishes, copy your live Service URL (e.g. `https://dualops-app-xyz.onrender.com`).
2. Go to your Render Dashboard -> **Environment** tab.
3. Edit the `FRONTEND_URL` value, replacing it with your real Render URL.
4. Click **Save Changes**. Render will automatically redeploy with the correct redirect environment settings.

---

## 📌 SQLite Database Behavior on Render Free Tier
On Render's Free tier, the local SQLite database resides inside the ephemeral container disk. This means database entries (registrations, scores, and battle timeline history) will be reset whenever the service restarts or redeploys. 

*If you require permanent storage, you can connect a **free managed PostgreSQL database** from [Neon.tech](https://neon.tech) or [Supabase.com](https://supabase.com) by simply changing the `DATABASE_URL` environment variable to your Postgres URL on Render.*
