"""Tests for tools/check.py. Each case builds a small fixture tree, breaks one thing in it and expects check() to report it.

Run: python3 tools/test_check.py (Python 3.11 or newer, standard library only).
The fixture uses its own versions and pins (5.4.3, 9.8.7), never the repository's, so a pin bump does not touch this file.
"""
import importlib.util
import json
import pathlib
import shutil
import sys
import tempfile

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
VERSION = "5.4.3"
PIN = "9.8.7"
ACTION = "0123456789abcdef0123456789abcdef01234567"
CHECKOUT = "fedcba9876543210fedcba9876543210fedcba98"
COPIES = ("skills", "plugins/spellwarden/skills", "plugins/spellwarden-cursor/skills", "plugins/spellwarden-portable/skills")
PORTABLE_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
PLUGIN_DESCRIPTION = "Scans fixture content before you install it."

DESCRIPTIONS = {
    "scan-before-install": 'Use when the user is about to install a package, with requests such as "scan this package first". '
                           "Not for judging reported results (use judge-results) or pipelines (use wire-pipelines).",
    "judge-results": 'Use when the user asks whether reported findings are real, with requests such as "are these real". '
                     "Not for a first look (use scan-before-install).",
    "wire-pipelines": 'Use when the user wants continuous integration, with requests such as "add it to CI". '
                      "Not for one-off checks on this machine (use scan-before-install or judge-results).",
}
BODIES = {
    "scan-before-install": f"The scanner is pinned to version {PIN}.\n",
    "judge-results": f"Judge each result in its context. The scanner is pinned to version {PIN}.\n",
    "wire-pipelines": (
        "```yaml\n"
        f"      - uses: actions/checkout@{CHECKOUT}  # v7.0.1\n"
        f"      - uses: spellwarden-ai/scan@{ACTION}  # v{PIN}\n"
        f"  - component: gitlab.com/spellwarden-ai/scan/scan@{PIN}\n"
        f"    rev: v{PIN}\n"
        "```\n"
    ),
}
COMMANDS = {"scan": "scan-before-install", "judge": "judge-results", "wire": "wire-pipelines"}


def skill_text(name):
    return (
        f"---\nname: {name}\ndescription: {DESCRIPTIONS[name]}\nlicense: Apache-2.0\nmetadata:\n"
        f"  version: {VERSION}\n  author: Spellwarden\n  scanner: spellwarden=={PIN}\n---\n\n"
        f"# {name}\n\nRun `uvx spellwarden=={PIN} scan <target>`.\n\n{BODIES[name]}"
    )


def write(root, rel, text):
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_json(root, rel, value):
    write(root, rel, json.dumps(value, indent=2) + "\n")


