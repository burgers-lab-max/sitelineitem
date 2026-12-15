# lineitem.tv

The Line-Item homepage, hosted on GitHub Pages.

- `index.html`: the page. Video cards sit between the `VIDEOS:START` and `VIDEOS:END` markers.
- `update_videos.py`: reads the public feed of youtube.com/@Line-Item and rebuilds the latest 4 video cards.
- `.github/workflows/update-videos.yml`: runs that every 6 hours, or on demand from the Actions tab.
- `CNAME`: tells GitHub Pages the site lives at lineitem.tv.

## Going live
1. Settings > Pages: Source "Deploy from a branch", branch `main`, folder `/ (root)`. Custom domain: `lineitem.tv`.
2. Porkbun: Domain Management > lineitem.tv > DNS > Quick DNS Config > GitHub (enter the GitHub username `burgers-lab-max`). This replaces the domain's current DNS records.
3. Back in Settings > Pages, tick "Enforce HTTPS" once it's offered (DNS can take up to a day).
4. Actions tab > Update videos > Run workflow, to pull in real videos once the channel has some.

Optional: if the channel lookup ever fails, add a repository variable `YT_CHANNEL_ID` (starts with UC) under Settings > Secrets and variables > Actions > Variables.

Rule: no figures go on this page unless they come from a verified source. Until videos are posted, the videos section shows a "coming soon" note.
