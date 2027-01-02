# Changelog

## 1.39.0 (2027-01-02)

- Runs the scanner `spellwarden==2.4.0` (rules version 2027.01.03), up from 2.3.0. The command that starts an MCP server is judged like a hook, and four rules on MCP servers are new: SW-CFG-019 to SW-CFG-022. SW-SKL-005, SW-SKL-007, SW-SKL-008, SW-SKL-009, SW-SKL-049, SW-SKL-052 and SW-SKL-053 find more. A skill or a repository that passed can fail.
- The CI skill pins the GitHub Action and the GitLab component 2.4.0.

## 1.38.0 (2027-01-02)

- Runs the scanner `spellwarden==2.3.0` (rules version 2027.01.02), up from 2.2.0. SW-SKL-001, SW-SKL-006, SW-SKL-008, SW-SKL-019 and SW-SKL-037 find more, and a word that a comment, emphasis or an odd mark breaks up is read in one piece. A skill that passed can now have a finding. No rule is added.
- A scan names the dependency folders (`node_modules`, `.venv`, `venv`) that it left out, and the files that are not clean UTF-8.
- The CI skill pins the GitHub Action and the GitLab component 2.3.0.

## 1.37.0 (2026-12-31)

- Runs the scanner `spellwarden==2.2.0` (rules version 2026.12.31), up from 2.1.0. Files that a skill uses in its `.git`, `__pycache__`, `node_modules`, `.venv` or `venv` are judged by every rule. No rule is added. What git tracks was judged before.
- The CI skill pins the GitHub Action and the GitLab component 2.2.0.

## 1.36.0 (2026-12-30)

- Runs the scanner `spellwarden==2.1.0` (rules version 2026.12.30), up from 2.0.0. Long skills, and repositories whose skills start each other's programs, are scanned faster. SW-A2A-014 no longer reports the joiner that Persian, Arabic, Hindi and other scripts are spelled with. Nothing else a scan reports has changed.
- The CI skill pins the GitHub Action and the GitLab component 2.1.0.

## 1.35.0 (2026-12-30)

- Runs the scanner `spellwarden==2.0.0` (rules version 2026.12.28), up from 1.49.0. New rules report a shell for somebody else, a miner, a service that stays behind, a container with a way out to its host, code that is downloaded and run, and an agent's settings that send the model's traffic elsewhere. Many everyday lines weigh less than before. The report says in words what the scanner thinks of each skill.
- **A scan can fail that passed before.** The scanner's default level is now `recommended`: high or above everywhere, and medium too in skills and instruction files. The skills say so where they explain the exit code. `--fail-on high` is the level of the releases before.
- The CI skill pins the GitHub Action and the GitLab component 2.0.0 and uses the same default.

## 1.34.0 (2026-12-26)

- Runs the scanner `spellwarden==1.49.0` (rules version 2026.12.27), up from 1.48.0. SW-SKL-004 now follows an encoded payload over several lines, through JavaScript, TypeScript, Python and shell, to the line that runs it. The dependency folders inside a skill (`node_modules`, `.venv`, `venv`) are read for such a payload, and the notice `dependency_folder` names them. SW-SKL-001 reports an order to run a command as soon as the skill is installed. A probe says of every `https` server of a configuration that it was probed or why it was not. No rule was added or removed. The CI skill pins the GitHub Action and the GitLab component 1.49.0.

## 1.33.0 (2026-12-25)

- Runs the scanner `spellwarden==1.48.0` (81 rules, rules version 2026.12.26), up from 1.47.0. SW-A2A-007 now also reports an agent card on which every security requirement is empty, because such a card asks its callers for no sign-in. An address with a backslash before its path does not name one host: a probe sends nothing to it, a notice says so, and the registry gate reports such an entry as one it cannot identify. No rule was added or removed. The CI skill pins the GitHub Action and the GitLab component 1.48.0.

## 1.32.0 (2026-12-25)

- Runs the scanner `spellwarden==1.47.0` (81 rules, rules version 2026.12.24), up from 1.46.0. Six rules on calls between agents are new; four of them run only when your repository or your organisation has a delegation policy, one only behind the registry gate, and one only for programs that use the Python package. With `--probe`, judging one MCP server has a time limit, and the result says when the limit was not enough; a server that names a malformed address is now judged, so it can give findings it did not give before. A date that does not exist in a settings file or in a skill's front matter no longer stops a scan with an internal error. The CI skill pins the GitHub Action and the GitLab component 1.47.0.
- The skills no longer say that a passed scan means that no rule found a problem: a scan can pass with findings below the severity that fails it, and the skills now name those.