def write_fixture(root):
    """A small tree that passes every check: three skills, three commands, the manifests and the pin files."""
    for name in DESCRIPTIONS:
        for copy in COPIES:
            write(root, f"{copy}/{name}/SKILL.md", skill_text(name))
    plugin = {"name": "spellwarden", "version": VERSION, "description": PLUGIN_DESCRIPTION,
              "repository": "https://example.org/fixture"}
    write_json(root, "plugins/spellwarden/.claude-plugin/plugin.json", plugin)
    write_json(root, "plugins/spellwarden-cursor/.cursor-plugin/plugin.json", plugin)
    write_json(root, "plugins/spellwarden-portable/plugin.json", {
        "$schema": PORTABLE_SCHEMA, "name": "spellwarden", "version": VERSION, "description": PLUGIN_DESCRIPTION,
        "author": {"name": "Spellwarden"}, "license": "Apache-2.0", "keywords": ["security"],
        "repository": "https://example.org/fixture",
        "extensions": {"com.openai": {"interface": {
            "displayName": "Fixture", "shortDescription": "Scans fixtures.", "composerIcon": "./assets/icon.png"}}}})
    write(root, "plugins/spellwarden-portable/SECURITY.md", "Report privately.\n")
    (root / "plugins/spellwarden-portable/assets").mkdir(parents=True)
    (root / "plugins/spellwarden-portable/assets/icon.png").write_bytes(b"\x89PNG fixture")
    write(root, "plugins/spellwarden-portable/LICENSE", "Apache-2.0\n")
    write(root, "plugins/spellwarden-portable/README.md", f"Runs `uvx spellwarden=={PIN}`.\n")
    write_json(root, "plugins/spellwarden-install-guard/.claude-plugin/plugin.json",
               {"name": "spellwarden-install-guard", "version": VERSION})
    write_json(root, "plugins/spellwarden-install-guard/hooks/hooks.json", {"hooks": {}})
    write(root, "plugins/spellwarden/LICENSE", "Apache-2.0\n")
    (root / "plugins/spellwarden/assets").mkdir(parents=True)
    (root / "plugins/spellwarden/assets/icon.png").write_bytes(b"\x89PNG fixture")
    for rel in ("README.md", "plugins/spellwarden/README.md", "plugins/spellwarden-cursor/README.md"):
        write(root, rel, f"Runs `uvx spellwarden=={PIN}`.\n")
    write(root, "plugins/spellwarden-install-guard/README.md", "The guard.\n")
    write_json(root, "gemini-extension.json", {
        "name": "spellwarden", "version": VERSION,
        "description": "Adds " + ", ".join(f"/spellwarden:{stem}" for stem in COMMANDS) + "."})
    write_json(root, ".claude-plugin/marketplace.json", {"name": "spellwarden", "plugins": [
        {"name": "spellwarden", "source": "./plugins/spellwarden", "description": PLUGIN_DESCRIPTION},
        {"name": "spellwarden-install-guard", "source": "./plugins/spellwarden-install-guard", "description": "Guard."}]})
    write_json(root, ".cursor-plugin/marketplace.json", {"name": "spellwarden", "plugins": [
        {"name": "spellwarden", "source": "plugins/spellwarden-cursor", "description": PLUGIN_DESCRIPTION}]})
    write(root, "CHANGELOG.md", f"# Changelog\n\n## {VERSION} (2026-12-01)\n\n- Runs `spellwarden=={PIN}`.\n")
    write(root, "tools/test_hook.sh", f"check none \"$(b 'uvx spellwarden=={PIN} scan')\"\n")
    write(root, ".github/workflows/check.yml",
          f"      - uses: actions/checkout@{CHECKOUT}  # v7.0.1\n      - uses: spellwarden-ai/scan@{ACTION}  # v{PIN}\n")
    for stem, skill in COMMANDS.items():
        write(root, f"commands/spellwarden/{stem}.toml",
              f'description = "Fixture command"\nprompt = """\nUse the {skill} skill to do it: {{{{args}}}}\n"""\n')


def edit(root, rel, old, new):
    """Replace old with new in root/rel. old must be there, so a case that edits nothing fails loudly."""
    text = (root / rel).read_text(encoding="utf-8")
    if old not in text:
        raise AssertionError(f"fixture {rel} does not hold {old!r}")
    (root / rel).write_text(text.replace(old, new), encoding="utf-8")


def edit_skill(root, name, old, new, copies=COPIES):
    for copy in copies:
        edit(root, f"{copy}/{name}/SKILL.md", old, new)


def append(root, rel, text):
    with (root / rel).open("a", encoding="utf-8") as handle:
        handle.write(text)


def edit_json(root, rel, change):
    value = json.loads((root / rel).read_text(encoding="utf-8"))
    change(value)
    write_json(root, rel, value)


def set_description(root, name, description):
    edit_skill(root, name, f"description: {DESCRIPTIONS[name]}\n", f"description: {description}\n")


def pad_skill(root, name, lines):
    for copy in COPIES:
        append(root, f"{copy}/{name}/SKILL.md", "line\n" * lines)


