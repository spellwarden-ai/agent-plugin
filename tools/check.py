"""Checks that the plugin's skills, versions and pins agree everywhere.

Run: python3 tools/check.py (Python 3.11 or newer, standard library only).
Its tests: python3 tools/test_check.py.
"""
import json
import pathlib
import re
import sys
import tomllib

# Copied from spellwarden_scan/lint.py of scanner 1.28.0 (Apache-2.0), so that this check reads a description the way
# the scan's description lint does: USE_WHEN for SW-LINT-002, the word set and STOP_WORDS for SW-LINT-004.
USE_WHEN = re.compile(r"\b(?:use when|use this when|when the user|triggers on)\b", re.IGNORECASE)
WORD = re.compile(r"[a-z0-9]+")
STOP_WORDS = frozenset((
    "a", "an", "and", "any", "are", "as", "at", "be", "by", "can", "do", "does", "for", "from", "has", "have", "how", "i",
    "if", "in", "into", "is", "it", "its", "may", "me", "my", "not", "of", "on", "or", "our", "should", "so", "such", "than",
    "that", "the", "their", "them", "then", "there", "these", "they", "this", "those", "to", "triggers", "use", "used",
    "user", "uses", "using", "via", "was", "we", "what", "when", "where", "which", "while", "who", "will", "with", "you",
    "your", "skill", "skills",
))
# The scanner notes an overlap at 0.6. The lower bound here is a deliberate margin.
OVERLAP_LIMIT = 0.5
MAX_LINES = 160

FRONT_MATTER = re.compile(
    r"\A---\n"
    r"name: (?P<name>.*)\n"
    r"description: (?P<description>.*)\n"
    r"license: (?P<license>.*)\n"
    r"metadata:\n"
    r"  version: (?P<version>\S+)\n"
    r"  author: (?P<author>.*)\n"
    r"  scanner: (?P<scanner>.*)\n"
    r"---\n"
)
SCANNER = re.compile(r"spellwarden==(\d+\.\d+\.\d+)")
ACTION = re.compile(r"spellwarden-ai/scan@([0-9a-f]{40})  # v(\d+\.\d+\.\d+)")
COMPONENT = re.compile(r"gitlab\.com/spellwarden-ai/scan/scan@(\S+)")
PINNED_SENTENCE = re.compile(r"pinned to version (\d+\.\d+\.\d+)")
REV = re.compile(r"^\s*rev: (\S+)\s*$", re.M)
CHECKOUT = re.compile(r"actions/checkout@([0-9a-f]{40})  # (v\S+)")
USE_CLAUSE = re.compile(r"\(use ([^)]*)\)")
COMMAND_SKILL = re.compile(r"Use the ([a-z0-9-]+) skill")

# The Claude directory takes the skill plugin as plugins/spellwarden. It accepts no hooks, scripts or `network` field
# from an organisation that isn't Verified, so the skill plugin holds only Markdown, its manifest, its icon and the
# license. Gemini CLI reads skills/ at the root; Cursor reads plugins/spellwarden-cursor.
# Clients that read Agent Plugins 1.0.0 (github/awesome-copilot's external plugins, awesome-codex-plugins) take plugins/spellwarden-portable:
# plugin.json at the folder's root, skills/ beside it. Kept out of plugins/spellwarden so the Claude directory folder keeps its list.
DIRECTORY = "plugins/spellwarden"
DIRECTORY_FILES = {".claude-plugin/plugin.json", "README.md", "LICENSE", "assets/icon.png"}
FORBIDDEN_FIELDS = ("hooks", "network", "mcpServers", "commands", "agents", "lspServers", "monitors")
COPIES = ("plugins/spellwarden/skills", "plugins/spellwarden-cursor/skills", "plugins/spellwarden-portable/skills")
PORTABLE = "plugins/spellwarden-portable"
PORTABLE_FILES = {"plugin.json", "README.md", "LICENSE", "SECURITY.md", "assets/icon.png"}
# awesome-codex-plugins reads a portable manifest's display data only from extensions["com.openai"].interface.
PORTABLE_INTERFACE = ("displayName", "shortDescription", "composerIcon")
# The fields of https://agent-plugins.org/schemas/1.0.0/plugin.schema.json (additionalProperties false at both levels).
PORTABLE_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
PORTABLE_FIELDS = {"$schema", "name", "version", "description", "author", "homepage", "repository", "license", "keywords",
                   "extensions"}
