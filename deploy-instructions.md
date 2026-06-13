# DUALOPS.AI — Google Cloud Run Deployment Guide

This guide provides step-by-step instructions to build and deploy the **DUALOPS.AI** application to **Google Cloud Run** using **Google Cloud Build**.

---

## Prerequisites

1. **Google Cloud Account**: Ensure you have an active GCP account and a billing-enabled project.
2. **Google Cloud SDK (`gcloud` CLI)**:
   - Download and install the CLI from [Google Cloud CLI Documentation](https://cloud.google.com/sdk/docs/install).
   - Verify installation by running `gcloud --version`.

---

## Step 1: Authenticate and Set Up GCP Project

Open your terminal (PowerShell, Command Prompt, or Bash) and execute the following commands:

```bash
# 1. Log in to your Google Cloud Account
gcloud auth login

# 2. Configure your project ID
# Replace "your-project-id" with your actual Google Cloud Project ID
gcloud config set project your-project-id

# 3. Enable the required GCP APIs (Cloud Build & Cloud Run)
gcloud services enable billingbudgets.googleapis.com \
                       cloudbuild.googleapis.com \
                       run.googleapis.com
```

---

## Step 2: Build and Push Container using Google Cloud Build

By using Cloud Build, Google builds the container directly in the cloud, meaning **you do not need Docker installed locally**.

From the root directory of the workspace (`d:\Dual Ops`), run:

```bash
# Submit the project to Cloud Build
# This packages your Dockerfile, static assets, and Python backend
gcloud builds submit --tag gcr.io/your-project-id/dualops-app
```

---

## Step 3: Deploy to Google Cloud Run

Deploy the built container image to Cloud Run. The command below configures all environment variables, runs the serverless container, and enables public access:

```bash
gcloud run deploy dualops-app \
  --image gcr.io/your-project-id/dualops-app \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars="DEBUG=True,PORT=8000,SECRET_KEY=e2e34a6efc19642a8b9e6fa4ad77f272a818ec0e43d9370be81a54722a578a1b,ACCESS_TOKEN_EXPIRE_MINUTES=1440,REFRESH_TOKEN_EXPIRE_DAYS=30,GOOGLE_CLIENT_ID=dummy-google-client-id,GOOGLE_CLIENT_SECRET=dummy-google-client-secret,GITHUB_CLIENT_ID=dummy-github-client-id,GITHUB_CLIENT_SECRET=dummy-github-client-secret,FRONTEND_URL=https://your-app-url-placeholder.a.run.app"
```

> [!NOTE]
> - After the deployment completes, Cloud Run will print a **Service URL** (e.g., `https://dualops-app-abcdef-uc.a.run.app`).
> - Copy that Service URL, and run `gcloud run services update` to update `FRONTEND_URL` with the real URL so OAuth callbacks redirect correctly:

```bash
gcloud run services update dualops-app \
  --set-env-vars="FRONTEND_URL=https://your-actual-service-url.a.run.app" \
  --region us-central1
```

---

## Step 4: Access the Application

Once deployed, visit:
- **`https://your-actual-service-url.a.run.app/dualops-login.html`** to access the login portal.
- All database operations and AI simulated battles will run serverless on Cloud Run.

---

## Live OAuth Credentials Setup

To connect real Google and GitHub logins, register your application on their respective developer portals using the live Service URL:

### 1. GitHub OAuth App Setup
1. Log in to GitHub, go to **Settings** -> **Developer Settings** -> **OAuth Apps** -> **Register a new application**.
2. **Homepage URL**: `https://dualops-app-769621790187.us-central1.run.app`
3. **Authorization callback URL**: `https://dualops-app-769621790187.us-central1.run.app/api/auth/github/callback`
4. Register the app, then click **Generate a new client secret**.
5. Copy both the **Client ID** and **Client Secret**.

### 2. Google OAuth Credentials Setup
1. Open the **Google Cloud Console**, go to **APIs & Services** -> **Credentials**.
2. Click **Create Credentials** -> **OAuth client ID**. (If prompted, configure the OAuth Consent Screen first with user-facing options).
3. Select **Web application** as the application type.
4. **Authorized JavaScript origins**: `https://dualops-app-769621790187.us-central1.run.app`
5. **Authorized redirect URIs**: `https://dualops-app-769621790187.us-central1.run.app/api/auth/google/callback`
6. Click **Create**, then copy the generated **Client ID** and **Client Secret**.

### 3. Update Cloud Run Service Variables
Update your deployed service with the live credentials using:

```bash
gcloud run services update dualops-app \
  --update-env-vars="GOOGLE_CLIENT_ID=your_real_google_client_id,GOOGLE_CLIENT_SECRET=your_real_google_client_secret,GITHUB_CLIENT_ID=your_real_github_client_id,GITHUB_CLIENT_SECRET=your_real_github_client_secret" \
  --region us-central1
```

---

## Persistent Database Storage (Optional)


By default, Cloud Run container filesystems are ephemeral (erased on restarts). If you want your SQLite database (`dualops.db`) to persist indefinitely, mount a **Google Cloud Storage (GCS) bucket** as a volume using the FUSE driver:

1. **Create a Cloud Storage Bucket**:
   ```bash
   gcloud storage buckets create gs://your-project-id-dualops-db --location=us-central1
   ```

2. **Mount GCS Bucket as a Volume**:
   ```bash
   gcloud run deploy dualops-app \
     --image gcr.io/your-project-id/dualops-app \
     --region us-central1 \
     --add-volume=name=db-volume,type=cloud-storage,bucket=your-project-id-dualops-db \
     --add-volume-mount=volume=db-volume,mount-path=/app/data
   ```
   This mounts your GCS bucket onto `/app/data` in the container, ensuring your SQLite database file (`dualops.db`) remains persistent across all container lifecycle restarts.
