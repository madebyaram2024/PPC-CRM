# Deploying to Coolify

This guide provides step-by-step instructions for deploying the customer management application to Coolify.

## Prerequisites

- A Coolify instance set up and running.
- A GitHub account with the application code pushed to a repository.

## 1. Database Setup

First, set up a PostgreSQL database on Coolify:

1.  Navigate to the **Databases** tab in your Coolify dashboard.
2.  Click on **Add Database** and select **PostgreSQL**.
3.  Configure the database settings (e.g., name, password) and click **Create**.
4.  Once the database is created, go to the **Connection Info** tab and note the **Database URL**. You will need this for the backend setup.

## 2. Backend Deployment

Next, deploy the FastAPI backend:

1.  Go to the **Applications** tab and click **Add New Application**.
2.  Select **Git Repository** and choose your application's repository.
3.  In the **Configuration** tab, set the **Build Pack** to **Nixpacks**.
4.  Set the **Root Directory** to `backend`.
5.  In the **Environment Variables** tab, add a new variable:
    -   `DATABASE_URL`: Use the Database URL from the PostgreSQL setup.
6.  Click **Deploy**. Coolify will automatically detect the `nixpacks.toml` file and start the backend server.

## 3. Frontend Deployment

Finally, deploy the static frontend:

1.  Go to the **Applications** tab and click **Add New Application**.
2.  Select **Git Repository** and choose your application's repository.
3.  In the **Configuration** tab, set the **Build Pack** to **Nixpacks**.
4.  Set the **Root Directory** to `frontend`.
5.  In the **Environment Variables** tab, add a new variable:
    -   `API_URL`: The URL of your deployed backend application (e.g., `https://your-backend-app.coolify.app`).
6.  Click **Deploy**. Coolify will serve the static files.

## 4. Final Steps

- **Set the `API_URL` in the frontend code**: In the `frontend/index.html` file, you may need to update the JavaScript code to use the `API_URL` environment variable to connect to the backend.
- **Push-to-Deploy**: Coolify will automatically redeploy your application every time you push changes to your configured GitHub branch.
