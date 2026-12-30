#!/usr/bin/env python3
"""Measure archetypes from their card texts: official ones, custom ones and drafts.

Commands:
  profile  NAME|HEX|FILE.cdb|DRAFT.json   composition, functions and shared wording, next to the
                                          official archetypes that debuted since 2021
  idea     REGEX                          official archetypes in which many cards match a wording:
                                          shows whether a rule already exists
  read     NAME|HEX                       card texts of an official archetype's first year
  hands    --starters N [--stuck N]       chance of an opening hand with a starter, and of one with
                                          stuck cards but no starter
  refresh                                 rebuild baseline.json (release dates from YGOPRODeck)

DRAFT.json is a list of cards in the format of `cdb.py new`; only "name", "type" and "desc" are
needed. The functions are found by text patterns: they are hints for a reader, not a verdict.

Examples:
  archetype.py profile LABRYNTH
  archetype.py profile ../ZedjaCustomCards/Wiccanthrope.cdb
  archetype.py idea 'banish \\d+ spell' --min 30
"""
from __future__ import annotations

import argparse
import collections
import datetime
import json
import math
import re
import signal
import sqlite3
import statistics
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "edopro-card-scripting" / "tools"))
import common as C  # noqa: E402

BASELINE = HERE / "baseline.json"
DATES_URL = "https://db.ygoprodeck.com/api/v7/cardinfo.php?misc=yes"
MONSTER, SPELL, TRAP, NORMAL, FIELD, TOKEN = 0x1, 0x2, 0x4, 0x10, 0x80000, 0x4000
EXTRA = {"Fusion": 0x40, "Synchro": 0x2000, "Xyz": 0x800000, "Link": 0x4000000}
OTHER_KINDS = {"Ritual": 0x80, "Pendulum": 0x1000000}
EXTRA_MASK = sum(EXTRA.values())
SINCE = 2021		# year from which archetypes count as modern
FIRST_YEAR = 400	# days after the debut; a little over a year, to include the fourth booster

FUNCTIONS = {
	"searches the Deck": r"add (?:up to )?(?:\d|a|both|that)[^.;]*?from your deck[^.;]*? to your hand",
	"Summons from the Deck": r"special summon (?:up to )?\d[^.;●]*?from (?:your|either) (?:hand or |hand, |gy or )?deck",
	"Sets or places from the Deck": r"(?:set|place) (?:up to )?\d[^.;●]*?from your (?:hand or |hand, )?deck",
	"Summons itself from the hand": r"you can special summon this card \(from your hand|special summon this card from your hand",
	"has an effect in the GY": r"banish this card from your gy|this card is in your gy|if this card is sent (?:from [^.:]*?)?to the gy",
	"Quick Effect": r"\(quick effect\)",
	"negates": r"negate (?:the|that) activation|negate that (?:effect|card)|negate (?:its|their|the) effects?",
	"destroys": r"destroy (?:up to |all |any |that |it|the |\d|as many|both)",
	"protects": r"cannot be (?:destroyed|targeted)|unaffected by|would be destroyed",
	"changes ATK/DEF": r"(?:gains?|loses?) [^.;●]*?(?:atk|def)",
	"limits your Summons": r"cannot special summon[^.]*(?:except|rest of)",
	"limits the opponent": r"neither player can|your opponent cannot",
}
FUNCTIONS = {k: re.compile(v) for k, v in FUNCTIONS.items()}


def low(desc: str) -> str:
	return desc.lower().replace("graveyard", "gy").replace("\r\n", " ").replace("\n", " ")


class Entry:
	def __init__(self, name, type_, desc):
		self.name, self.type, self.desc = name, type_, desc
		self.low = low(desc)
		vanilla = type_ & MONSTER and type_ & NORMAL
		self.functions = set() if vanilla else {k for k, p in FUNCTIONS.items() if p.search(self.low)}

	@property
	def extra(self):
		return bool(self.type & MONSTER and self.type & EXTRA_MASK)


def official() -> dict[int, tuple[Entry, list[int]]]:
	"""passcode -> (entry, base setcodes) of every TCG/OCG card, without alternate artworks."""
	out = {}
	for code, versions in C.load_cards().items():
		c = versions[0]
		if c.ot & 3 and not c.alias and not c.type & TOKEN:
			out[code] = (Entry(c.name, c.type, c.desc), sorted({s & 0xFFF for s in C.split_setcodes(c.setcode)}))
	return out