PORTABLE_AUTHOR_FIELDS = {"name", "email", "url"}
PORTABLE_NAME = re.compile(r"(?!.*(?:--|\.\.))[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?")


def read_text(root, rel, problems):
    """The text of root/rel, or None after adding a problem that names rel."""
    try:
        return (root / rel).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        problems.append(f"{rel} cannot be read ({error.__class__.__name__})")
        return None


def read_json(root, rel, problems):
    """The JSON object in root/rel, or {} after adding a problem that names rel."""
    text = read_text(root, rel, problems)
    if text is None:
        return {}
    try:
        value = json.loads(text)
    except json.JSONDecodeError as error:
        problems.append(f"{rel} is not valid JSON ({error.msg}, line {error.lineno})")
        return {}
    if not isinstance(value, dict):
        problems.append(f"{rel} does not hold a JSON object")
        return {}
    return value


def words(description):
    """The words SW-LINT-004 compares: runs of ASCII letters and digits after case folding, without STOP_WORDS."""
    return frozenset(word for word in WORD.findall(description.casefold()) if word not in STOP_WORDS)


def similarity(left, right):
    """Jaccard similarity of two word sets; 0.0 when either is empty."""
    if not left or not right:
        return 0.0
    return len(left & right) / len(left | right)


def files_under(folder):
    """The paths of all files under folder, relative to it, as strings with forward slashes."""
    return {path.relative_to(folder).as_posix() for path in folder.rglob("*") if path.is_file()}


def check_skill_set(root, problems):
    """6.3: the skill folders under skills/, each with one SKILL.md, copied byte for byte into every plugin folder."""
    base = root / "skills"
    if not base.is_dir():
        problems.append("skills/ is missing")
        return []
    names = sorted(path.name for path in base.iterdir() if path.is_dir())
    for path in sorted(base.iterdir()):
        if not path.is_dir():
            problems.append(f"skills/{path.name} is a file; skills/ holds only skill folders")
    for name in names:
        held = files_under(base / name)
        if held != {"SKILL.md"}:
            problems.append(f"skills/{name} holds {sorted(held)}; a skill folder holds exactly SKILL.md")
    if not names:
        problems.append("skills/ holds no skill")
    elif "scan-before-install" not in names:
        problems.append("skills/scan-before-install is missing")
    for copy in COPIES:
        folder = root / copy
        copied = sorted(path.name for path in folder.iterdir() if path.is_dir()) if folder.is_dir() else []
        if folder.is_dir():
            for path in sorted(folder.iterdir()):
                if not path.is_dir():
                    problems.append(f"{copy}/{path.name} is a file; {copy} holds only skill folders")
        missing = sorted(set(names) - set(copied))
        extra = sorted(set(copied) - set(names))
        if missing:
            problems.append(f"{copy} lacks the skills {missing}")
        if extra:
            problems.append(f"{copy} holds skills that skills/ lacks: {extra}")
        for name in sorted(set(names) & set(copied)):
            held = files_under(folder / name)
            if held != {"SKILL.md"}:
                problems.append(f"{copy}/{name} holds {sorted(held)}; a skill folder holds exactly SKILL.md")
            source = base / name / "SKILL.md"
            target = folder / name / "SKILL.md"
            if source.is_file() and target.is_file() and source.read_bytes() != target.read_bytes():
                problems.append(f"{copy}/{name}/SKILL.md differs from skills/{name}/SKILL.md")
    return names