## 1.31.0 (2026-12-23)

- Runs the scanner `spellwarden==1.46.0` (75 rules, rules version 2026.12.23), up from 1.45.1. Update for its security fixes: a folder with a `.git` of its own can no longer make a scan read another folder in its place, or start a program its settings name, and `git` is never taken from the folder that is read. A scan that passed can now end with exit 2, when it finds a submodule, a repository cloned into yours or a folder it cannot open that may hold content an agent reads; the message says how to go on. With `--probe`, SW-MCP-011 also finds instructions whose words are joined. SW-SKL-012 no longer takes the noun "source" for a read in a few fixed phrases. No rule was added or removed. The CI skill pins the GitHub Action and the GitLab component 1.46.0.

## 1.30.0 (2026-12-23)

- Runs the scanner `spellwarden==1.45.1` (75 rules, rules version 2026.12.20), up from 1.45.0. The files a scan writes can now be read by other users of the machine, under your umask, so the next job of a pipeline can use them; signing in the GitLab component needs it. No rule changed. The CI skill pins the GitHub Action and the GitLab component 1.45.1.

## 1.29.0 (2026-12-23)

- Runs the scanner `spellwarden==1.45.0` (75 rules, rules version 2026.12.20), up from 1.44.0. Update if you scan a folder below the top of a repository: from 0.3.0 to 1.44.0 a committed folder laid out like a git repository could make such a scan read nothing and pass; 1.45.0 reads the files. A scan also names archives it does not open in a notice. No rule changed. The CI skill pins the GitHub Action and the GitLab component 1.45.0.

## 1.28.0 (2026-12-22)

- Runs the scanner `spellwarden==1.44.0` (75 rules, rules version 2026.12.20), up from 1.43.1. The release fills the scanner's embedded attestation key list with Spellwarden's signing key and its standby, which `spellwarden verify` uses and the skills do not; no rule changed and no scan output changed. The CI skill pins the GitHub Action and the GitLab component 1.44.0.

## 1.27.0 (2026-12-21)

- Runs the scanner `spellwarden==1.43.1` (75 rules, rules version 2026.12.20), up from 1.43.0. The patch changes how `spellwarden verify` and `spellwarden hash` treat a directory link a skill's digest covers, which the skills do not use; no rule changed and no scan output changed. The CI skill pins the GitHub Action and the GitLab component 1.43.1.

## 1.26.0 (2026-12-21)

- Runs the scanner `spellwarden==1.43.0` (75 rules, rules version 2026.12.20), up from 1.42.0. The scanner adds `scan --format attestation`, `spellwarden verify` and `hash --write`, which the skills do not use; no rule changed and no existing output changed. The CI skill pins the GitHub Action and the GitLab component 1.43.0.

## 1.25.0 (2026-12-21)

- Runs the scanner `spellwarden==1.42.0` (75 rules, rules version 2026.12.20), up from 1.41.0. The scanner's HTML report gains one paragraph in free mode, which `--no-invite` leaves out; no rule changed. The CI skill pins the GitHub Action and the GitLab component 1.42.0.

## 1.24.0 (2026-12-20)

- Runs the scanner `spellwarden==1.41.0` (75 rules, rules version 2026.12.20), up from 1.40.0. SW-SKL-009 now reads more plain npm spellings: an option between `npm` and `install` (`npm --silent install left-pad`), the same for `yarn add` and `pnpm add`, a name followed by `@` and nothing else, an alias with no version, and a quoted command word. The scanner also adds two policy export targets, `agentcore-policy` (AWS AgentCore Policy) and `cloudflare-egress` (the egress proxy of a Cloudflare container sandbox). No rule is added and no finding of 1.40.0 is lost. The repository's own CI scan uses the Spellwarden action v1.41.0.

## 1.23.0 (2026-12-20)

- Runs the scanner `spellwarden==1.40.0` (75 rules, rules version 2026.12.19, rule set unchanged), up from 1.39.0. SW-SKL-009 now also reports a quoted scoped npm name with no version where a sign, a bracket or another quote stands beside it, such as `npm install "@scope/pkg";` and `sh -c "npm install '@scope/pkg'"`. With `--probe`, the scanner reads a server that streams its answer to the end and says what it could not read, so an open server whose tool list could not be read whole now gives SW-MCP-001 at high. More forms of a bearer token are masked in reports. The repository's own CI scan uses the Spellwarden action v1.40.0.

