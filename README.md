<div align="center">
    <h1>petty sync</h1>
    <p>A zero-dependency, async GitHub follower sync engine. Fetches your followers and following, computes the four key lists (followers, following, fans, non-followers), and lets you batch-unfollow non-followers or follow back fans via manual GitHub Actions. All state lives in your repo as JSON. No API keys beyond a PAT, no external libraries, no black-box automation.</p>
</div>

<br>

### ＃ Origin
Inspired by [Petty-Script ⌕](https://github.com/Shreyash0712/Petty-Script), which automates unfollowing users who unfollow you. This project takes a different approach: instead of a single black-box workflow, it separates data collection from batch actions so you can control the pace, preview the lists, and manage your follower/following ratio manually.

This isn't about competing or "winning" GitHub. We're all here to learn. But for some people, a big follower/following gap can be genuinely distracting or stressful. If that's you, this tool is here to help you tidy that number so it stops taking up mental space. That's all.

<br>

### ＃ CONFIGURE THE PAT FIRST!

This project needs a **Personal Access Token** to work. It's the only secret you'll manage.

+ **What kind:**<br> Classic PAT (fine-grained tokens don't support the `user:follow` scope).

+ **What scope:**<br> Only `user:follow`. Nothing else. No `repo`, no `admin`, no write access to your code.

+ **Where it goes:**<br> Repository **Settings ➜ Secrets and variables ➜ Actions ➜ New repository secret**, named exactly `USER_PAT`. The workflows read it from there!

<br>

### ＃ Features

+ **Four lists, always fresh**:<br>`followers`, `following`, `fans` (follow you back? no), `non-followers` (you follow, they don't). Saved as JSON in your repo.

+ **Sync only reads**:<br>the scheduled job fetches data and commits it. It never touches anything else.

+ **Batch unfollow**:<br>reads the non-followers list, unfollows a set number at a time, removes them from the list. **Manual trigger only**.

+ **Batch follow**:<br>reads the fans list, follows a set number at a time, removes them from the list. **Manual trigger only**.

+ **Auto report**:<br>after each sync, generates a Markdown summary and a small SVG badge you can embed in your profile.

+ **Zero dependencies**:<br>Python standard library only. No pip installs beyond the repo itself.

+ **Safe by default**:<br>2-second delay between requests, dry-run option, and you control when batches run.

<br>

### ＃ How to run it CAREFULLY

+ **Sync first.**<br> Trigger the sync workflow (or wait for the schedule). This refreshes all four JSON lists. Nothing is mutated.

+ **Check the report.**<br> Open `stats/README.md` to see current counts and the gap.

+ **Dry-run a batch (optional!).**<br> Trigger unfollow or follow with `dry_run=true` to preview exactly who would be affected.

+ **Run for real, small.**<br> Set `limit=50` or `100` for your first real batch. Watch the logs.

+ **Wait between runs.**<br> Don't run batches back-to-back. Give it a few hours, or a day.

+ **Scale up slowly.**<br> If logs look clean, increase `limit` or run more often. If you see failures, stop and lower it.

<br>

### ＃ Badge Colors

The SVG badge generated in `stats/badge.svg` uses two colors you can control:

| Color | What it styles | Default |
|---|---|---|
| Label background | The left side ("followers/following") | `#555` |
| Value background | The right side (the numbers) | `#D71921` |

You can set them in two ways:

1. **Per run (manual trigger):**<br> When you trigger the **Stats Report** workflow manually, fill in the `label_color` and `value_color` inputs with any hex value (e.g. `#1f6feb` for GitHub blue).

2. **Persistent (recommended):**<br> Add two repository variables under **Settings ➜ Secrets and variables ➜ Actions ➜ Variables**:<br>
    ● `BADGE_LABEL_COLOR`<br>
    ● `BADGE_VALUE_COLOR`<br>
    These apply to both manual runs and automatic runs after a sync. Leave them unset to use the defaults.

> [!TIP]
> To change the colors, update the variables and re-run the Stats Report workflow. The new `stats/badge.svg` will be committed automatically.