def check_descriptions(descriptions, names, problems):
    """6.5: what the scanner's description lint reads, plus the Not-for clause and the sibling names."""
    for name, description in descriptions.items():
        where = f"skills/{name}/SKILL.md description"
        length = len(description.strip())
        if length < 40 or len(description) > 1024:
            problems.append(f"{where} is {len(description)} characters; it must be 40 to 1024")
        if ": " in description or " #" in description:
            problems.append(f"{where} holds ': ' or ' #', which breaks its plain YAML value")
        if not USE_WHEN.search(description):
            problems.append(f"{where} has no use-when clause (use when, use this when, when the user, triggers on)")
        if not re.search(r"\"[^\"\n]{2,}\"", description):
            problems.append(f"{where} quotes no request in double quotes")
        if "Not for" not in description:
            problems.append(f"{where} has no 'Not for' clause")
        if not any(other in description for other in names if other != name):
            problems.append(f"{where} names no other skill")
        for clause in USE_CLAUSE.findall(description):
            for named in clause.split(" or "):
                if named.strip() not in names:
                    problems.append(f"{where} sends the user to {named.strip()}, which is not a skill here")
    ordered = sorted(descriptions)
    for index, left in enumerate(ordered):
        for right in ordered[index + 1:]:
            value = similarity(words(descriptions[left]), words(descriptions[right]))
            if value >= OVERLAP_LIMIT:
                problems.append(f"the descriptions of {left} and {right} overlap {value:.2f}; keep it below {OVERLAP_LIMIT}")


def check_pins(root, names, texts, pin, problems):
    """6.6 and 6.7: the runner line, the pinned-version sentence and every scanner, action, component, rev and checkout pin."""
    for name in names:
        text = texts.get(name)
        if text is None:
            continue
        body = FRONT_MATTER.sub("", text, count=1)
        if f"uvx spellwarden=={pin}" not in body:
            problems.append(f"skills/{name}/SKILL.md body does not run uvx spellwarden=={pin}")
    if "scan-before-install" in texts and f"version {pin}" not in texts["scan-before-install"]:
        problems.append(f"skills/scan-before-install/SKILL.md text does not name version {pin}")

    pin_files = {f"skills/{name}/SKILL.md": texts[name] for name in names if name in texts}
    readme_text = ""
    for rel in ["README.md"] + sorted(path.relative_to(root).as_posix() for path in root.glob("plugins/*/README.md")):
        text = read_text(root, rel, problems)
        if text is not None:
            pin_files[rel] = text
            if rel in ("README.md", "plugins/spellwarden/README.md", "plugins/spellwarden-cursor/README.md"):
                readme_text += text
    changelog = read_text(root, "CHANGELOG.md", problems)
    if changelog is not None:
        parts = changelog.split("\n## ", 2)
        newest = parts[1] if len(parts) > 1 else ""
        pin_files["CHANGELOG.md newest entry"] = newest
        if f"spellwarden=={pin}" not in newest:
            problems.append(f"CHANGELOG.md newest entry does not name spellwarden=={pin}")
    for rel in ["tools/test_hook.sh", ".github/workflows/check.yml"] + sorted(
            path.relative_to(root).as_posix() for path in root.glob("commands/spellwarden/*.toml")):
        text = read_text(root, rel, problems)
        if text is not None:
            pin_files[rel] = text
    if f"spellwarden=={pin}" not in readme_text:
        problems.append(f"the three README files do not name spellwarden=={pin}")

    action_commits = set()
    checkouts = set()
    for rel, text in pin_files.items():
        for found in sorted(set(SCANNER.findall(text)) - {pin}):
            problems.append(f"{rel} pins spellwarden=={found}, SKILL.md metadata says {pin}")
        for found in sorted(set(PINNED_SENTENCE.findall(text)) - {pin}):
            problems.append(f"{rel} says pinned to version {found}, SKILL.md metadata says {pin}")
        for start in (match.start() for match in re.finditer(r"spellwarden-ai/scan@", text)):
            match = ACTION.match(text, start)
            if not match:
                problems.append(f"{rel} names spellwarden-ai/scan without a 40-character commit and '  # v<version>'")
            elif match.group(2) != pin:
                problems.append(f"{rel} pins the Spellwarden action at v{match.group(2)}, SKILL.md metadata says {pin}")
            else:
                action_commits.add(match.group(1))
        for found in COMPONENT.findall(text):
            if found != pin:
                problems.append(f"{rel} pins the GitLab component at {found}, SKILL.md metadata says {pin}")
        for found in REV.findall(text):
            if found != f"v{pin}":
                problems.append(f"{rel} has rev: {found}, SKILL.md metadata says v{pin}")
        for start in (match.start() for match in re.finditer(r"actions/checkout@", text)):
            match = CHECKOUT.match(text, start)
            if not match:
                problems.append(f"{rel} names actions/checkout without a 40-character commit and '  # v<version>'")
            else:
                checkouts.add(match.groups())
    if len(action_commits) > 1:
        problems.append(f"the Spellwarden action is pinned to more than one commit: {sorted(action_commits)}")
    if len(checkouts) > 1:
        problems.append(f"actions/checkout is pinned to more than one commit or tag: {sorted(checkouts)}")


