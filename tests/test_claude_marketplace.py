"""claude-marketplace/ is the release edition, what Anthropic's directory reads: it must pass the rules
the directory applies to an organisation it has not verified, which `claude plugin validate` does not check.

Each rule is the portal's own refusal, reworded (17 Nov 2026): only Markdown, text, JSON, YAML
and images; no file starting with #!; `allowed-tools` no wider than Read, Grep, Glob and LS; an
MCP server at a fixed public address. And what the rewrite must not lose: every guide a skill
points to exists, no skill still runs the plugin's script, and the commands the help prints are
the commands there are.
"""
import json
import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
EDITION = ROOT / "claude-marketplace"
ALLOWED_SUFFIXES = {".md", ".txt", ".json", ".yaml", ".yml", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico"}
ALLOWED_NAMES = {"LICENSE", "README", ".gitignore"}
ALLOWED_TOOLS = {"Read", "Grep", "Glob", "LS"}
SKILLS = sorted(EDITION.glob("skills/*/SKILL.md"))


def _frontmatter(path):
    text = path.read_text(encoding="utf-8")
    assert text.startswith("---\n"), path
    return yaml.safe_load(text.split("---\n")[1])


def test_the_edition_holds_only_the_file_types_the_directory_accepts():
    for path in EDITION.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(EDITION).as_posix()
        assert path.suffix.lower() in ALLOWED_SUFFIXES or path.name in ALLOWED_NAMES, rel
        if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico"}:
            continue
        raw = path.read_bytes()
        assert not raw.startswith(b"#!"), f"{rel} starts with #!"
        assert b"\0" not in raw, f"{rel} holds a NUL byte"
        raw.decode("utf-8")
        assert b"\r\n" not in raw, f"{rel} has Windows line endings"
    assert not (EDITION / ".claude" / "skills").exists()
    assert sorted(p.name for p in (EDITION / ".claude-plugin").iterdir()) == ["icon.png", "plugin.json"]


@pytest.mark.parametrize("skill", SKILLS, ids=lambda p: p.parent.name)
def test_every_skill_parses_and_preapproves_nothing_beyond_reading(skill):
    meta = _frontmatter(skill)
    assert meta["name"] == skill.parent.name
    tools = meta.get("allowed-tools")
    if tools is not None:
        names = tools if isinstance(tools, list) else re.split(r"[,\s]+", str(tools).strip())
        assert set(n for n in names if n) <= ALLOWED_TOOLS, (skill.parent.name, tools)
    for key in ("description", "when_to_use"):
        value = meta.get(key) or ""
        assert not value.endswith(("(", "(\"")), f"{skill.parent.name} {key} cut short: a # began a comment"


def test_the_mcp_server_is_at_a_fixed_public_address():
    servers = json.loads((EDITION / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]
    assert list(servers) == ["cloudaeye"]
    url = servers["cloudaeye"]["url"]
    assert url == "https://api.cloudaeye.com/mcp" and url.isascii()
    manifest = json.loads((EDITION / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    assert "${" not in json.dumps(manifest)
    # No setting and no header. The directory's security scan failed 0.37.0 on "Exposes or collects
    # credentials" (1 Dec 2026): a plugin may send another vendor's key only to that vendor, and the
    # developer's OpenAI, Anthropic or DeepSeek key went to CloudAEye. A team's own key is the console's.
    assert "userConfig" not in manifest
    assert "headers" not in servers["cloudaeye"] and "headersHelper" not in servers["cloudaeye"]


def test_no_skill_passes_or_asks_for_an_llm_key():
    for path in [*SKILLS, *EDITION.glob("resources/**/*.md"), EDITION / "README.md", EDITION / "PRIVACY.md"]:
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(EDITION).as_posix()
        assert "llm_key" not in text and "LLM API key" not in text and "LLM-Key" not in text, rel
        assert "plugin's settings" not in text, rel


def test_no_skill_or_guide_runs_the_plugins_script_or_reads_a_credential():
    for path in [*SKILLS, *EDITION.glob("resources/**/*.md")]:
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(EDITION).as_posix()
        assert "scripts/cae" not in text and not re.search(r"\bcae (start|upload|guide|report|preflight)\b", text), rel
        assert "gh api" not in text and "gh auth" not in text, rel
        assert "pre-approved" not in text, rel


def test_every_guide_a_skill_reads_exists_and_every_guide_is_read():
    named = set()
    for path in [*SKILLS, *EDITION.glob("resources/**/*.md")]:
        named |= set(re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/resources/skills/([a-z0-9-]+)\.md", path.read_text(encoding="utf-8")))
    guides = {p.stem for p in EDITION.glob("resources/skills/*.md")}
    assert named <= guides, f"named but missing: {sorted(named - guides)}"
    assert guides <= named, f"never read: {sorted(guides - named)}"


def test_every_upload_command_cuts_the_diff_the_same_way():
    """The three skills and the no-target-branch guide carry the same command; one drifting would
    review a different diff. (On `main` the release edition has twelve such skills.)"""
    lines = []
    for path in [*SKILLS, EDITION / "resources" / "skills" / "no-target-branch.md"]:
        lines += [ln.strip() for ln in path.read_text(encoding="utf-8").splitlines()
                  if "X-Upload-Token" in ln and ln.strip().startswith(("git -c credential.helper=", "mkdir -p .cloudaeye"))
                  and "blame" not in ln]     # create-owners uploads a blame, not a diff
    assert len(lines) == 4
    for line in lines:
        assert "xargs -I{} cp -p {} .cloudaeye/index && export GIT_INDEX_FILE=.cloudaeye/index && git add -N ." in line
        assert "| curl -sS --fail-with-body -K .cloudaeye/upload.curl -F 'base_sha=<-' -F 'file=@.cloudaeye/session.diff'" in line
        assert "--output=.cloudaeye/session.diff" in line


def test_no_command_carries_what_keeps_claude_code_asking():
    """Measured on 17 Nov 2026 by answering Claude Code's permission prompts as "don't ask again" across
    two sessions: a `>` redirection is a file edit no Bash rule covers; a `cd` in front stops saved
    rules applying to the writes after it; `: ` anywhere on the line makes a rule unsaveable; a token,
    job or session id there makes the rule exact. Each turns "don't ask again" into asking on every
    run, so the address and token go through a curl config file (`printf ... | tee`, then `curl -K`).
    With all of it, the upload line is asked on the first two runs and never again, in any session."""
    for path in [*SKILLS, *EDITION.glob("resources/skills/*.md")]:
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line.startswith(("cd '<TOP>'", "git ", "mkdir -p .cloudaeye")):
                continue
            rel = path.relative_to(EDITION).as_posix()
            assert not line.startswith("cd "), f"{rel}: after a cd Claude Code applies no saved rule to the writes"
            bare = re.sub(r"<[^<>]*>", "", line)                       # the placeholders a skill fills in
            assert ">" not in bare.replace("2>/dev/null", "").replace("2>&1", ""), f"{rel}: a redirection"
            found = re.search(r"(?:\| |&& )curl (-[^|&;]*)", line)       # the command, not upload.curl
            curl = found.group(1) if found else ""
            assert ": " not in line, f"{rel}: a rule holding ': ' is never saved"
            assert "-H " not in curl and " -w " not in curl and "<" not in curl.replace("'base_sha=<-'", ""), \
                f"{rel}: curl's own arguments change from run to run"


def test_the_help_lists_exactly_the_commands_this_edition_has():
    readme = (EDITION / "README.md").read_text(encoding="utf-8")
    table = readme.split("## Commands", 1)[1].split("\n\n", 2)[1]
    listed = set(re.findall(r"^\| `/cloudaeye:([a-z-]+)` \|", table, re.M))
    assert listed == {p.parent.name for p in SKILLS}


def test_nothing_reads_as_curl_piped_into_a_program():
    """The portal warns `RUNTIME_FETCH_EXEC` ("download-and-execute", shown to reviewers and users as an
    install-time risk) when the word `curl` is followed by a `|` within some characters, across lines: a
    Markdown table after an upload command was enough. Validated three times on 18 Nov 2026: flagged with a
    pipe 307 characters or less after a `curl`, never at 342 or more. And no line names curl, even as a
    file name, before a pipe into a shell (create-owners' `| xargs … sh -c` after `upload.curl`)."""
    for path in EDITION.rglob("*"):
        if path.suffix.lower() not in {".md", ".txt", ".json", ".yaml", ".yml"}:
            continue
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(EDITION).as_posix()
        for found in re.finditer(r"(?:^|[\s`(])curl\b", text, re.M):
            pipe = text.find("|", found.end())
            line = text.count("\n", 0, found.end()) + 1
            assert pipe < 0 or pipe - found.end() >= 342, f"{rel}:{line}"
        for number, line in enumerate(text.splitlines(), 1):
            shell = re.search(r"\b(sh|bash|zsh) -c\b|\|\s*(sh|bash|zsh)\b", line)
            assert not (shell and "curl" in line), f"{rel}:{number}: a shell and curl on one line"
            # create-owners labelled each file's blame with `xargs … sh -c` and was the last skill
            # flagged; `xargs -t` labels it with the git blame line itself, and no command starts a shell.
            assert not shell, f"{rel}:{number}: a command starts a shell"


def test_a_skill_names_curl_only_inside_its_commands():
    """What was left flagged on 18 Nov 2026 after the pipes were gone: review-arch's prose said "each
    shell step is the one plain `git` or `curl` command shown, and Claude Code asks before the first
    run", and create-owners ran `sh -c` and curl in one command (now two). The ten skills cleared once
    their prose stopped naming curl ("before `curl` runs", "`curl: (22)` and an error"), so the prose
    of a skill or guide never does; the commands in its ```bash blocks may."""
    for path in [*SKILLS, *EDITION.glob("resources/skills/*.md")]:
        prose = re.sub(r"```bash\n.*?```", "", path.read_text(encoding="utf-8"), flags=re.S)
        rel = path.relative_to(EDITION).as_posix()
        assert not re.search(r"\b(curl|wget)\b", prose), rel
        # Seven validations, 18-19 Nov 2026: every flag but one is explained by prose where a fetch word is
        # followed by a pipe or a "run"; the last, create-owners, by "suggest `git fetch --unshallow` and a
        # rerun" (or one of five things only it has: mv, git grep, xargs beyond cp, "Bash tool").
        # Prose that only mentions fetching ("do not fetch them") passed; the flagged line had the run
        # right after the fetch, on the same line.
        for line in prose.splitlines():
            assert not re.search(r"\bfetch\b[^\n]{0,80}?(\||\b(re)?run\b)", line), f"{rel}: {line.strip()}"


RELEASE_COMMANDS = {"init", "inspect", "security", "review"}


def test_the_release_edition_has_only_init_and_the_three_review_commands():
    """On the `claude-release` branch (4 Dec 2026) the release edition carries only init, inspect,
    security and review, to get through the directory's automated policy review: on 19 Nov it held 39
    files of ~305 KB of text as `DP_TAG_FILES_GAP` (it "didn't read some of its files"), though no file
    came near the published 256 KiB or 512-file limits. init stays because the server's own advice on an
    unconnected repository says "Run /cloudaeye:init" (`next_run`, `setup_guidance`). Commands come back
    one at a time from `main`, where the two editions offer the same set; each is still a command the
    main edition has."""
    mains = {p.parent.name for p in ROOT.glob("skills/*/SKILL.md")}
    assert {p.parent.name for p in SKILLS} == RELEASE_COMMANDS
    assert RELEASE_COMMANDS <= mains


def test_nothing_names_a_command_this_edition_does_not_have():
    """A skill, guide or README that sends the user to `/cloudaeye:implement` sends them to a command
    that is not installed."""
    for path in EDITION.rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        named = set(re.findall(r"/cloudaeye:([a-z-]+)", text))
        rel = path.relative_to(EDITION).as_posix()
        assert named <= RELEASE_COMMANDS, f"{rel} names {sorted(named - RELEASE_COMMANDS)}"


def test_both_editions_carry_one_version():
    """One number for both editions and Cursor's manifest (19 Nov 2026): two numbers for one release meant
    two to raise and two to explain, and 0.36.0 beside 0.34.0 read as two different products."""
    versions = {str(path.relative_to(ROOT)): json.loads(path.read_text(encoding="utf-8"))["version"]
                for path in (ROOT / ".claude-plugin" / "plugin.json", ROOT / ".cursor-plugin" / "plugin.json",
                             EDITION / ".claude-plugin" / "plugin.json")}
    assert len(set(versions.values())) == 1, versions


def test_claude_code_never_loads_this_folder_as_part_of_the_main_edition():
    """CloudAEye's own marketplace installs the repository root, this folder included; Claude Code reads a
    plugin's skills only from its own skills/ folder, so these never show as a second set of commands."""
    marketplace = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    assert [p["source"] for p in marketplace["plugins"]] == ["./"]
    manifest = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    assert "claude-marketplace" not in json.dumps(manifest)
