"""Repository checks. Standard library only: python3 scripts/check_repo.py"""
import pathlib, re, sys, xml.etree.ElementTree as ET
ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILLS = ROOT / ".agent" / "skills"
errors = []
def need(ok, msg):
    if not ok: errors.append(msg)

# 1. Skill frontmatter, listed files and Claude symlinks
dirs = sorted(d for d in SKILLS.iterdir() if d.is_dir())
need(len(dirs) > 0, "no skills found")
for d in dirs:
    t = (d / "SKILL.md").read_text()
    m = re.match(r"---\n(.*?)\n---\n", t, re.S)
    need(bool(m), f"{d.name}: no frontmatter")
    if not m: continue
    fm = m.group(1)
    need(re.search(rf"^name: {d.name}$", fm, re.M), f"{d.name}: name does not match folder")
    desc = re.search(r"^description: (.+)$", fm, re.M)
    need(desc and len(desc.group(1)) <= 1024, f"{d.name}: description missing or over 1024 characters")
    for f in re.findall(r"^\s+- (\S+)$", fm, re.M):
        need((d / f).is_file(), f"{d.name}: listed file missing: {f}")
    need("safety_rules.md" in t, f"{d.name}: no link to safety rules")
    link = ROOT / ".claude" / "skills" / d.name
    need(link.is_symlink() and link.resolve() == d.resolve(), f"{d.name}: bad .claude symlink")

router_text = (SKILLS / "00-agro-router/SKILL.md").read_text()
for d in dirs:
    if d.name != "00-agro-router":
        need(d.name in router_text, f"{d.name}: not listed in 00-agro-router/SKILL.md")

# 2. Relative Markdown links
for md in [p for p in ROOT.rglob("*.md") if not any(part.startswith(".") and part != ".agent" for part in p.relative_to(ROOT).parts)]:
    text = re.sub(r"```.*?```", "", md.read_text(), flags=re.S)
    for target in re.findall(r"\]\(([^)\s]+)\)", text):
        if re.match(r"(https?:|mailto:|#)", target): continue
        need((md.parent / target.split("#")[0]).exists(), f"{md.relative_to(ROOT)}: broken link {target}")

# 3. Constants registry
reg = (SKILLS / "00-agro-router/references/constants_registry.md").read_text()
rows = [[c.strip() for c in l.strip("|").split("|")] for l in reg.splitlines() if re.match(r"\| K\d+ ", l)]
need(rows, "registry is empty")
need(len({r[0] for r in rows}) == len(rows), "registry: duplicate IDs")
for r in rows:
    need(len(r) == 7 and all(r), f"registry {r[0]}: needs 7 filled columns")
    need(r[4] in {"exact", "published", "heuristic"}, f"registry {r[0]}: bad status")
    if r[4] == "published": need(r[5].startswith("https://"), f"registry {r[0]}: published needs a link")

# 4. Conversion factors in the SI table, recomputed from definitions
si = (SKILLS / "00-agro-router/references/si_units_and_wrb_taxonomy_adapters.md").read_text()
LB, AC = 0.45359237, 0.40468564224
factors = [lb * LB / AC for lb in (56, 60, 48, 50, 45)] + [60 / 2.42, 60 / 4.84, LB / AC, 3.785411784 / AC]
nums = [float(n) for n in re.findall(r"\\times (\d+\.\d+)", si)]
for v in factors:
    need(any(abs(n - v) / v < 2e-4 for n in nums), f"SI table: no factor close to {v:.5f}")

# 5. ISOXML examples: structure and unit comments (not an ISO schema validation)
xml_count = 0
for md in SKILLS.rglob("*.md"):
    for block in re.findall(r"```xml\n(.*?)```", md.read_text(), re.S):
        xml_count += 1
        try: root = ET.fromstring(block.strip())
        except ET.ParseError as e:
            errors.append(f"{md.name}: XML does not parse: {e}"); continue
        if root.tag != "ISO11783_TaskData": continue
        products = {p.get("A") for p in root.iter("PDT")}
        for v in root.iter("PDV"):
            need(re.fullmatch(r"[0-9A-F]{4}", v.get("A", "")), "ISOXML: DDI must be four hex digits")
            need(re.fullmatch(r"-?\d+", v.get("B", "")), "ISOXML: value must be an integer")
            need(v.get("C") in products, f"ISOXML: unknown product {v.get('C')}")
        for value, kg in re.findall(r'<PDV A="0006" B="(\d+)"[^>]*/>\s*<!--\s*([\d.]+) kg', block):
            need(abs(int(value) / 100 - float(kg)) < 1e-6, f"ISOXML: {value} mg/m2 is not {kg} kg/ha")
need(xml_count > 0, "no XML example found")

print("\n".join(errors) if errors else f"ok: {len(dirs)} skills, {len(rows)} constants, {xml_count} XML example(s)")
sys.exit(bool(errors))