def check_commands(root, names, gemini, problems):
    """6.8: each Gemini CLI command names a skill, each skill has a command, the extension lists every command."""
    named = set()
    stems = []
    for path in sorted((root / "commands/spellwarden").glob("*.toml")):
        rel = path.relative_to(root).as_posix()
        stems.append(path.stem)
        try:
            command = tomllib.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
            problems.append(f"{rel} cannot be read as TOML ({error.__class__.__name__})")
            continue
        if not isinstance(command.get("description"), str) or not isinstance(command.get("prompt"), str):
            problems.append(f"{rel} needs a description and a prompt")
            continue
        skills = COMMAND_SKILL.findall(command["prompt"])
        if not skills:
            problems.append(f"{rel} prompt does not say 'Use the <skill> skill'")
        for skill in skills:
            if skill not in names:
                problems.append(f"{rel} prompt names {skill}, which is not a skill here")
            named.add(skill)
    for name in names:
        if name not in named:
            problems.append(f"no command in commands/spellwarden names the skill {name}")
    description = gemini.get("description") if isinstance(gemini.get("description"), str) else ""
    for stem in stems:
        if not re.search(rf"/spellwarden:{re.escape(stem)}(?![\w-])", description):
            problems.append(f"gemini-extension.json description does not name /spellwarden:{stem}")


def check_portable(root, portable, plugin, names, problems):
    """plugins/spellwarden-portable holds an Agent Plugins 1.0.0 manifest that its schema accepts, the README,
    the license and the skills, and nothing else; its name and description are the Claude plugin's."""
    where = f"{PORTABLE}/plugin.json"
    if not portable:
        return
    if portable.get("$schema") != PORTABLE_SCHEMA:
        problems.append(f"{where} $schema is {portable.get('$schema')}, not {PORTABLE_SCHEMA}")
    extra = sorted(set(portable) - PORTABLE_FIELDS)
    if extra:
        problems.append(f"{where} has fields the 1.0.0 schema refuses: {extra}")
    name = portable.get("name")
    if not isinstance(name, str) or len(name) > 64 or not PORTABLE_NAME.fullmatch(name):
        problems.append(f"{where} name {name!r} does not match the 1.0.0 schema's name pattern")
    elif name != plugin.get("name"):
        problems.append(f"{where} name is {name}, the Claude plugin's is {plugin.get('name')}")
    for field in ("version", "description", "homepage", "repository", "license"):
        if field in portable and not isinstance(portable[field], str):
            problems.append(f"{where} {field} is not a string")
    author = portable.get("author", {})
    if not isinstance(author, dict) or set(author) - PORTABLE_AUTHOR_FIELDS or not all(
            isinstance(value, str) for value in author.values()):
        problems.append(f"{where} author must be an object of name, email and url strings")
    keywords = portable.get("keywords", [])
    if not isinstance(keywords, list) or not all(isinstance(word, str) for word in keywords):
        problems.append(f"{where} keywords must be a list of strings")
    if "extensions" in portable and not (isinstance(portable["extensions"], dict) and all(
            isinstance(value, dict) for value in portable["extensions"].values())):
        problems.append(f"{where} extensions must map namespaces to objects")
    if portable.get("description") != plugin.get("description"):
        problems.append(f"{where} description differs from the Claude plugin.json")
    if portable.get("license") != "Apache-2.0":
        problems.append(f"{where} license is {portable.get('license')}, not Apache-2.0")
    if portable.get("repository") != plugin.get("repository"):
        problems.append(f"{where} repository is {portable.get('repository')}, the Claude plugin's is {plugin.get('repository')}")
    extensions = portable.get("extensions") if isinstance(portable.get("extensions"), dict) else {}
    openai = extensions.get("com.openai") if isinstance(extensions.get("com.openai"), dict) else {}
    interface = openai.get("interface") if isinstance(openai.get("interface"), dict) else {}
    for field in PORTABLE_INTERFACE:
        if not isinstance(interface.get(field), str) or not interface.get(field).strip():
            problems.append(f"{where} extensions.com.openai.interface.{field} is missing (awesome-codex-plugins needs it)")
    icon = interface.get("composerIcon")
    if isinstance(icon, str) and icon.strip() and icon != "./assets/icon.png":
        problems.append(f"{where} composerIcon is {icon}, not ./assets/icon.png (the codex list refuses paths outside the folder)")
    elif isinstance(icon, str) and icon.strip() and not (root / PORTABLE / icon).is_file():
        problems.append(f"{where} composerIcon {icon} is not a file in {PORTABLE}")
    allowed = PORTABLE_FILES | {f"skills/{skill}/SKILL.md" for skill in names}
    present = files_under(root / PORTABLE) if (root / PORTABLE).is_dir() else set()
    if present != allowed:
        problems.append(f"{PORTABLE} holds {sorted(present ^ allowed)} beyond or short of its list")