## 1.22.0 (2026-12-18)

- Runs the scanner `spellwarden==1.39.0`, up from 1.38.0. Scanner 1.38.1 withdrew both changes of 1.38.0: SW-SKL-019 reports a prose line that only names the fetch tool at medium again, with no lowering, and `npm install && npm test` is reported as an unpinned install again. SW-SKL-009 now also reports a scoped npm name given in quotes, such as `npm install "@scope/pkg"`, which the quote had hidden. The repository's own CI scan uses the Spellwarden action v1.39.0.

## 1.21.0 (2026-12-18)

- Runs the scanner `spellwarden==1.38.0`, up from 1.37.0. SW-SKL-019 shows a prose line that only names the fetch tool at low, lowered from medium, and still judges it at medium, so `--fail-on medium` fails on it as before; and 1.38.0 no longer reports `npm install && npm test` as an unpinned install (scanner 1.38.1 reports it again). The repository's own CI scan uses the Spellwarden action v1.38.0.

## 1.20.0 (2026-12-17)

- Runs the scanner `spellwarden==1.37.0` (75 rules, rules version 2026.12.10), up from 1.36.0. One rule is new, SW-ADV-001 (critical): a skill or an MCP server whose exact content a published Spellwarden advisory lists. The scanner compares offline, and the release ships no advisory yet. The hook rules now read a hook's arguments as well as its command, so SW-CFG-005, SW-CFG-006 and SW-CFG-007 can report a remote script run through `args`. The repository's own CI scan uses the Spellwarden action v1.37.0.

## 1.19.0 (2026-12-17)

- Runs the scanner `spellwarden==1.36.0` (74 rules, rules version 2026.12.9, rule set unchanged), up from 1.35.0. The scanner now closes two ways in which a hostile repository could make a scan run a program. The repository's own CI scan uses the Spellwarden action v1.36.0.

## 1.18.0 (2026-12-16)

- Runs the scanner `spellwarden==1.35.0` (74 rules, rules version 2026.12.9, rule set unchanged), up from 1.34.0. No rule is added or removed and no id, title, fix sentence or default severity changes. A scan now also reads Make files (`Makefile`, `*.mk` and the make fences of Markdown), Dockerfile `RUN <<EOF` heredocs, a shell fed its script on standard input, more JavaScript forms over `process.env`, and the command strings of `package.json` scripts and agent hooks, so SW-SKL-039 and SW-SKL-040 can report more at low severity; no finding of either fails a run with the default `--fail-on high`. SW-SKL-002 no longer reports a zero-width space that escapes a fence inside a blockquote, and a Python file with the `undefined` coding line is unreadable instead of crashing the scan on Python 3.14. The repository's own CI scan uses the Spellwarden action v1.35.0.

## 1.17.0 (2026-12-15)

- Runs the scanner `spellwarden==1.34.0` (74 rules, rules version 2026.12.8), up from 1.33.0. Two skill rules are added at low severity: SW-SKL-039 (prints or writes every environment variable) and SW-SKL-040 (changes where packages install from, or turns off their integrity checks); no finding of either fails a run with the default `--fail-on high`. Shell, Python, JavaScript and TypeScript are now read through syntax trees, and SW-SKL-002 judges a hidden character by what it can do: a joiner or zero-width space a script needs is no finding, and a stray one is medium. A new setting `package_sources` (`--package-source`) accepts package hosts; scanners up to 1.33.x end with exit 2 on that key. The repository's own CI scan uses the Spellwarden action v1.34.0.

## 1.16.0 (2026-12-12)

- Runs the scanner `spellwarden==1.33.0` (72 rules, rules version 2026.12.7), up from 1.32.0. Two skill rules are added: SW-SKL-041 (Python bytecode that can run instead of, or without, the shipped source) and SW-SKL-042 (a disguised or hidden archive, or a document carrying a script). A scan now also reads the compiled Python files of each skill, the members of documents and disguised archives, and document text, and reads text that 1.32.0 skipped as binary, so a scan of a repository holding them takes longer. With the default `--fail-on high`, a finding of medium severity alone does not fail the run. The repository's own CI scan uses the Spellwarden action v1.33.0.

