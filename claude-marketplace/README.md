# CloudAEye Plugin

**Bug and security review of your code changes, in Claude Code.**

Coding agents write code faster than teams can check it. CloudAEye reviews your change before you commit it, or an open pull request, and returns numbered findings with the file, the line and how severe each one is. In an independent open-source benchmark of AI code review tools, CloudAEye ranked #1 with a 66.7% F1 score, outperforming 20 other tools evaluated ([see the results](https://www.cloudaeye.com/products/code-review/benchmark-2026/)). It is free for developers.

CloudAEye reviews against its picture of the whole repository, not only the diff: a changed function's callers, the definitions it relies on, and code in files the change never touched. None of the commands edits your code. You choose which findings to fix, and Claude fixes them.

## Commands

| Command | Purpose |
|---|---|
| `/cloudaeye:init` | Connect the current repository to CloudAEye and choose the branch your changes are compared against. Run it once per repository. |
| `/cloudaeye:inspect` | Find bugs: logic errors, missed edge cases, invalid input, concurrency problems, broken signatures. Returns a verdict and numbered findings. The quick pass after each coding task. |
| `/cloudaeye:security` | Find security issues in application code (OWASP), in LLM, AI-agent and MCP code, and secrets on the changed lines. |
| `/cloudaeye:review` | Bugs and security in one full review, before a significant pull request. |

- With no argument, a review covers your **uncommitted changes**.
- With a path (`/cloudaeye:review src/auth/`), it reviews only the changes under that path.
- With a pull-request number (`/cloudaeye:review #412`), it reviews that **open pull request**. The pull request must merge into your connected branch, must not come from a fork, and can change at most 50 files.
- `--critical`, `--high`, `--medium` or `--low` reports only findings at or above that severity.
- Reviewing the same change a second time costs nothing.

## Get started

1. **Install the plugin** in Claude Code from Anthropic's plugin directory: run `/plugin`, find **CloudAEye** under **Discover**, install it, and restart Claude Code.
2. **Sign in.** Run `/mcp`, select CloudAEye, choose **Authenticate** and finish in the browser. No account yet? [Sign up free](https://console.cloudaeye.com/auth/sign-up). Claude Code keeps you signed in.
3. **Connect your repository.** In your Git repository, run `/cloudaeye:init`. It asks which branch your changes are compared against, and may send you to the CloudAEye console to finish connecting. CloudAEye then builds its picture of the code, which takes 10–15 minutes depending on the repository's size.
4. **Review.** Run `/cloudaeye:inspect` after each coding task, `/cloudaeye:security` when a change touches security, or `/cloudaeye:review` before you open a pull request.

The commands run in Claude Code opened in a Git repository with a GitHub, GitLab or Bitbucket remote. They need Git 2.30 or newer (on Windows, Git for Windows provides it, and the Bash the commands run in).

**Claude Code asks before each new step, the first time.** The commands run no script of their own. A command finds your repository with a read-only `git` command, and a review of uncommitted changes uploads them with one command line that Claude Code shows you before it runs. Choose **Yes, and don't ask again** for each. The upload line asks on your first two runs, and after that nothing is asked again in that repository, in any session.

## Team settings

If your repository has `.cloudaeye.config` or `.cloudaeye.rules` files, the reviews apply them: a severity floor, paths that are never reviewed, your team's review rules, and the model. A file covers its own directory and everything below it. A pull request reads them from its target branch, so it cannot loosen its own settings. With neither file, CloudAEye's defaults apply.

## What leaves your machine

- A review of your uncommitted changes uploads their `git diff`, new files included, to `https://api.cloudaeye.com/mcp`. The diff is taken through a copy of git's index in a gitignored `.cloudaeye/` folder, so your own index is never changed. The upload's address and its write-only token for this session are kept in `.cloudaeye/upload.curl`, which the upload reads.
- Your `.cloudaeye.config` and `.cloudaeye.rules` files, when there are any, go with the change so CloudAEye can apply your team's settings. They are not stored.
- A pull-request review (`#412`) uploads no code: CloudAEye reads the pull request from your Git provider itself.
- Nothing reads credentials from your machine. To review with your own LLM, save your provider's API key in the CloudAEye console (Settings → LLM → Bring your own LLM). The plugin never asks for a key, reads one or sends one.
- The commands contact no other host, apart from your repository's own Git remote.
- The commands post nothing anywhere: no pull-request comment, no review request, no ticket. Findings are shown to you in Claude Code.

Sign-in needs an interactive client, so unattended CI is not supported yet.

## Update

Plugins from Anthropic's directory update with Claude Code's own updates. Then start a new session, or run `/reload-plugins`. Updating does not sign you out.

## Troubleshooting

- **CloudAEye shows "Needs authentication":** open `/mcp` and choose **Authenticate**.
- **A command or its tool is missing:** update the plugin, then start a new session.
- **The upload fails with error 22 and `invalid upload token`:** the upload grant belongs to another session. Run the command again.
- **The upload fails with error 6 or 7:** check network access.
- **The review says the repository isn't connected:** run `/cloudaeye:init` in it, then run the review again.
- **The review says CloudAEye hasn't mapped the repository yet:** it is still building its picture of the code after `/cloudaeye:init`. Run the review again in a few minutes.
- **The review says it used your last commit as its baseline:** your clone has no `origin/<connected branch>`. Make sure the connected branch exists on your remote and in your clone.
- **`error: unknown option 'merge-base'`:** update Git to 2.30 or newer.

More about CloudAEye, including its other commands and self-hosted servers, is in the [User Guide](https://docs.cloudaeye.com/user-guide/mcp/usage-guide.html).

## Privacy

How CloudAEye handles your data: [Plugin privacy policy](https://github.com/CloudAEye/cloudaeye-plugin/blob/claude-release/claude-marketplace/PRIVACY.md) · [Website privacy policy](https://www.cloudaeye.com/privacy-policy.html) · [Terms](https://www.cloudaeye.com/terms.html). Questions: support@cloudaeye.com.

## License

MIT. See [LICENSE](LICENSE). The plugin is a client of the CloudAEye service, whose use is governed by the terms above.