def check(root):
    """Every check of this repository, run on the tree at root. Returns the problems; reads nothing outside root."""
    root = pathlib.Path(root)
    problems = []
    plugin = read_json(root, "plugins/spellwarden/.claude-plugin/plugin.json", problems)
    cursor = read_json(root, "plugins/spellwarden-cursor/.cursor-plugin/plugin.json", problems)
    guard = read_json(root, "plugins/spellwarden-install-guard/.claude-plugin/plugin.json", problems)
    portable = read_json(root, f"{PORTABLE}/plugin.json", problems)
    gemini = read_json(root, "gemini-extension.json", problems)
    market = read_json(root, ".claude-plugin/marketplace.json", problems)
    cursor_market = read_json(root, ".cursor-plugin/marketplace.json", problems)
    changelog = read_text(root, "CHANGELOG.md", problems) or ""

    names = check_skill_set(root, problems)
    texts = {}
    fields = {}
    for name in names:
        text = read_text(root, f"skills/{name}/SKILL.md", problems)
        if text is None:
            continue
        texts[name] = text
        where = f"skills/{name}/SKILL.md"
        match = FRONT_MATTER.match(text)
        if not match:
            problems.append(f"{where} front matter is not name, description, license, metadata (version, author, scanner)")
            continue
        fields[name] = match.groupdict()
        if match["name"] != name:
            problems.append(f"{where} name is {match['name']}, its folder is {name}")
        if match["license"] != "Apache-2.0":
            problems.append(f"{where} license is {match['license']}, not Apache-2.0")
        if match["author"] != "Spellwarden":
            problems.append(f"{where} metadata.author is {match['author']}, not Spellwarden")
        if not re.fullmatch(r"spellwarden==\d+\.\d+\.\d+", match["scanner"]):
            problems.append(f"{where} metadata.scanner is {match['scanner']}, not spellwarden==X.Y.Z")
        lines = len(text.splitlines())
        if lines > MAX_LINES:
            problems.append(f"{where} is {lines} lines, more than {MAX_LINES}")

    # 6.1 Versions.
    version = plugin.get("version")
    first_entry = re.search(r"^## (\S+) ", changelog, re.M)
    checks = [
        ("gemini-extension.json version", gemini.get("version")),
        ("spellwarden-install-guard plugin.json version", guard.get("version")),
        ("Cursor plugin.json version", cursor.get("version")),
        ("Agent Plugins plugin.json version", portable.get("version")),
        ("CHANGELOG.md first entry", first_entry and first_entry.group(1)),
    ] + [(f"skills/{name}/SKILL.md metadata.version", fields[name]["version"]) for name in sorted(fields)]
    for where, value in checks:
        if value != version:
            problems.append(f"{where} is {value}, plugin.json says {version}")

    # 6.2 Names and sources.
    entries = market.get("plugins") if isinstance(market.get("plugins"), list) else []
    if plugin.get("name") != gemini.get("name") or [(p.get("name"), p.get("source")) for p in entries] != [
            (plugin.get("name"), "./plugins/spellwarden"), (guard.get("name"), "./plugins/spellwarden-install-guard")]:
        problems.append("plugin, extension and marketplace names or sources differ")
    cursor_entries = cursor_market.get("plugins") if isinstance(cursor_market.get("plugins"), list) else []
    if cursor.get("name") != plugin.get("name") or [(p.get("name"), p.get("source")) for p in cursor_entries] != [
            (cursor.get("name"), "plugins/spellwarden-cursor")]:
        problems.append("Cursor plugin name or .cursor-plugin/marketplace.json source differs")

    # 6.4 The Claude directory folder.
    if (root / DIRECTORY / ".cursor-plugin").exists():
        problems.append("plugins/spellwarden is the Claude directory folder: keep Cursor's manifest out of it")
    allowed = DIRECTORY_FILES | {f"skills/{name}/SKILL.md" for name in names}
    present = files_under(root / DIRECTORY) if (root / DIRECTORY).is_dir() else set()
    if present != allowed:
        problems.append(f"plugins/spellwarden holds {sorted(present ^ allowed)} beyond or short of the directory's list")
    for field in FORBIDDEN_FIELDS:
        if field in plugin:
            problems.append(f"plugins/spellwarden plugin.json has `{field}`, which the directory refuses")

    # 6.5 Front matter and descriptions.
    check_descriptions({name: fields[name]["description"] for name in fields}, names, problems)

    # 6.6 and 6.7 The pin.
    pins = {name: SCANNER.fullmatch(fields[name]["scanner"]) for name in fields}
    values = {match.group(1) for match in pins.values() if match}
    if len(values) > 1:
        listed = ", ".join(f"{name} {match.group(1) if match else 'none'}" for name, match in sorted(pins.items()))
        problems.append(f"the skills disagree on metadata.scanner ({listed}); pin checks skipped")
    elif not values:
        problems.append("no SKILL.md has a metadata.scanner pin; pin checks skipped")
    else:
        check_pins(root, names, texts, values.pop(), problems)

    # 6.8 Commands.
    check_commands(root, names, gemini, problems)

    # 6.9 Marketplace descriptions.
    entry = next((p for p in entries if p.get("name") == "spellwarden"), {})
    if entry.get("description") != plugin.get("description"):
        problems.append(".claude-plugin/marketplace.json spellwarden description differs from its plugin.json")
    cursor_entry = next((p for p in cursor_entries if p.get("name") == "spellwarden"), {})
    if cursor_entry.get("description") != cursor.get("description"):
        problems.append(".cursor-plugin/marketplace.json spellwarden description differs from the Cursor plugin.json")

    # 6.10 Root and hooks.
    read_json(root, "plugins/spellwarden-install-guard/hooks/hooks.json", problems)
    if (root / "hooks/hooks.json").exists() or (root / ".claude-plugin/plugin.json").exists():
        problems.append("the root must hold no Claude plugin or hooks/hooks.json (Gemini CLI reads hooks/hooks.json)")

    # The portable Agent Plugins 1.0.0 folder (CHANGELOG 1.13.0).
    check_portable(root, portable, plugin, names, problems)
    return problems


def main():
    problems = check(pathlib.Path(__file__).resolve().parent.parent)
    for problem in problems:
        print("FAIL", problem)
    print("check passed" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