OTHER = "1111111111111111111111111111111111111111"
CASES = [
    ("clean copy", lambda root: None, None),
    ("older changelog entry",
     lambda root: append(root, "CHANGELOG.md", "\n## 0.0.1 (2026-01-01)\n\n- Runs `spellwarden==1.0.0`.\n"), None),
    ("plugin copy differs",
     lambda root: edit(root, "plugins/spellwarden/skills/judge-results/SKILL.md", "Judge each", "Judge every"),
     "plugins/spellwarden/skills/judge-results/SKILL.md differs"),
    ("cursor copy differs",
     lambda root: edit(root, "plugins/spellwarden-cursor/skills/judge-results/SKILL.md", "Judge each", "Judge every"),
     "plugins/spellwarden-cursor/skills/judge-results/SKILL.md differs"),
    ("skill missing from a plugin",
     lambda root: shutil.rmtree(root / "plugins/spellwarden-cursor/skills/wire-pipelines"), "wire-pipelines"),
    ("extra skill in a plugin",
     lambda root: write(root, "plugins/spellwarden/skills/extra/SKILL.md", skill_text("judge-results")), "extra"),
    ("extra file in a skill", lambda root: write(root, "skills/judge-results/notes.md", "notes\n"), "notes.md"),
    ("extra file in the directory folder",
     lambda root: write(root, "plugins/spellwarden/hooks/hooks.json", "{}\n"), "hooks/hooks.json"),
    ("forbidden manifest key",
     lambda root: edit_json(root, "plugins/spellwarden/.claude-plugin/plugin.json", lambda v: v.update(hooks={})),
     "`hooks`"),
    ("skill version",
     lambda root: edit_skill(root, "judge-results", f"  version: {VERSION}", "  version: 5.4.2"),
     "skills/judge-results/SKILL.md metadata.version"),
    ("changelog version", lambda root: edit(root, "CHANGELOG.md", f"## {VERSION} (", "## 9.9.9 ("), "CHANGELOG"),
    ("scanner field disagrees",
     lambda root: edit_skill(root, "judge-results", f"  scanner: spellwarden=={PIN}", "  scanner: spellwarden==9.8.6"),
     "disagree on metadata.scanner"),
    ("PyPI pin in a README",
     lambda root: append(root, "plugins/spellwarden-cursor/README.md", "Or `spellwarden==9.8.6`.\n"),
     "plugins/spellwarden-cursor/README.md pins spellwarden==9.8.6"),
    ("PyPI pin in the hook test",
     lambda root: edit(root, "tools/test_hook.sh", f"spellwarden=={PIN}", "spellwarden==9.8.6"),
     "tools/test_hook.sh pins spellwarden==9.8.6"),
    ("PyPI pin in newest entry",
     lambda root: edit(root, "CHANGELOG.md", f"Runs `spellwarden=={PIN}`", "Runs `spellwarden==9.8.6`"),
     "CHANGELOG.md newest entry"),
    ("Action tag",
     lambda root: edit_skill(root, "wire-pipelines", f"{ACTION}  # v{PIN}", f"{ACTION}  # v9.8.6"),
     "Spellwarden action at v9.8.6"),
    ("Action commit",
     lambda root: edit_skill(root, "wire-pipelines", f"scan@{ACTION}", f"scan@{OTHER}"),
     "Spellwarden action is pinned to more than one commit"),
    ("Action unpinned",
     lambda root: edit_skill(root, "wire-pipelines", "```\n", "```\nuses: spellwarden-ai/scan@v1\n"),
     "spellwarden-ai/scan without a 40-character commit"),
    ("GitLab component",
     lambda root: edit_skill(root, "wire-pipelines", f"scan/scan@{PIN}", "scan/scan@9.8.6"),
     "GitLab component at 9.8.6"),
    ("pre-commit rev", lambda root: edit_skill(root, "wire-pipelines", f"rev: v{PIN}", "rev: v9.8.6"), "rev: v9.8.6"),
    ("checkout commit",
     lambda root: edit_skill(root, "wire-pipelines", f"checkout@{CHECKOUT}", f"checkout@{OTHER}"),
     "actions/checkout is pinned to more than one"),
    ("no Not-for clause", lambda root: edit_skill(root, "judge-results", "Not for a first", "Never for a first"),
     "'Not for'"),
    ("overlapping descriptions",
     lambda root: set_description(root, "judge-results", DESCRIPTIONS["wire-pipelines"]),
     "the descriptions of judge-results and wire-pipelines overlap"),
    ("description with colon",
     lambda root: edit_skill(root, "judge-results", "with requests such as", "with requests: such as"), "': '"),
    ("name differs from folder",
     lambda root: edit_skill(root, "judge-results", "name: judge-results", "name: judge-result"),
     "name is judge-result"),
    ("over 160 lines", lambda root: pad_skill(root, "judge-results", 161), "more than 160"),
    ("runner missing",
     lambda root: edit_skill(root, "judge-results", f"Run `uvx spellwarden=={PIN} scan <target>`.", "Run the scanner."),
     "skills/judge-results/SKILL.md body does not run uvx"),
    ("pinned-version sentence",
     lambda root: edit_skill(root, "scan-before-install", f"pinned to version {PIN}", "pinned to version 9.8.6"),
     f"does not name version {PIN}"),
    ("pinned-version sentence in another skill",
     lambda root: edit_skill(root, "judge-results", f"pinned to version {PIN}", "pinned to version 9.8.6"),
     "skills/judge-results/SKILL.md says pinned to version 9.8.6"),
    ("PyPI pin in a skill body",
     lambda root: edit_skill(root, "judge-results", "Judge each", "Run `spellwarden==9.8.6`. Judge each"),
     "skills/judge-results/SKILL.md pins spellwarden==9.8.6"),
    ("no use-when clause",
     lambda root: edit_skill(root, "judge-results", "Use when the user asks", "Use before asking"), "use-when"),
    ("no quoted phrase",
     lambda root: edit_skill(root, "judge-results", '"are these real"', "are these real"), "double quotes"),
    ("unknown skill in a use clause",
     lambda root: edit_skill(root, "judge-results", "(use scan-before-install)", "(use no-such-skill)"),
     "no-such-skill"),
    ("description too long",
     lambda root: set_description(root, "judge-results",
                                  DESCRIPTIONS["judge-results"].ljust(1025, "x")), "1025 characters"),
    ("licence field",
     lambda root: edit_skill(root, "judge-results", "license: Apache-2.0", "license: MIT"), "license is MIT"),
    ("cursor marketplace description",
     lambda root: edit_json(root, ".cursor-plugin/marketplace.json",
                            lambda v: v["plugins"][0].update(description="Changed.")),
     ".cursor-plugin/marketplace.json"),
    ("command names no skill",
     lambda root: edit(root, "commands/spellwarden/judge.toml", "Use the judge-results skill",
                       "Use the missing-skill skill"), "missing-skill"),
    ("skill without command", lambda root: (root / "commands/spellwarden/wire.toml").unlink(),
     "names the skill wire-pipelines"),
    ("gemini description",
     lambda root: edit(root, "gemini-extension.json", "/spellwarden:judge, ", ""), "/spellwarden:judge"),
    ("marketplace description",
     lambda root: edit_json(root, ".claude-plugin/marketplace.json",
                            lambda v: v["plugins"][0].update(description="Changed.")),
     ".claude-plugin/marketplace.json"),
    ("bad JSON",
     lambda root: write(root, "gemini-extension.json", (root / "gemini-extension.json").read_text()[:20]),
     "gemini-extension.json is not valid JSON"),
    # Beyond the spec's list: each case below keeps one more check of check.py from being dropped unnoticed.
    ("extra file in a skill copy",
     lambda root: write(root, "plugins/spellwarden-cursor/skills/judge-results/notes.md", "notes\n"),
     "plugins/spellwarden-cursor/skills/judge-results holds"),
    ("stray file in the Cursor skills folder",
     lambda root: write(root, "plugins/spellwarden-cursor/skills/notes.md", "notes\n"),
     "plugins/spellwarden-cursor/skills/notes.md is a file"),
    ("extra skill in the Cursor plugin",
     lambda root: write(root, "plugins/spellwarden-cursor/skills/extra/SKILL.md", skill_text("judge-results")),
     "holds skills that skills/ lacks"),
    ("scan-before-install missing",
     lambda root: [shutil.rmtree(root / copy / "scan-before-install") for copy in COPIES],
     "skills/scan-before-install is missing"),
    ("no other skill named",
     lambda root: edit_skill(root, "judge-results", "Not for a first look (use scan-before-install).",
                             "Not for a first look."), "names no other skill"),
    ("front matter order",
     lambda root: edit_skill(root, "judge-results", "license: Apache-2.0\nmetadata:", "metadata:\nlicense: Apache-2.0"),
     "front matter is not"),
    ("author field",
     lambda root: edit_skill(root, "judge-results", "  author: Spellwarden", "  author: Someone"),
     "metadata.author is Someone"),
    ("newest entry without the pin",
     lambda root: edit(root, "CHANGELOG.md", f"- Runs `spellwarden=={PIN}`.", "- No scanner change."),
     f"newest entry does not name spellwarden=={PIN}"),
    ("READMEs without the pin",
     lambda root: [write(root, rel, "No pin.\n") for rel in
                   ("README.md", "plugins/spellwarden/README.md", "plugins/spellwarden-cursor/README.md")],
     "the three README files"),
    ("checkout unpinned",
     lambda root: edit_skill(root, "wire-pipelines", "```\n", "```\nuses: actions/checkout@v7\n"),
     "actions/checkout without a 40-character commit"),
    ("marketplace source",
     lambda root: edit_json(root, ".claude-plugin/marketplace.json",
                            lambda v: v["plugins"][0].update(source="./plugins/other")),
     "names or sources differ"),
    ("root plugin", lambda root: write(root, ".claude-plugin/plugin.json", "{}\n"), "the root must hold no"),
    ("missing hooks.json", lambda root: (root / "plugins/spellwarden-install-guard/hooks/hooks.json").unlink(),
     "plugins/spellwarden-install-guard/hooks/hooks.json cannot be read"),
    ("bad TOML", lambda root: write(root, "commands/spellwarden/judge.toml", "prompt = \"\"\"\n"),
     "commands/spellwarden/judge.toml cannot be read as TOML"),
    ("command without prompt",
     lambda root: write(root, "commands/spellwarden/judge.toml", 'description = "Only this"\n'),
     "needs a description and a prompt"),
    ("command prompt names no skill",
     lambda root: edit(root, "commands/spellwarden/judge.toml", "Use the judge-results skill", "Judge the results"),
     "prompt does not say"),
    ("scanner field malformed",
     lambda root: edit_skill(root, "judge-results", f"  scanner: spellwarden=={PIN}", "  scanner: spellwarden"),
     "metadata.scanner is spellwarden, not"),
    ("portable copy differs",
     lambda root: edit(root, "plugins/spellwarden-portable/skills/judge-results/SKILL.md", "Judge each", "Judge every"),
     "plugins/spellwarden-portable/skills/judge-results/SKILL.md differs"),
    ("portable version",
     lambda root: edit_json(root, "plugins/spellwarden-portable/plugin.json", lambda v: v.update(version="0.0.1")),
     "Agent Plugins plugin.json version is 0.0.1"),
    ("portable schema",
     lambda root: edit_json(root, "plugins/spellwarden-portable/plugin.json", lambda v: v.pop("$schema")),
     "$schema is None"),
    ("portable field the schema refuses",
     lambda root: edit_json(root, "plugins/spellwarden-portable/plugin.json", lambda v: v.update(icon="./icon.png")),
     "fields the 1.0.0 schema refuses: ['icon']"),
    ("portable name pattern",
     lambda root: edit_json(root, "plugins/spellwarden-portable/plugin.json", lambda v: v.update(name="Spell--warden")),
     "does not match the 1.0.0 schema's name pattern"),
    ("portable author field",
     lambda root: edit_json(root, "plugins/spellwarden-portable/plugin.json",
                            lambda v: v.update(author={"name": "Spellwarden", "role": "x"})),
     "author must be an object"),
    ("portable description",
     lambda root: edit_json(root, "plugins/spellwarden-portable/plugin.json", lambda v: v.update(description="Other.")),
     "description differs from the Claude plugin.json"),
    ("portable extra file",
     lambda root: write(root, "plugins/spellwarden-portable/hooks.json", "{}\n"),
     "plugins/spellwarden-portable holds ['hooks.json']"),
    ("portable README pin",
     lambda root: append(root, "plugins/spellwarden-portable/README.md", "Or `spellwarden==9.8.6`.\n"),
     "plugins/spellwarden-portable/README.md pins spellwarden==9.8.6"),
    ("portable field not a string",
     lambda root: edit_json(root, "plugins/spellwarden-portable/plugin.json", lambda v: v.update(homepage=7)),
     "homepage is not a string"),
    ("portable keywords",
     lambda root: edit_json(root, "plugins/spellwarden-portable/plugin.json", lambda v: v.update(keywords="security")),
     "keywords must be a list of strings"),
    ("portable extensions shape",
     lambda root: edit_json(root, "plugins/spellwarden-portable/plugin.json", lambda v: v.update(extensions={"x": 1})),
     "extensions must map namespaces to objects"),
    ("portable license",
     lambda root: edit_json(root, "plugins/spellwarden-portable/plugin.json", lambda v: v.update(license="MIT")),
     "license is MIT, not Apache-2.0"),
    ("portable name differs",
     lambda root: edit_json(root, "plugins/spellwarden-portable/plugin.json", lambda v: v.update(name="other")),
     "name is other, the Claude plugin's is spellwarden"),
    ("portable repository",
     lambda root: edit_json(root, "plugins/spellwarden-portable/plugin.json", lambda v: v.update(repository="x")),
     "repository is x, the Claude plugin's is"),
    ("portable codex interface",
     lambda root: edit_json(root, "plugins/spellwarden-portable/plugin.json",
                            lambda v: v["extensions"]["com.openai"]["interface"].pop("shortDescription")),
     "interface.shortDescription is missing"),
    ("portable icon file",
     lambda root: (root / "plugins/spellwarden-portable/assets/icon.png").unlink(),
     "composerIcon ./assets/icon.png is not a file"),
    ("portable icon path",
     lambda root: edit_json(root, "plugins/spellwarden-portable/plugin.json",
                            lambda v: v["extensions"]["com.openai"]["interface"].update(composerIcon="../x/icon.png")),
     "composerIcon is ../x/icon.png, not ./assets/icon.png"),
    ("cursor marketplace source",
     lambda root: edit_json(root, ".cursor-plugin/marketplace.json",
                            lambda v: v["plugins"][0].update(source="plugins/spellwarden")),
     "Cursor plugin name or .cursor-plugin/marketplace.json source differs"),
]


def load_check():
    """check() from tools/check.py, loaded by path; None when the module has no check() or exits on import."""
    spec = importlib.util.spec_from_file_location("check_under_test", HERE / "check.py")
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except (SystemExit, Exception):  # today's script runs and exits on import; that is a failure, not a crash
        return None
    return getattr(module, "check", None)


def run(check, change, expect):
    """None when the case behaves, else the reason it does not."""
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp)
        write_fixture(root)
        change(root)
        try:
            problems = check(root)
        except Exception as error:  # a traceback is itself a failure (spec section 6)
            return f"check raised {error!r}"
    if expect is None:
        return f"expected no problem, got {problems}" if problems else None
    if any(expect in problem for problem in problems):
        return None
    return f"expected a problem containing {expect!r}, got {problems}"


def main():
    check = load_check()
    if check is None:
        print("FAIL tools/check.py must define check(root) and must not exit when it is imported")
        return 1
    failures = 0
    for label, change, expect in CASES:
        reason = run(check, change, expect)
        if reason:
            failures += 1
            print(f"FAIL {label}: {reason}")
    print("check tests passed" if not failures else f"{failures} of {len(CASES)} check test(s) failed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