## 1.15.0 (2026-12-07)

- Runs the scanner `spellwarden==1.32.0` (70 rules, rules version 2026.12.6, rule set unchanged), up from 1.31.1. The scanner now ships a list of reviewed lines: list 1 holds two exact lines of SW-SKL-001 in two default Claude skills (RL-0001 and RL-0002), and a report accepts their findings by default and marks them as reviewed. `--no-reviewed`, `SPELLWARDEN_REVIEWED=false` or `reviewed: false` in `.spellwarden/config.yml` counts them again, and `baseline add --all` skips them and says how many. A repository without those lines gets the same report as with 1.31.1. The repository's own CI scan uses the Spellwarden action v1.32.0.

## 1.14.0 (2026-12-05)

- Runs the scanner `spellwarden==1.31.1` (70 rules, rules version 2026.12.5, both unchanged), up from 1.31.0. Without `--osv` or `--osv-db` a scan gives the same report as with 1.31.0. With either option, the manifests and lock files of ecosystems the dependency lookup does not cover (Go, Rust, Ruby, PHP, Java and Kotlin, .NET, Swift, Dart, Elixir and Erlang, Deno, Conda and Pixi) now each give an `osv_not_looked_up` notice and the lookup is reported incomplete, instead of passing in silence. The repository's own CI scan uses the Spellwarden action v1.31.1.

## 1.13.0 (2026-12-04)

- The plugin also comes in the portable Agent Plugins 1.0.0 format, in `plugins/spellwarden-portable`: a `plugin.json` manifest, the same five skills byte for byte, the icon and a `SECURITY.md`, for clients that read that format. The manifest also carries the display name, short description and icon that awesome-codex-plugins reads from `extensions.com.openai.interface`. `tools/check.py` checks its manifest against the 1.0.0 schema's fields and keeps its skills identical to `skills/`. Still runs the scanner `spellwarden==1.31.0`.

## 1.12.0 (2026-12-04)

- Runs the scanner `spellwarden==1.31.0` (70 rules, rules version 2026.12.5), up from 1.30.1. A scan also reads the MCP servers that LangChain, LangGraph and OpenAI Agents SDK code declares; a repository without such code gets the same report as with 1.30.1. With `--osv` or `--osv-db` a scan also reports known vulnerabilities and malicious packages among the npm and PyPI packages a repository pins or a server launches (two new rules, `SW-DEP-001` and `SW-DEP-002`); without either option it makes no network call and reports nothing of them. A policy pack also exports to agentgateway, and `spellwarden guard`, set as a stdio MCP server's command, withholds every tool definition the lock file does not approve. The repository's own CI scan uses the Spellwarden action v1.31.0.

## 1.11.0 (2026-12-04)

- Runs the scanner `spellwarden==1.30.1` (68 rules, rules version 2026.12.4), up from 1.30.0. CI and connected mode now identify a skill with a linked folder the way the hosted registry does, instead of calling it unhashable. The text, Markdown and HTML reports end with a link for reporting a false alarm or a miss. The skill rules catch more forms: a decode-and-run in an untagged or indented code block, PowerShell's `iex $(irm <url>)` and its hook forms, `codex features enable codex_hooks`, and Unicode tag characters in MCP tool descriptions and agent cards. An instruction file that is a link to another link is now an error that leaves the scan incomplete (exit 2) unless `--follow-links` reads the chain. The repository's own CI scan uses the Spellwarden action v1.30.1.

## 1.10.0 (2026-12-03)

- Runs the scanner `spellwarden==1.30.0` (68 rules, rules version 2026.12.3), up from 1.29.1. Skill repositories get fewer false findings where a structural fact shows nothing is sent or read, and the skill rules now catch `irm <url> | iex`, a decode-and-run written as inline code, injection text in Unicode tag characters and writes that turn on Codex hooks. A linked folder above an instruction folder (such as `.claude -> x`) is now an error that leaves the scan incomplete (exit 2) unless `--follow-links` is given or the link is excluded. The repository's own CI scan uses the Spellwarden action v1.30.0.

## 1.9.0 (2026-12-02)

- Runs the scanner `spellwarden==1.29.1` (68 rules, rules version 2026.12.2), up from 1.29.0. A finding lowered by a negation or a teaching context is still shown as low but fails `--fail-on` at its original severity, a negation lowers only the phrase it governs, and more symbolic-link cases are refused. The repository's own CI scan uses the Spellwarden action v1.29.1.

