# Connecting a repository (only when it is not connected to CloudAEye yet)

`INIT` is the answer that sent you here: `start_session`'s, with `gate: repository`, or
`initialize_repository`'s. `repo_url` is `ORIGIN`, as the skill's first command printed it, and `provider` the one the skill worked out from its host.
Call `initialize_repository` with them, with `monitor_branch` (empty at first), and with
`connection` once one is chosen, until
`INIT.status` is `ready` or `initialized`; stop on an error, a conflict, or the timeout below.

- `ready`: go back to the skill, which calls `start_session` again with the same fields.
- `initialized`: the repository was connected just now, and CloudAEye is building its picture of
  the code, which takes 10–15 minutes. Say so and stop: a review before then sees only the diff.
  The user runs the command again once it is built.

## `branch_required`

Find the remote's default branch with this read-only command:

```bash
git symbolic-ref --short refs/remotes/origin/HEAD
```

It prints `origin/<name>`; `<name>` is `BASE_BRANCH`. Ask `Branch to monitor [BASE_BRANCH]:`. Enter
keeps `BASE_BRANCH`. Never offer the branch the user is working on. When the command printed
nothing, require an answer: one branch name, with no spaces, no `..` and no leading `-`. Call
`initialize_repository` again with `monitor_branch` set to it. Use
that same value on every later call.

## `connection_required`

Several connections (GitHub connections or GitLab tokens) can see the repository. List each
`INIT.connections` entry's `name` as a numbered list and ask `Connection to use [1]:`; Enter keeps
1. Never choose for the user. Call `initialize_repository` again with the same `provider`, `repo_url` and
`monitor_branch`, and `connection` set to the chosen entry's `id` (never its `name`). Use that
same value on every later call. If it answers `connection_required` again, report its `reason`
and stop.

## `setup_required`

The repository is not connected to CloudAEye yet. Give the user `INIT.integration_url` as a link to
open (only an `https://` address).

Tell the user to finish connecting in the browser. Then call `initialize_repository` every 10
seconds, at most 30 times, with the same `provider`, `repo_url`, `monitor_branch` and
`connection`.
`provider_connected` alone is not success: wait for `ready` or `initialized`.

## Anything else

Report `INIT.status` with its `reason` and `remedy` as written, and stop.
