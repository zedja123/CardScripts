#!/usr/bin/env python3
"""Check the text of custom cards: structure, limits, timing, wording and agreement with the script.

  textcheck.py card <passcode|name> [--db X.cdb] [--scripts DIR]
  textcheck.py db <file.cdb|folder> [--scripts DIR] [--md] [--base DIR]
                                                               every card of one or more databases;
                                                               --base: only texts that differ from that folder
  textcheck.py text "<card text>" [--name NAME]                a draft, without a script
  textcheck.py measure [--since YYYY]                          how often each check speaks on official cards

It only reports. FIX = wrong in almost every case; CHECK = look at it; SEE = unusual, may be right.
Standard library only; official texts come from the BabelCDB* folder beside CardScripts (or EDOPRO_CDB).
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILLS = HERE.parent.parent
sys.path.insert(0, str(SKILLS / "edopro-card-scripting" / "tools"))
import common as C  # noqa: E402

N = 3  # words in a row that some official card must share
MONSTER, NORMAL, EFFECT, TOKEN = 0x1, 0x10, 0x20, 0x4000
RUSH, NOT_OFFICIAL = 0x200, 0x4 | 0x8 | 0x10 | 0x20 | 0x40 | 0x200 | 0x400

RACES = ("Winged Beast|Beast-Warrior|Sea Serpent|Divine-Beast|Creator God|Aqua|Beast|Cyberse|Dinosaur|Dragon|"
         "Fairy|Fiend|Fish|Illusion|Insect|Machine|Plant|Psychic|Pyro|Reptile|Rock|Spellcaster|Thunder|Warrior|"
         "Wyrm|Zombie")
QUOTED = re.compile(r'"([^"]+)"')


TWISTED: list[str] = []  # names that contain quotation marks themselves, longest first


def plain_quotes(text: str) -> str:
	"""Take the inner quotation marks out of names such as K9-66X "Jacks", so that pairs match."""
	if text.count('"') > 2:
		for n in TWISTED:
			if n in text:
				text = text.replace(n, n.replace('"', "'"))
	return text


def norm(text: str) -> str:
	"""Replace what changes from card to card, so that wording can be compared."""
	text = QUOTED.sub(" NAME ", text)
	text = re.sub(rf"\b(?:{RACES})\b", "TYPE", text)
	text = re.sub(r"\b(?:LIGHT|DARK|EARTH|WATER|FIRE|WIND|DIVINE)\b", "ATTR", text)
	text = re.sub(r"\b(?:Fusion|Synchro|Xyz|Link|Ritual|Pendulum)\b", "KIND", text)
	return re.sub(r"\d+", "#", text)


def words(text: str) -> list[str]:
	return re.findall(r"[A-Za-z#'/-]+|[;:]", norm(text))


def sentences(text: str) -> list[str]:
	"""Sentences of a text; periods inside quotation marks do not end one."""
	held: list[str] = []

	def hold(m):
		held.append(m.group(0))
		return f"\x00{len(held) - 1}\x00"

	text = re.sub(r"^\[ .*? \]$|^-{3,}$", "", text.replace("\r", ""), flags=re.M)
	parts = re.split(r"(?<=[.)])\s+(?=[A-Z\x00(\[●])|\n+|(?=●)", QUOTED.sub(hold, text))
	back = lambda s: re.sub(r"\x00(\d+)\x00", lambda m: held[int(m.group(1))], s)
	return [back(p).strip() for p in parts if p and p.strip()]


def is_official(card) -> bool:
	return bool(card.ot & 0x3) and not card.ot & NOT_OFFICIAL and not C.is_custom_passcode(card.id)


class Corpus:
	"""Wording of the official cards."""

	def __init__(self, cards):
		self.grams: dict[tuple, set] = defaultdict(set)
		self.sents: list[tuple[str, str]] = []
		self.names: set[str] = set()
		seen = set()
		for copies in cards.values():
			for c in copies:
				self.names.add(c.name)
		TWISTED[:] = sorted((n for n in self.names if '"' in n), key=len, reverse=True)
		for copies in cards.values():
			c = copies[0]
			if not is_official(c) or c.type & NORMAL or c.name in seen:
				continue
			seen.add(c.name)
			for s in sentences(plain_quotes(c.desc)):
				w = words(s)
				self.sents.append((c.name, s))
				for i in range(len(w) - N + 1):
					self.grams[tuple(w[i:i + N])].add(c.name)
		self.allnames = "\n".join(self.names).replace('"', "'").lower()

	def unusual(self, sentence: str, own: str) -> list[str]:
		"""Runs of words that no other official card has."""
		w = words(sentence)
		new = [i for i in range(len(w) - N + 1) if not self.grams.get(tuple(w[i:i + N]), set()) - {own}]
		runs, start = [], None
		for i in new:
			if start is None or i > end + 1:
				if start is not None:
					runs.append(" ".join(w[start:end + N]))
				start = i
			end = i
		if start is not None:
			runs.append(" ".join(w[start:end + N]))
		return runs

	def nearest(self, phrase: str, own: str):
		"""The official sentence that shares most pairs of words with a phrase."""
		w = phrase.split()
		want = set(zip(w, w[1:]))
		best, score = None, 0.0
		for name, s in self.sents:
			if name == own:
				continue
			x = words(s)
			n = len(want & set(zip(x, x[1:]))) - len(x) / 1000
			if n > score:
				best, score = (name, s), n
		return best


# ------------------------------------------------------------------ checks on the text

LIMIT = re.compile(r"once per (?:turn|duel|chain|phase|battle|summon|attack|damage step)|per turn|each turn|only (?:use|activate|apply)|"
                   r"(?:once|twice|up to \w+ times?|times) (?:per|while|that)|during (?:your|each|the)[^.:]*(?:Standby|End|Draw|Battle) Phase", re.I)
WHEN_OK = re.compile(r"activat|attack|battle|damage|destroy|Chain|target|would|declare", re.I)
WORDS_OLD = [
	(r"\b[Gg]raveyard\b", '"GY"'), (r"\bremove[sd]? (?:it |them )?from play\b|\bremoved from play\b", '"banish"'),
	(r"\b[Ss]pecial summon", '"Special Summon"'), (r"\b[Nn]ormal summon", '"Normal Summon"'),
	(r"\btribute[sd]?\b", '"Tribute"'), (r"\((?:quick effect|Quick effect|quick Effect)\)", '"(Quick Effect)"'),
	(r"\b(?:main|extra) deck\b", '"Main Deck", "Extra Deck"'), (r"\bshuffle [^.;]*into (?:your|the) deck\b", '"Deck"'),
	(r"\bspells?/traps?\b", '"Spell/Trap"'), (r"\bonce per duel\b", '"once per Duel"'),
]


def check_text(name: str, text: str, corpus: Corpus | None, ctype=MONSTER) -> list[tuple[str, str, str]]:
	out = []
	add = lambda level, code, msg: out.append((level, code, msg))
	name, text = name.replace('"', "'"), plain_quotes(text)
	sents = sentences(text)
	bare = QUOTED.sub('"N"', text)

	if text.count('"') % 2:
		add("FIX", "quotes", "a quotation mark is missing")
	if re.search(r"[a-z]  +[a-z]", text):
		add("FIX", "spaces", "two spaces in a row")
	if sents and not re.search(r"[.)\"]$", sents[-1]):
		add("FIX", "period", f"the last sentence has no period: ...{sents[-1][-40:]}")
	for pat, right in WORDS_OLD:
		m = re.search(pat, bare)
		if m:
			add("FIX", "word", f'"{m.group(0)}": official cards now write {right}')

	if corpus:
		known = corpus.allnames
		for q in sorted(set(QUOTED.findall(text))):
			if re.sub(r"\(s\)$", "", q.lower()).rstrip(".,") not in known and not re.search(r"Token|Counter|\bname\b", q) \
					and not re.search(re.escape(f'"{q}"') + r"\s*(?:Counter|Token)", text) \
					and not re.search(r"treated as an? " + re.escape(f'"{q}"'), text):
				add("CHECK", "name", f'no card has "{q}" in its name')

	activated = []
	for s in sents:
		b = QUOTED.sub("N", s)
		b = re.sub(r"\([^)]*\)", "", b) if "(Quick Effect)" not in b else b
		if s.startswith("●"):
			continue
		if ":" in b or ";" in b:
			activated.append(s)
			head, _, tail = b.partition(";")
			if re.search(r"\btarget (?:up to |any number|\d|both|all|that|the |cards?|monsters?|as many)", head) and tail:
				if not re.search(r"\b(?:it|its|itself|them|their|that|those|these|this turn|both|each|the (?:first|second|other|target\w*)|"
				                 r"target(?:s|ed)?|whose|either)\b", tail) and not re.search(r"\bapply|activate|[Tt]arget(?:s|ed)", tail):
					add("CHECK", "target", f"the target is not used after the semicolon: {s[:110]}")
		m = re.match(r"(?:\([^)]*\) )?When ([^:]+): You can", b)
		if m and not WHEN_OK.search(m.group(1)):
			add("CHECK", "when", f'"When ... you can" misses the timing if something happens after it; "If" is usual: {s[:90]}')
	stays = ctype & MONSTER or ctype & 0xE0000  # Continuous, Equip, Field; other Spells/Traps are used up
	if activated and stays and not LIMIT.search(bare):
		add("CHECK", "limit", "an activated effect without a limit per turn")

	own = re.escape(name)
	if re.search(rf'except by (?:the|an) effects? of "{own}"', text) and \
			re.search(r"You can (?:\([^)]*\) )?(?:send|banish|Tribute|discard|return|destroy) this card[^.;]*;", text):
		add("CHECK", "cost", '"except by the effect of" itself does not cover this card\'s own cost; official cards write '
		                     '"to activate" for a cost')

	if corpus:
		for s in sents:
			for run in corpus.unusual(s, name):
				add("SEE", "wording", run)
	return out


# ------------------------------------------------------------------ text against script

def strip_lua(src: str) -> str:
	src = re.sub(r"--\[(=*)\[.*?\]\1\]", "", src, flags=re.S)
	return re.sub(r"--[^\n]*", "", src)


def check_script(name: str, text: str, src: str) -> list[tuple[str, str, str]]:
	out = []
	add = lambda level, code, msg: out.append((level, code, msg))
	text = plain_quotes(text)
	code, bare = strip_lua(src), QUOTED.sub("N", text)
	acts = [QUOTED.sub("N", s) for s in sentences(text)]

	says = any(re.search(r"(?:You can|you can|then|:|and|also|^●|^) ?(?:\([^)]*\) )?[Tt]arget (?:up to |any|\d|both|that|the |as many|cards?|monsters?)", s)
	           for s in acts)
	does = re.search(r"EFFECT_FLAG_CARD_TARGET|SelectTarget|SetTargetCard|SetTarget\(aux|CreateEquip|AddEquipProcedure|AddPersistentProcedure", code)
	if says and not does:
		add("CHECK", "script-target", "the text targets, the script does not")
	if not re.search(r"target", bare, re.I) and re.search(r"SelectTarget", code):
		add("CHECK", "script-target", "the script targets, the text does not say so")

	quick = "(Quick Effect)" in bare
	if quick and not re.search(r"TYPE_QUICK_|QUICK_O|QUICK_F|TYPE_ACTIVATE", code):
		add("CHECK", "script-quick", 'the text says "(Quick Effect)", the script has no Quick Effect')

	named = re.search(rf'You can only (?:use|activate)[^.]*per turn', bare)
	if named and "SetCountLimit" in code and not re.search(r"SetCountLimit\([^)]*,\s*(?:\{|id|[a-z])|EFFECT_COUNT_CODE|SetSPSummonOnce|RegisterFlagEffect|CreateVrains", code):
		add("CHECK", "script-limit", "the text has a limit by card name, the script limits each copy by itself")
	if re.search(r"SetCountLimit\([^)]*id", code) and not re.search(r"per turn|per Duel|per Chain|each turn|this turn|that turn|once per", bare, re.I):
		add("CHECK", "script-limit", "the script has a limit by card name, the text has none")

	trig = [s for s in acts if re.match(r"If [^:]+: You can", s)]
	if trig and re.search(r"EFFECT_TYPE_TRIGGER_O", code) and "EFFECT_FLAG_DELAY" not in code \
			and re.search(r"EVENT_(?:TO_GRAVE|SPSUMMON_SUCCESS|SUMMON_SUCCESS|DESTROYED|REMOVE|TO_HAND)", code):
		add("CHECK", "script-when", 'the text says "If ... you can", but the script can miss the timing (no EFFECT_FLAG_DELAY)')
	return out


# ------------------------------------------------------------------ commands

def find_script(card, dirs, index):
	for d in dirs:
		p = Path(d) / f"c{card.id}.lua"
		if p.is_file():
			return p
	got = index.get(card.id)
	return got[0] if got else None


def report(card, corpus, dirs, index):
	if card.type & NORMAL and not card.type & EFFECT or card.type & TOKEN or not card.desc.strip():
		return []
	found = check_text(card.name, card.desc, corpus, card.type)
	path = find_script(card, dirs, index)
	if path:
		found += check_script(card.name, card.desc, C.read_text(path))
	return found


ORDER = {"FIX": 0, "CHECK": 1, "SEE": 2}


def show(name, found, corpus, md=False, near=True):
	found = sorted(found, key=lambda f: ORDER[f[0]])
	print(f"### {name}" if md else f"== {name}")
	if not found:
		print("- nothing found" if md else "  nothing found")
	for level, code, msg in found:
		msg_out = f"no official card has: {msg}" if code == "wording" else msg
		print(f"- **{level}** ({code}) {msg_out}" if md else f"  {level:5} {code:13} {msg_out}")
		if code == "wording" and near and corpus:
			hit = corpus.nearest(msg, name)
			if hit:
				print(f"  - nearest: {hit[0]}: {hit[1][:220]}" if md else f"{'':21}nearest: {hit[0]}: {hit[1][:220]}")
	print()


def main() -> int:
	ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	sub = ap.add_subparsers(dest="cmd", required=True)
	p = sub.add_parser("card")
	p.add_argument("card", nargs="+")
	p.add_argument("--db")
	p.add_argument("--scripts")
	p = sub.add_parser("db")
	p.add_argument("path", nargs="+")
	p.add_argument("--scripts")
	p.add_argument("--md", action="store_true")
	p.add_argument("--base", help="folder with the earlier databases: check only new or changed texts")
	p.add_argument("--no-near", action="store_true", help="leave out the nearest official sentence (faster)")
	p = sub.add_parser("text")
	p.add_argument("text")
	p.add_argument("--name", default="")
	p = sub.add_parser("measure")
	p.add_argument("--since", type=int, default=2022)
	a = ap.parse_args()

	extra = [a.db] if getattr(a, "db", None) else list(getattr(a, "path", []) or [])
	for x in extra:
		if not Path(x).exists():
			sys.exit(f"not found: {x}")
	siblings = sorted(C.WORKSPACE.glob("ZedjaCustomCards")) if a.cmd in ("card", "text") else []
	cards = C.load_cards(extra + [str(s) for s in siblings])
	corpus = Corpus(cards)
	if len(corpus.sents) < 1000:
		sys.exit("the official databases are missing: put a BabelCDB folder beside CardScripts or set EDOPRO_CDB")
	index = C.script_index()
	dirs = [a.scripts] if getattr(a, "scripts", None) else []
	for x in extra + [str(s) for s in siblings]:
		x = Path(x)
		dirs.append((x if x.is_dir() else x.parent) / "script")

	if a.cmd == "text":
		show(a.name or "draft", check_text(a.name, a.text, corpus), corpus)
	elif a.cmd == "card":
		got = C.resolve_cards(" ".join(a.card), cards)
		if not got:
			sys.exit("no card found")
		if len(got) > 10:
			sys.exit(f"{len(got)} cards have that in their name; be more exact")
		for c in {(c.name, c.desc): c for c in got}.values():
			show(c.name, report(c, corpus, dirs, index), corpus)
	elif a.cmd == "db":
		files = {f.name for x in a.path for f in ([Path(x)] if Path(x).is_file() else Path(x).glob("*.cdb"))}
		total, checked = Counter(), 0
		old = set()
		for f in Path(a.base).glob("*.cdb") if a.base else ():
			con = sqlite3.connect(f"file:{f}?mode=ro", uri=True)
			old |= {(f.name, *row) for row in con.execute('select id,name,"desc" from texts')}
			con.close()
		for copies in cards.values():
			for c in copies:
				if c.db in files and (c.db, c.id, c.name, c.desc) not in old:
					checked += 1
					found = report(c, corpus, dirs, index)
					total.update(f[0] for f in found)
					if found:
						show(c.name, found, corpus, a.md, not a.no_near)
		print(f"{checked} texts checked: FIX {total['FIX']}, CHECK {total['CHECK']}, SEE {total['SEE']}")
		return 1 if total["FIX"] else 0
	else:
		base = json.loads((SKILLS / "yugioh-archetype-design/tools/baseline.json").read_text())
		recent = {i for x in base["archetypes"] if x["debut"][:4] >= str(a.since) for i in x["ids"]}
		n, hits, sample = 0, Counter(), defaultdict(list)
		for copies in cards.values():
			c = copies[0]
			if not is_official(c) or c.alias or not (c.ot & 0x2):
				continue
			if c.id not in recent:
				continue
			n += 1
			for lc in {(f[0], f[1]) for f in report(c, corpus, dirs, index)}:
				hits[lc] += 1
				sample[lc].append(c.name)
		print(f"{n} official cards of archetypes that began in {a.since} or later")
		for (level, code), k in sorted(hits.items(), key=lambda x: (ORDER[x[0][0]], -x[1])):
			print(f"  {level:5} {code:14} {k:5}  {100 * k / n:5.1f}%  e.g. {'; '.join(sample[(level, code)][::max(1, k // 5)][:6])}")
	return 0


if __name__ == "__main__":
	sys.exit(main())