def baseline() -> dict:
	return json.loads(BASELINE.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- measures

def composition(cards) -> dict[str, int]:
	return {
		"cards": len(cards),
		"Main Deck monsters": sum(bool(c.type & MONSTER) and not c.extra for c in cards),
		"Extra Deck monsters": sum(c.extra for c in cards),
		"Spells": sum(bool(c.type & SPELL) for c in cards),
		"Traps": sum(bool(c.type & TRAP) for c in cards),
	}


def kinds(cards, table) -> list[str]:
	return [k for k, bit in table.items() if any(c.type & MONSTER and c.type & bit for c in cards)]


def quartiles(values) -> list[float]:
	return [round(v, 2) for v in statistics.quantiles(values, n=4)]


_STOP = set("the a an of to or and n you it if this that in on from your is with by for".split())
_FILLER = _STOP | set("archname othername card cards monster monsters can".split())


def phrases(card: Entry, arch: str) -> set[str]:
	"""Two- to five-word phrases of a card text, with names and numbers replaced."""
	t = low(card.desc).replace('"' + card.name.lower() + '"', "selfname")
	t = re.sub(r'"([^"]*)"', lambda m: "archname" if arch and arch in m[1].replace("-", " ") else "othername", t)
	words = re.findall(r"[a-z'@]+|[.:;●]", re.sub(r"\d+", "n", t))
	out = set()
	for size in range(2, 6):
		for i in range(len(words) - size + 1):
			g = words[i:i + size]
			if any(w in ".:;●" for w in g) or "selfname" in g or g[-1] in _STOP - {"it"} or set(g) <= _FILLER:
				continue
			out.add(" ".join(g))
	return out


def count_phrases(cards, arch: str) -> collections.Counter:
	n = collections.Counter()
	for c in cards:
		if not (c.type & MONSTER and c.type & NORMAL):
			n.update(phrases(c, arch))
	return n


def shared_wording(cards, arch: str, spread, archetypes: int, top=6):
	"""Phrases on many of these cards and in few official archetypes, best first."""
	scored = [(n / len(cards) * math.log(archetypes / max(spread[g], 1)), g, n)
	          for g, n in count_phrases(cards, arch).items() if n >= max(3, len(cards) / 4)]
	out = []
	for _, g, n in sorted(scored, reverse=True):
		words = set(g.split()) - _STOP
		if any(len(words & (set(o.split()) - _STOP)) >= min(2, len(words)) for o, _ in out):
			continue
		out.append((g, n))
		if len(out) == top:
			break
	return out


# ---------------------------------------------------------------- commands

def find_official(query: str, base: dict) -> dict:
	if re.fullmatch(r"0x[0-9a-fA-F]+", query):
		hits = [a for a in base["archetypes"] if a["set"] == int(query, 16) & 0xFFF]
	else:
		key = re.sub(r"[^A-Z0-9]+", "_", query.upper()).strip("_")
		hits = [a for a in base["archetypes"] if a["name"] == key] or \
			[a for a in base["archetypes"] if key in a["name"]]
	if len(hits) != 1:
		names = ", ".join(a["name"] for a in hits[:20])
		sys.exit(f"{query}: {'several archetypes: ' + names if hits else 'not found in the baseline'}")
	return hits[0]


def from_cdb(path: Path) -> list[Entry]:
	con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
	rows = con.execute('select t.name,d.type,t."desc" from datas d join texts t using(id) order by id').fetchall()
	con.close()
	return [Entry(n, ty, de or "") for n, ty, de in rows if not ty & TOKEN]


def from_draft(path: Path) -> list[Entry]:
	consts, out = C.parse_constants(), []
	for spec in json.loads(path.read_text(encoding="utf-8")):
		ty = spec["type"]
		for word in re.split(r"[|,+ ]+", ty) if isinstance(ty, str) else ty if isinstance(ty, list) else ():
			if "TYPE_" + word.upper() not in consts:
				sys.exit(f"{path}: unknown type {word!r} in {spec['name']!r}")
		if not isinstance(ty, int):
			ty = sum(consts["TYPE_" + w.upper()] for w in set(re.split(r"[|,+ ]+", ty) if isinstance(ty, str) else ty))
		out.append(Entry(spec["name"], ty, spec.get("desc", "")))
	return out


def cmd_profile(args):
	base, cards = baseline(), official()
	path = Path(args.target)
	if path.suffix in (".cdb", ".json"):
		if not path.is_file():
			sys.exit(f"{path}: no such file")
		mine = from_cdb(path) if path.suffix == ".cdb" else from_draft(path)
		first = collections.Counter(re.findall(r"[a-z]+", c.name.lower())[0] for c in mine if re.search("[a-z]", c.name.lower()))
		name = args.name.lower() if args.name else (first.most_common(1)[0][0] if first else "")
		title = f'{path.name}, {len(mine)} cards (archetype word: "{name}")'
	else:
		a = find_official(args.target, base)
		mine = [cards[i][0] for i in a["ids"] if i in cards]
		name = a["name"].lower().replace("_", " ")
		title = f"{a['name']}, debut {a['debut']}, first-year cards"
	if not mine:
		sys.exit("no cards to measure")
	print(title)
	print(f"\n{'Composition':30s} here   official archetypes since {SINCE}, first year (middle half)")
	for k, v in composition(mine).items():
		q = base["modern"]["composition"][k]
		print(f"  {k:28s} {v:4d}   {q[0]:g} to {q[2]:g}")
	print(f"  Extra Deck kinds: {', '.join(kinds(mine, EXTRA)) or 'none'} ({base['modern']['one_kind']}% of the official ones use at most one)")
	print(f"  Other kinds: {', '.join(kinds(mine, OTHER_KINDS)) or 'none'}; Field Spell: {'yes' if any(c.type & FIELD for c in mine) else 'no'}")
	print(f"  Median words in a card text: {statistics.median(len(c.desc.split()) for c in mine):g} (official {base['modern']['words'][1]:g})")
	print(f"\n{'Share of cards that':30s} here   official (middle half)")
	for k in FUNCTIONS:
		n = sum(k in c.functions for c in mine)
		q = base["modern"]["functions"][k]
		mark = "  <- above" if n / len(mine) > q[2] + .1 else "  <- below" if n / len(mine) < q[0] - .1 else ""
		print(f"  {k:28s} {n / len(mine):4.0%}   {q[0]:.0%} to {q[2]:.0%}{mark}")
	spread, total = wording_spread(base, cards)
	print("\nShared wording that few official archetypes have (cards here / official archetypes with it):")
	found = shared_wording(mine, name, spread, total)
	for g, n in found:
		print(f"  {g:45s} {n:2d} / {spread[g]}")
	if not found:
		print("  none on a quarter of the cards")


def wording_spread(base, cards):
	spread, total = collections.Counter(), 0
	for a in base["archetypes"]:
		own = [cards[i][0] for i in a["ids"] if i in cards]
		if len(own) < 4:
			continue
		total += 1
		for g, n in count_phrases(own, a["name"].lower().replace("_", " ")).items():
			if n >= max(2, .2 * len(own)):
				spread[g] += 1
	return spread, total


def cmd_idea(args):
	try:
		pattern = re.compile(args.regex.lower())
	except re.error as exc:
		sys.exit(f"invalid regex: {exc}")
	base, cards, rows = baseline(), official(), []
	for a in base["archetypes"]:
		own = [cards[i][0] for i in a["ids"] if i in cards]
		hits = [c for c in own if pattern.search(c.low)]
		if own and len(hits) >= 2 and 100 * len(hits) / len(own) >= args.min:
			rows.append((len(hits) / len(own), a, hits, len(own)))
	rows.sort(key=lambda r: -r[0])
	print(f"{len(rows)} archetypes have this wording on at least {args.min}% of their first-year cards")
	for share, a, hits, n in rows[:args.limit]:
		print(f"  {share:4.0%}  {len(hits)}/{n}  {a['name']} ({a['debut'][:4]}): {', '.join(c.name for c in hits[:3])}")
	single = sum(bool(pattern.search(e.low)) for e, _ in cards.values())
	print(f"All official cards with it: {single}")


def cmd_read(args):
	a, cards = find_official(args.target, baseline()), official()
	print(f"{a['name']}, debut {a['debut']}, first-year cards")
	for i in a["ids"]:
		if i in cards:
			print(f"\n{cards[i][0].name} ({i})\n{cards[i][0].desc}")


def cmd_hands(args):
	"""Exact chances for the opening hand; the caller counts the cards."""
	other = args.deck - args.starters - args.stuck
	if min(args.starters, args.stuck, other) < 0:
		sys.exit("starters and stuck cards must be 0 or more, and fit in the Deck")
	print(f"{args.deck} cards: {args.starters} starters, {args.stuck} stuck without one, {other} others")
	print(f"{'':34}{'5 cards':>8}{'6 cards':>9}")
	def row(name, chance):
		print(f"{name:34}{100 * chance(5):7.1f}%{100 * chance(6):8.1f}%")
	def exactly(n, k):
		return math.comb(args.starters, k) * math.comb(args.deck - args.starters, n - k) / math.comb(args.deck, n)
	row("at least 1 starter", lambda n: 1 - exactly(n, 0))
	row("at least 2 starters", lambda n: 1 - exactly(n, 0) - exactly(n, 1))
	if args.stuck:
		row("stuck cards and no starter", lambda n: exactly(n, 0) - math.comb(other, n) / math.comb(args.deck, n))


def cmd_refresh(args):
	request = urllib.request.Request(DATES_URL, headers={"User-Agent": "archetype-tool"})
	with urllib.request.urlopen(request, timeout=300) as r:
		data = json.load(r)["data"]
	dates = {}
	for card in data:
		info = card["misc_info"][0]
		days = [info[k] for k in ("ocg_date", "tcg_date") if info.get(k, "") > "1999"]
		if days:
			for code in [card["id"]] + [img["id"] for img in card["card_images"]]:
				dates[code] = datetime.date.fromisoformat(min(days))
	names = {v: k[4:] for k, v in reversed(C.constants_by_prefix(C.parse_constants(), "SET_").items())}
	cards, groups = official(), collections.defaultdict(list)
	for code, (_, sets) in cards.items():
		for s in sets:
			if code in dates:
				groups[s].append((dates[code], code))
	archetypes = []
	for s, members in sorted(groups.items()):
		members.sort()
		# the debut is the first day on which four members appear within 60 days
		debut = next((members[i][0] for i in range(len(members) - 3)
		              if (members[i + 3][0] - members[i][0]).days <= 60), None)
		if len(members) >= 6 and debut and s in names:
			ids = [c for d, c in members if 0 <= (d - debut).days <= FIRST_YEAR]
			archetypes.append({"set": s, "name": names[s], "debut": debut.isoformat(), "ids": ids})
	modern = [[cards[i][0] for i in a["ids"]] for a in archetypes if int(a["debut"][:4]) >= SINCE]
	modern = [m for m in modern if len(m) >= 8]
	comp = [composition(m) for m in modern]
	summary = {
		"archetypes": len(modern),
		"composition": {k: quartiles([c[k] for c in comp]) for k in comp[0]},
		"functions": {k: quartiles([sum(k in c.functions for c in m) / len(m) for m in modern]) for k in FUNCTIONS},
		"words": quartiles([len(c.desc.split()) for m in modern for c in m]),
		"one_kind": round(100 * sum(len(kinds(m, EXTRA)) <= 1 for m in modern) / len(modern)),
	}
	out = {"built": datetime.date.today().isoformat(), "modern": summary, "archetypes": archetypes}
	text = json.dumps(out, separators=(",", ":")).replace('{"set"', '\n{"set"')
	BASELINE.write_text(text + "\n", encoding="utf-8", newline="\n")
	print(f"{len(archetypes)} archetypes, {len(modern)} of them since {SINCE} with 8 or more cards, written to {BASELINE}")


def main():
	if hasattr(signal, "SIGPIPE"):
		signal.signal(signal.SIGPIPE, signal.SIG_DFL)	# quiet when piped into head
	p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	sub = p.add_subparsers(dest="command", required=True)
	s = sub.add_parser("profile")
	s.add_argument("target")
	s.add_argument("--name", help="word that marks the archetype's own names (default: the most common first word)")
	s.set_defaults(run=cmd_profile)
	s = sub.add_parser("idea")
	s.add_argument("regex")
	s.add_argument("--min", type=int, default=25, help="smallest share of cards, in percent (default 25)")
	s.add_argument("--limit", type=int, default=12)
	s.set_defaults(run=cmd_idea)
	s = sub.add_parser("read")
	s.add_argument("target")
	s.set_defaults(run=cmd_read)
	s = sub.add_parser("hands")
	s.add_argument("--starters", type=int, required=True, help="cards that begin the plan alone")
	s.add_argument("--stuck", type=int, default=0, help="cards that do nothing without a starter")
	s.add_argument("--deck", type=int, default=40)
	s.set_defaults(run=cmd_hands)
	s = sub.add_parser("refresh")
	s.set_defaults(run=cmd_refresh)
	args = p.parse_args()
	args.run(args)


if __name__ == "__main__":
	main()