## 1.8.0 (2026-12-02)

- Runs the scanner `spellwarden==1.29.0` (68 rules, rules version 2026.12.1), up from 1.28.0. The skill rules give fewer false findings: a structural fact such as a placeholder value or an `rm -rf` of a regenerable directory drops a finding, and a marker an author writes, such as a negation or a heading about attacks, only lowers a finding in a Markdown file to low and never drops one. Nothing in a script is lowered. The repository's own CI scan uses the Spellwarden action v1.29.0.

## 1.7.0 (2026-12-01)

- Four new skills beside `scan-before-install`: `triage-findings` judges each finding in its context and says whether it is real, `check-content-update` reviews what changed before an update and re-pins only with your agreement, `check-before-publish` checks your own skill, plugin or MCP configuration before a commit or a release, and `add-scan-to-ci` writes a GitHub Actions workflow or a GitLab CI include pinned to an exact release. Gemini CLI adds `/spellwarden:triage`, `/spellwarden:check-update`, `/spellwarden:check-publish` and `/spellwarden:add-ci`. `tools/check.py` now checks every skill and every scanner, Action, component and pre-commit pin, and has its own tests. Still runs the scanner `spellwarden==1.28.0`.

## 1.6.0 (2026-11-28)

- Runs the scanner `spellwarden==1.28.0`, up from 1.27.0. An executable Markdown file whose first line starts with `#!` is now read as a script, and the command's reports group findings in tests and fixtures. The repository's own CI scan uses the Spellwarden action v1.28.0.

## 1.5.0 (2026-11-27)

- Runs the scanner `spellwarden==1.27.0` (68 rules), up from 1.26.0. SW-SKL-010 now reports binary content only: a readable script committed as executable is no longer called a bundled binary, and is read by the script rules instead. The repository's own CI scan uses the Spellwarden action v1.27.0.

## 1.4.0 (2026-11-27)

- Runs the scanner `spellwarden==1.26.0` (68 rules, the same as 1.25.0), up from 1.25.0. The scan's findings are unchanged; 1.26.0 adds links to the rule pages in its Markdown report, which the skill does not use. The repository's own CI scan uses the Spellwarden action v1.26.0.

## 1.3.0 (2026-11-27)

- Cursor: a Cursor plugin, `spellwarden` (`plugins/spellwarden-cursor`, listed in `.cursor-plugin/marketplace.json`), with the same `scan-before-install` skill. Still runs the scanner `spellwarden==1.25.0`.

## 1.2.0 (2026-11-27)

- Runs the scanner `spellwarden==1.25.0` (68 rules), up from 1.24.0. The repository's own CI scan uses the Spellwarden action v1.25.0.

## 1.1.1 (2026-11-27)

- The optional hook plugin is renamed `spellwarden-install-guard` (`plugins/spellwarden-install-guard`), so it isn't confused with the policy hook `spellwarden_guard.py` from the Spellwarden docs. Install `spellwarden-install-guard@spellwarden`. Still runs the scanner `spellwarden==1.24.0`.

## 1.1.0 (2026-11-27)

- Claude Code: the marketplace now holds two plugins. `spellwarden` (`plugins/spellwarden`) is the scanner skill alone, the version submitted to the Claude plugin directory, which accepts no hooks from organisations it hasn't verified. The confirmation hook moves to the optional `spellwarden-guard` plugin (`plugins/spellwarden-guard`), and its command now names its interpreter (`sh`). Install `spellwarden-guard@spellwarden` to keep the hook. Still runs the scanner `spellwarden==1.24.0`.
- Gemini CLI: no change beyond the version.

## 1.0.1 (2026-11-27)

- The skill makes its temporary directory with the name prefix `spellwarden-scan-`, and the Claude Code hook no longer asks when the skill writes its scan copy of an MCP server entry (`.mcp.json`) there. Still runs the scanner `spellwarden==1.24.0`.
- The README says what the hook reads: the tool call, from which it runs nothing.

## 1.0.0 (2026-11-26)

- First release: the `scan-before-install` skill for Claude Code and Gemini CLI, the Gemini CLI commands `/spellwarden:scan` and `/spellwarden:workstation`, and the Claude Code confirmation hook for installs Claude starts. Runs the scanner `spellwarden==1.24.0`.
