# Smart Scroll Video

A swipe feed of educational YouTube Shorts from a fixed list of channels. Videos play in YouTube's own player.

- `channels.json`: the channels allowed in the feed
- `blocked.json`: videos that never appear
- `quizzes.json`: questions, by video id
- `update.py`: refreshes `videos.json` from YouTube's public feeds (no key needed)
- `.github/workflows/site.yml`: refreshes and publishes the site every 6 hours

## Put it online with GitHub Pages
1. Create a public repository and add these files, including the `.github` folder.
2. In the repository, open Settings, then Pages, and set Source to **GitHub Actions**.
3. Open Actions, choose **Refresh and publish**, and press **Run workflow**.

To run it on your own computer instead: `python3 serve.py --open`
