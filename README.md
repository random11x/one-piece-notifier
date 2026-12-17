# One Piece Chapter Notifier

A lightweight, spoiler-free Discord notifier for new One Piece manga chapters published on TCB Scans. It runs automatically using GitHub Actions, so no dedicated Discord bot, server, or always-on computer is required.

## Features

- Checks for new chapters every five minutes (subject to GitHub scheduling delays).
- Sends Discord notifications with chapter numbers and direct reading links, without chapter titles.
- Supports `@everyone`, `@here`, individual user mentions, role mentions, or no mention.
- Saves the last notified chapter and automatically commits changes to prevent repeat alerts during normal operation.
- Uses only the Python standard library; no external dependencies.

## Setup

1. Fork this repository or copy `check.py` and `.github/workflows/check.yml` into your own GitHub repository. A public repository can use standard GitHub-hosted runners for free.
2. In your Discord server, open **Server Settings → Integrations → Webhooks → New Webhook**.
3. Choose the destination channel and copy the webhook URL.
4. In GitHub, open **Settings → Secrets and variables → Actions → New repository secret**.
5. Configure the secrets described below.
6. Open **Actions → One Piece chapter alerts → Run workflow**. If using a fork, enable Actions and scheduled workflows when prompted.
7. Confirm that Discord receives a setup message and that `last_chapter.txt` appears in the repository.

The workflow requests `contents: write` permission to save chapter state. Repository or organization restrictions and branch protection rules must allow the workflow to push to the default branch.

## Configuration

| Secret | Required | Description |
| --- | --- | --- |
| `DISCORD_WEBHOOK_URL` | Yes | Discord webhook URL for the notification channel. |
| `DISCORD_USER_ID` | No | Controls who gets mentioned in notifications. |

### Mention options

| `DISCORD_USER_ID` value | Behavior |
| --- | --- |
| `@everyone` | Mentions everyone in the channel. |
| `@here` | Mentions online members in the channel. |
| `123456789012345678` | Mentions the specified user (replace with a real user ID). |
| `role:123456789012345678` | Mentions the specified role (replace with a real role ID). |
| Empty or missing | Sends without a mention. |
| Unrecognized or malformed value | Sends without a mention. |

Invalid IDs that pass these checks may fail to mention anyone or cause an API error. Individual Discord notification settings may suppress mentions. The configured mention also applies to the initial setup confirmation.

To obtain a user ID, enable **User Settings → Advanced → Developer Mode** in Discord, then right-click the user and select **Copy User ID**.

Never commit your webhook URL to the repository or share it publicly. If it is exposed, regenerate or replace the webhook and update the GitHub secret.

### Role mentions

1. Enable **User Settings → Advanced → Developer Mode** in Discord.
2. Open **Server Settings → Roles**, right-click the desired role, and select **Copy Role ID**.
3. Ensure the role is mentionable or the webhook has the required permission to mention it.
4. Set the GitHub secret `DISCORD_USER_ID` to `role:` followed immediately by the copied ID, for example `role:123456789012345678`.
5. Save the secret.

A dedicated opt-in role such as **One Piece Alerts** lets members receive notifications without pinging the entire server.

Never commit your webhook URL to the repository or share it publicly. If it is exposed, regenerate or replace the webhook and update the GitHub secret.

## How it works

1. GitHub Actions fetches the TCB Scans chapter listing using `check.py`.
2. The script extracts chapter numbers and their links.
3. On the first successful run, it sends a setup confirmation and saves the latest chapter number in `last_chapter.txt`.
4. On later runs, it sends alerts for any available chapters newer than the saved number, in ascending order.
5. After successful notifications, the workflow commits the updated state back to GitHub. If there are no new chapters, no notification or state commit is needed.

### Example notification

> @everyone 🏴‍☠️ **One Piece Chapter 100 is out!**

## Testing

- **Initial setup:** Run the workflow manually with no `last_chapter.txt` file. Expect a setup confirmation.
- **Duplicate prevention:** Run a new manual workflow without changing the state file. Expect no new message if no new chapter has appeared.
- **New chapter alert:** Edit `last_chapter.txt` to contain an older valid chapter number, commit the change, and run the workflow manually. This may send multiple alerts if several newer chapters exist.
- **Reset:** Delete `last_chapter.txt`, commit the deletion, and run the workflow again to reinitialize tracking and send a setup confirmation.

Manual tests can trigger real Discord mentions, including `@everyone`. Temporarily remove the mention secret if you do not want to ping others during testing.

## Schedule and maintenance

The default schedule in `.github/workflows/check.yml` is `3-58/5 * * * *`, which checks at minutes 3, 8, 13, and so on, every hour. Scheduled runs are best-effort and may be delayed or skipped by GitHub.

GitHub may disable scheduled workflows in public repositories after 60 days without repository activity. Automatic chapter commits help maintain activity, but a long manga hiatus may still require manually re-enabling the workflow. Private repositories are subject to GitHub Actions usage limits.

## Troubleshooting

| Issue | What to check |
| --- | --- |
| No Discord message on a repeat run | This is normal if there are no new chapters. |
| Webhook request fails | Verify `DISCORD_WEBHOOK_URL` and check whether the webhook still exists. |
| Mention does not work | Verify the secret, updated mention code, and Discord notification settings. |
| No chapter links found | TCB Scans may be unavailable, blocking automated requests, or using a changed page layout. |
| State file is not committed | Check Actions logs, workflow write permissions, and branch protection. |
| Scheduled runs stop | Check whether the workflow is enabled and whether the repository has been inactive. |

Open the **Actions** tab and select a workflow run to inspect its logs. A successful Discord post followed by a failed state push can cause a repeat notification on the next run; delivery is not guaranteed to be exactly once.

## Repository structure

```text
.github/
    workflows/
        check.yml
check.py
last_chapter.txt  # Generated automatically after the first successful notification
README.md
```

## Disclaimer

This is an unofficial fan-made notification utility. It is not affiliated with One Piece, TCB Scans, Discord, or GitHub. It monitors chapter listings; it does not download or redistribute manga pages.

