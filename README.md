# Family Secret Santa — Private PIN Edition (Render)

A ready-to-deploy Secret Santa web app built with Flask and Gunicorn for:
محمد، جمانه، سيرين، تويا، نسرين، منال، منى، مها، الحجه، علي، لوجي، ادهم، ريناد

## Privacy Lock (Nobody Can Peek!)
- Every family member gets their own **private 4-digit code** generated deterministically from `SECRET_SEED`.
- To see their Secret Santa match, they must enter **both their name and their own 4-digit code**.
- You (the organizer) visit `https://your-site.onrender.com/organizer` and enter your `ADMIN_KEY` password.
- The organizer page **never spoils who got whom**—it only shows each person's code with **Copy** and **WhatsApp** buttons so you can message each person privately in seconds.

## Deploy to Render (Free Tier)
1. Upload all files inside this folder (keeping `templates/index.html` and `templates/organizer.html` inside the `templates` folder) to a GitHub repository.
2. On [Render](https://render.com), click **New +** → **Web Service** and connect the repository.
3. Settings:
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app --bind 0.0.0.0:$PORT`
   - **Instance Type:** Free
4. Under **Environment Variables**, add two variables:
   - `SECRET_SEED`: any secret phrase (e.g., `family-winter-2026-xyz`). Change this anytime to reshuffle everyone's matches and codes.
   - `ADMIN_KEY`: your private organizer password (e.g., `my-santa-admin-2026`) to unlock `/organizer`.
5. Click **Create Web Service**. Once **Live**, open `https://<your-site>.onrender.com/organizer`, sign in with `ADMIN_KEY`, and tap **WhatsApp** next to each name to send everyone their private code.
