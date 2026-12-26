# Spellwarden scanner for Cursor

Check an agent skill, plugin, marketplace, extension or MCP server before you install it. This plugin gives Cursor's agent five skills around the open-source [Spellwarden scanner](https://github.com/spellwarden-ai/spellwarden) (Apache-2.0): run it on the content first, on your own machine, tell you what it found so you can decide, and help with what comes after the scan.

The scanner checks skills, plugins and marketplaces, hooks, MCP client configurations (including Cursor's `mcp.json`), instruction files such as `AGENTS.md`, and A2A agent cards against its published rules, each mapped to the OWASP lists for agents and MCP. It reads files and never runs what it reads. A scan can pass with findings below the severity that fails it, and a pass does not prove that the content is safe.

## Install

From the Cursor Marketplace: open **Customize**, search for **Spellwarden** and select **Install**.

Before the listing is live, or to test a change, copy this folder into Cursor's local plugin folder and reload the window (**Developer: Reload Window**):

```
git clone --depth 1 https://github.com/spellwarden-ai/agent-plugin
mkdir -p ~/.cursor/plugins/local
cp -r agent-plugin/plugins/spellwarden-cursor ~/.cursor/plugins/local/spellwarden
```

You also need [uv](https://docs.astral.sh/uv/) or [pipx](https://pipx.pypa.io/) on your machine. The plugin uses whichever is installed to run the scanner.

## Use it

Ask the agent before an install, for example "Check the skill in github.com/example/skills before I install it", "Scan this MCP server entry before you add it to mcp.json" or "Check the agent setup of this machine". The agent reports the result (passed, failed or incomplete), each critical and high finding with its file and line, and a link to each rule's page. When a scan fails or is incomplete, it asks you before it installs anything.

Four more skills help after the scan. Ask, for example, "Are these findings real?" (`triage-findings`), "What changed in this update?" (`check-content-update`), "Check my skill before I publish it" (`check-before-publish`) or "Add Spellwarden to CI" (`add-scan-to-ci`).

## What it runs, sends and fetches

- **The scanner.** `uvx spellwarden==1.49.0`, or `pipx run --spec spellwarden==1.49.0 spellwarden`. The first run downloads the `spellwarden` package and its dependencies from PyPI (`pypi.org` and `files.pythonhosted.org`). Run on your machine, the scanner sends nothing anywhere: its usage ping runs only in CI.
- **The content you asked to check.** For a repository, the agent runs `git clone --depth 1` of the address you gave into a temporary directory and deletes it afterwards.
- **A probe, only if you agree.** For a remote MCP server, the agent offers `--probe`, which connects to that server's address without credentials to read its tool list and sign-in metadata.
- **Rules and updates.** To judge a finding, the agent reads the rule from `rules --format json` or from the rule's page on spellwarden.ai, and may clone the content again into a temporary directory. To check an update, it clones the new version and runs `git diff` in a temporary directory, deleted afterwards.
- **Files written in your repository, only with your yes for each write:** `.spellwarden/baseline.yml`, `.spellwarden/lock.json`, a pre-commit entry, a CI workflow or include, and fixes you agreed to. Once in your CI, the Spellwarden action and the GitLab component send a usage ping unless `telemetry` is off.
- **Never by default:** `--analyze`, which sends content to a model endpoint you name, and `--upload`, which sends results to a Spellwarden organisation.

The plugin holds five skills and no script, stores no data and has no account.

## Support

Report a problem in [the repository's issues](https://github.com/spellwarden-ai/agent-plugin/issues). Documentation: [spellwarden.ai/docs/agent-plugin](https://spellwarden.ai/docs/agent-plugin?utm_source=github&utm_medium=readme&utm_campaign=agent-plugin-2026-11).

## License

Apache-2.0. See [LICENSE](LICENSE).
