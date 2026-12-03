# CloudAEye plugin: privacy policy

Last updated: 4 December 2026

This policy covers the CloudAEye plugin for Claude Code and the CloudAEye service it connects to
(`https://api.cloudaeye.com/mcp`), run by CloudAEye. It describes what the plugin sends, what the
service keeps, for how long, and who else sees it. CloudAEye's website, sign-up and billing are
covered by the [CloudAEye privacy policy](https://www.cloudaeye.com/privacy-policy.html).

## What the plugin sends

- **Your code change.** A command on uncommitted work uploads that change's `git diff`, new files
  included. A command on a pull request uploads nothing from your machine: the service reads the
  pull request from your Git provider through the integration your organisation connected.
- **Your team's settings files**, when present: `.cloudaeye.config` and `.cloudaeye.rules`, sent
  with the change and read to apply your team's settings. They are not stored.

The plugin reads no credentials from your machine and sends nothing to any other service.

## What the service receives besides

- **Your sign-in.** You sign in with your CloudAEye account (OAuth). It identifies your
  organisation and your account.
- **Repository context.** When you connect a repository with `/cloudaeye:init`, CloudAEye indexes its code so that reviews
  can see callers and definitions beyond the change. To answer a command it also reads the pull
  request under review, and the changed files as they were before the change, from your Git
  provider, through the integration your organisation connected.
- **Usage records.** For each command: which command ran, when, for which repository and pull
  request, its outcome, and how many AI model tokens it used.

## How it is used

Only to run the commands you ask for, show their results to you, and account for usage and
billing. CloudAEye does not sell personal information.

## AI model providers

To review code, the service sends the relevant code and context to the AI model provider configured
for your organisation in the CloudAEye console: CloudAEye's default provider, or a provider and key
your organisation supplies. That provider's handling of the data is governed by its own terms.

## Where results go

Results stay with you. The plugin's commands show their findings in Claude Code and post nothing on
a pull request, an issue or a ticket.

## How long it is kept

**What the plugin sends** is gone within 30 days of its last use:

| Data | Kept |
|---|---|
| Uploaded changes, staged files and review results | deleted after 7 days without activity |
| Settings files | not stored |
| The review session's record (repository and branch) | deleted after 30 days without activity |
| Command results in the queue | removed after 7 days; the job record after 30 days |

**What CloudAEye produces or reads itself**, rather than receiving from the plugin, is kept while
your organisation uses CloudAEye:

| Data | Why |
|---|---|
| The repository index, which CloudAEye builds from your Git provider | so reviews can see beyond the change |
| Usage records | for your organisation's usage and billing |

To have any of it deleted sooner, write to support@cloudaeye.com.

## Where it is stored

The hosted service runs in the AWS US East region. A self-hosted installation keeps its data in the
customer's own AWS account.

## Security

Connections to the service are encrypted in transit. Each organisation's data is kept apart from
every other organisation's, and a session can be read only by the account that started it.

## Children

The plugin and the service are not intended for anyone under 18.

## Changes

When this policy changes, the date at the top changes with it, and the plugin's repository keeps
every earlier version.

## Contact

support@cloudaeye.com
