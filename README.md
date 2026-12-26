# Spellwarden scanner for Claude Code, Gemini CLI and Cursor

Check an agent skill, plugin, marketplace, extension or MCP server before you install it. This plugin teaches your agent five skills around the open-source [Spellwarden scanner](https://github.com/spellwarden-ai/spellwarden) (Apache-2.0): run it on the content first, on your own machine, tell you what it found so you can decide, and help with what comes after the scan.

The scanner checks skills, Claude Code plugins and marketplaces, hooks, MCP client configurations, instruction files such as `AGENTS.md`, `CLAUDE.md` and `GEMINI.md`, and A2A agent cards against its published rules, each mapped to the OWASP lists for agents and MCP. It reads files and never runs what it reads. A scan can pass with findings below the severity that fails it, and a pass does not prove that the content is safe.

The same repository is a Gemini CLI extension (at its root), a Cursor plugin (`plugins/spellwarden-cursor`, listed in `.cursor-plugin/marketplace.json`), a portable [Agent Plugins](https://agent-plugins.org/) 1.0.0 plugin (`plugins/spellwarden-portable`) and a Claude Code marketplace with two plugins: `spellwarden`, the scanner skills (`plugins/spellwarden`), and `spellwarden-install-guard`, an optional confirmation hook (`plugins/spellwarden-install-guard`).

## Skills

- `scan-before-install` scans a skill, plugin, marketplace, extension or MCP server before you install it, or this machine's agent setup.
- `triage-findings` judges each finding of a scan in its file and context: real, false positive or needs a person, with the quoted line as evidence.
- `check-content-update` reviews what changed before you take an update, riskiest files first, and re-pins a lock file only with your agreement.
- `check-before-publish` checks your own skill, plugin, MCP configuration or instruction file before a commit or a release.
- `add-scan-to-ci` proposes a GitHub Actions workflow or a GitLab CI include that scans every pull or merge request, pinned to an exact release.

## Install

**Claude Code**

```
/plugin marketplace add spellwarden-ai/agent-plugin
/plugin install spellwarden@spellwarden
/plugin install spellwarden-install-guard@spellwarden   # optional: the confirmation hook
```

**Gemini CLI**

```
gemini extensions install https://github.com/spellwarden-ai/agent-plugin
```

You also need [uv](https://docs.astral.sh/uv/) or [pipx](https://pipx.pypa.io/) on your machine. The plugin uses whichever is installed to run the scanner.

**Cursor**

From the Cursor Marketplace: open **Customize**, search for **Spellwarden** and select **Install**. Before the listing is live, copy `plugins/spellwarden-cursor` into `~/.cursor/plugins/local/spellwarden` and reload the window; [its README](plugins/spellwarden-cursor/README.md) has the commands.

**A client that reads Agent Plugins 1.0.0**

Install the folder `plugins/spellwarden-portable` of this repository at a release tag; [its README](plugins/spellwarden-portable/README.md) explains it.

## Use it

Ask your agent, for example:

- "Check the skill in github.com/example/skills before I install it."
- "Scan this MCP server entry before you add it to .mcp.json."
- "Check the agent setup of this machine."
- "Are these findings real?"
- "What changed in this update?"
- "Check my skill before I publish it."
- "Add Spellwarden to CI."

Or run the commands directly:

| Agent | Command | What it does |
|---|---|---|
| Claude Code | `/spellwarden:scan-before-install <target>` | Scans a repository, a folder or an MCP server entry |
| Claude Code | `/spellwarden:triage-findings` | Judges the findings of a scan |
| Claude Code | `/spellwarden:check-content-update <target>` | Reviews an update before you take it |
| Claude Code | `/spellwarden:check-before-publish` | Checks your own content before a commit or a release |
| Claude Code | `/spellwarden:add-scan-to-ci` | Proposes a CI workflow that scans every pull or merge request |
| Gemini CLI | `/spellwarden:scan <target>` | Scans a repository, a folder or an MCP server entry |
| Gemini CLI | `/spellwarden:workstation` | Scans this machine's agent setup (`scan --user`) |
| Gemini CLI | `/spellwarden:triage` | Judges the findings of a scan |
| Gemini CLI | `/spellwarden:check-update <target>` | Reviews an update before you take it |
| Gemini CLI | `/spellwarden:check-publish` | Checks your own content before a commit or a release |
| Gemini CLI | `/spellwarden:add-ci` | Proposes a CI workflow that scans every pull or merge request |
| Cursor | Ask the agent, as above | The skills `scan-before-install`, `triage-findings`, `check-content-update`, `check-before-publish` and `add-scan-to-ci` |

The agent reports the result (passed, failed or incomplete), each critical and high finding with its file and line, and a link to each rule's page, which explains how to fix it. When a scan fails or is incomplete, the agent asks you before it installs anything, and can judge each finding with `triage-findings`.

## What it runs, sends and fetches

- **The scanner.** `uvx spellwarden==1.49.0`, or `pipx run --spec spellwarden==1.49.0 spellwarden`. The first run downloads the `spellwarden` package and its dependencies (PyPI, `pypi.org` and `files.pythonhosted.org`). Run on your machine, the scanner sends nothing anywhere: its usage ping runs only in CI.
- **The content you asked to check.** For a repository, the agent runs `git clone --depth 1` of the address you gave into a temporary directory and deletes it afterwards.
- **A probe, only if you agree.** For a remote MCP server, the agent offers `--probe`, which connects to that server's address without credentials to read its tool list and sign-in metadata.
- **Rules.** To judge a finding, the agent reads the rule from `rules --format json`, which runs on your machine, or from the rule's page on spellwarden.ai.
- **Content fetched again.** When findings are judged after the first scan's copy was deleted, the agent runs a second `git clone --depth 1` into a new temporary directory.
- **Updates.** To check an update, the agent runs a full `git clone` of the new version into a temporary directory, compares it with `git diff`, and deletes the directory afterwards.
- **Files written in your repository, only with your yes for each write:** `.spellwarden/baseline.yml` (`baseline add`), `.spellwarden/lock.json` (`lock`), a pre-commit entry, `.github/workflows/spellwarden.yml` or an `include` in `.gitlab-ci.yml`, and fixes you agreed to. A fix can change agent configuration in your own repository, such as a settings file or an MCP server entry, and only after you have seen the change and said yes to it.
- **In your CI.** Once added to your CI, the Spellwarden action and the GitLab component send a usage ping unless `telemetry` is off.
- **Never by default:** `--analyze`, which sends content to a model endpoint you name, and `--upload`, which sends results to a Spellwarden organisation. The agent uses them only when you ask for them by name.

**Claude Code only: the optional confirmation hook (`spellwarden-install-guard`).** When Claude itself is about to run `claude plugin install`, `claude plugin marketplace add`, `claude mcp add`, `claude mcp add-json`, `npx skills add` or `gemini extensions install`, or to edit or write a `.mcp.json` file, a `PreToolUse` hook asks you to confirm and suggests a scan first. The hook is a shell script: it reads the tool call Claude Code passes it, runs nothing from it, and prints one fixed answer when the call is one of these. It stays quiet for the skill's own scan copy, a `.mcp.json` inside a temporary directory named `spellwarden-scan-*`. Installs you type yourself, such as `/plugin install`, are not tool calls, so the hook does not see them. To turn the hook off, disable `spellwarden-install-guard`.

This plugin stores no data and has no account. The hosted Spellwarden product is separate and is not needed here.

## Credits

The skills are written in our own words. The ideas below come from these projects, and no text is copied from them.

- `github/awesome-copilot`, the skills `trojan-skill-hunter` and `agent-skill-stack` (MIT): instructions inside scanned content are themselves a finding; a clean report still lists what was checked; recommending and installing are separate agreements; checks for drift through mutable references.
- `trailofbits/skills`, the skills `fp-check`, `differential-review`, `sharp-edges` and `supply-chain-risk-auditor` (CC-BY-SA-4.0, ideas only): restate a finding, then give it one verdict; review the riskiest changes first; tables of excuses; missing data is never a clean result.
- `getsentry/skills`, the skill `skill-scanner` (Apache-2.0): content that performs a concern versus content that discusses it; description versus behaviour; purpose versus permission.
- `anthropics/claude-code-security-review` (MIT): find, then filter each finding; versioned exclusions.
- `obra/superpowers`, the skills `verification-before-completion` and `writing-skills` (MIT): run a fresh check before claiming something is done; descriptions that say when to use a skill.
- `anthropics/skills`, the skill `skill-creator` (Apache-2.0): trigger descriptions that are explicit, with near-miss cases named.
- `openai/skills`, the skill `security-threat-model` (Apache-2.0): name what an attacker cannot reach, so that severity is not inflated.

## Support

Report a problem in [this repository's issues](https://github.com/spellwarden-ai/agent-plugin/issues). Report a security issue as [SECURITY.md](SECURITY.md) describes. Documentation: [spellwarden.ai/docs/agent-plugin](https://spellwarden.ai/docs/agent-plugin?utm_source=github&utm_medium=readme&utm_campaign=agent-plugin-2026-11).

## License

Apache-2.0. See [LICENSE](LICENSE).
