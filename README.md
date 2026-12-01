# Yogi's Daily Brief — self-refreshing news app

Fetches news by itself every day (6:00 AM and 6:00 PM IST) and shows it in the order
Tamil Nadu → India → World → Sports (Boxing first). Installs on your phone like an app.

## Set up (about 10 minutes, free)
1. Create a free account at github.com, then click **New repository**. Name it `daily-brief`.
2. Click **uploading an existing file** and drag in everything from this folder
   (including the `.github` folder). If `.github` does not upload, click
   **Add file → Create new file**, type `.github/workflows/daily.yml` as the name,
   and paste the contents of that file.
3. Go to **Settings → Pages**. Under Branch choose `main` and `/ (root)`, then Save.
4. Go to **Actions**, open **Refresh news**, click **Run workflow**. Wait about a minute.
5. Open `https://YOUR-USERNAME.github.io/daily-brief/` on your phone.
   - Android Chrome: ⋮ menu → **Add to Home screen**.
   - iPhone Safari: Share → **Add to Home Screen**.

After that it refreshes twice a day on its own. The Refresh button reloads the latest saved news.

## Optional: smarter summaries
In the repo go to **Settings → Secrets and variables → Actions → New repository secret**,
name `ANTHROPIC_API_KEY`, and paste a key from console.anthropic.com. The script then
asks Claude for a one-line summary and an importance rating for each headline.
Without it, the app uses the feed's own text and a simple keyword rule.

## Change what you follow
Edit `feeds.json`: add or remove RSS links and change how many stories each section shows.
Google News search links work for any topic: replace the words after `q=`.

## Notes
- GitHub Pages sites are public. The page only holds public news, but if you want it
  private, host the same files on Netlify or Cloudflare Pages with a password.
- GitHub pauses scheduled jobs on repositories with no activity for 60 days.
  If news stops updating, open Actions and re-enable it.
