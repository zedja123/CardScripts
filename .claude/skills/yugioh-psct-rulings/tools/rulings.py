#!/usr/bin/env python3
"""Look up official card texts, FAQ notes and Q&A rulings.

Source: YGOResources (db.ygoresources.com), a copy of Konami's card database with English
translations of the Japanese (OCG) FAQ and Q&A. Answers are cached on disk; only what a question
needs is requested, as the site asks of its users.

Commands:
  card  NAME|PASSCODE ...          official text (English), FAQ notes, number of Q&As
  qa    NAME|PASSCODE|TAG ...      Q&As that involve ALL the given cards and tags
  qa    ID ...                     whole Q&As by number, written #6417
  tags  [REGEX]                    topics of the Q&As, with counts ("Damage Step", "Costs", ...)

Options of qa:
  --grep REGEX    keep Q&As whose question, answer or note matches
  --limit N       Q&As to read (default 12, newest first)
  --brief         question titles only

A tag is written with a leading "@": @"Damage Step", @"Conjunction Success".

Examples:
  rulings.py card "Ash Blossom & Joyous Spring"
  rulings.py qa "Skill Drain" "Forbidden Chalice"
  rulings.py qa "Infinite Impermanence" --grep "face-down"
  rulings.py qa @"Activation Legality" @"Costs" --brief
  rulings.py qa '#19471'
"""
from __future__ import annotations

import argparse
import json
import os
import re
import signal
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "edopro-card-scripting" / "tools"))
import common as C  # noqa: E402

BASE = "https://db.ygoresources.com"
CACHE = Path(os.environ.get("YGO_RULINGS_CACHE", Path.home() / ".cache" / "yugioh-rulings"))
DAY = 86400


# ---------------------------------------------------------------- download and cache

def request(path: str):
	req = urllib.request.Request(BASE + path, headers={"User-Agent": "Mozilla/5.0"})
	with urllib.request.urlopen(req, timeout=60) as r:
		return json.load(r), r.headers.get("X-Cache-Revision")


def cache_file(path: str) -> Path:
	return CACHE / (path.strip("/") + ".json")


def leaves(tree, prefix=""):
	"""Paths named by a manifest answer ({"data": {"card": {"4007": 1}}} -> /data/card/4007)."""
	for key, value in tree.items():
		if isinstance(value, dict):
			yield from leaves(value, f"{prefix}/{key}")
		else:
			yield f"{prefix}/{key}"


def refresh_cache() -> None:
	"""Once a day, ask which paths changed since the cached revision and forget those."""
	state = CACHE / "state.json"
	if not state.is_file():
		return
	saved = json.loads(state.read_text())
	if time.time() - saved["checked"] < DAY:
		return
	try:
		changed, revision = request(f"/manifest/{saved['revision']}")
	except (urllib.error.URLError, TimeoutError) as err:
		print(f"note: could not check for changes ({err}); using the cached copies", file=sys.stderr)
		return
	for path in leaves(changed):
		cache_file(path).unlink(missing_ok=True)
	state.write_text(json.dumps({"revision": revision or saved["revision"], "checked": time.time()}))


def get(path: str):
	"""The JSON at `path`, or None when the site has no such entry."""
	file = cache_file(path)
	if file.is_file():
		return json.loads(file.read_text(encoding="utf-8"))
	try:
		data, revision = request(path)
	except urllib.error.HTTPError as err:
		if err.code == 404:
			return None
		sys.exit(f"rulings.py: {BASE}{path} answered {err.code}")
	except (urllib.error.URLError, TimeoutError) as err:
		sys.exit(f"rulings.py: {BASE} cannot be reached ({err}). Say so in the answer; do not guess a ruling.")
	file.parent.mkdir(parents=True, exist_ok=True)
	file.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
	state = CACHE / "state.json"
	if revision and not state.is_file():
		state.write_text(json.dumps({"revision": revision, "checked": time.time()}))
	time.sleep(0.15)
	return data


# ---------------------------------------------------------------- names

def name_index() -> dict[str, list[int]]:
	return get("/data/idx/card/name/en") or {}


def find_card(arg: str) -> int:
	"""Konami's card number for a name or passcode."""
	name = arg
	if arg.isdigit():
		if C.is_custom_passcode(int(arg)):
			sys.exit(f"rulings.py: {arg} is a custom card and has no official rulings; "
			         "look for official cards with the same wording (cdb.py analogs)")
		local = C.load_cards().get(int(arg))
		if not local:
			sys.exit(f"rulings.py: passcode {arg} is not in the card databases")
		name = local[0].name
	index = name_index()
	folded = {k.casefold(): v for k, v in index.items()}
	ids = folded.get(name.casefold())
	if not ids:
		near = [k for k in index if name.casefold() in k.casefold()]

		def closeness(found):
			# Whole words first, then short names
			return not re.search(rf"\b{re.escape(name)}\b", found, re.I), len(found)

		if len(near) != 1:
			sys.exit(f"rulings.py: no card named {name!r}" +
			         (". Did you mean: " + "; ".join(sorted(near, key=closeness)[:12]) if near else ""))
		ids = index[near[0]]
	# Negative numbers are other uses of the name (Skill Cards)
	return max(ids)


def readable(text: str, names: dict[int, str]) -> str:
	return re.sub(r"<<(-?\d+)>>", lambda m: f'"{names.get(int(m[1]), "card " + m[1])}"', text or "")


# ---------------------------------------------------------------- commands

def cmd_card(args) -> None:
	names = {i: k for k, v in name_index().items() for i in v}
	for arg in args.cards:
		cid = find_card(arg)
		data = get(f"/data/card/{cid}")
		if data is None:
			sys.exit(f"rulings.py: no data for card {cid}")
		card = data["cardData"].get("en") or data["cardData"].get("ae") or data["cardData"].get("ja")
		print("=" * 100)
		print(f"{card['name']}   [Konami number {cid}; {BASE}/card#{cid}]")
		if "en" not in data["cardData"]:
			print("  No TCG text: this card is not released in the TCG, or not yet.")
		if card.get("pendulumEffectText"):
			print("  [Pendulum Effect]", card["pendulumEffectText"])
		print("  " + card.get("effectText", "").replace("\n", "\n  "))
		faq = data.get("faqData") or {}
		dates = {k: v.get("date") for k, v in (faq.get("meta") or {}).items()}
		if faq.get("entries"):
			print(f"\n  FAQ notes (OCG; dates {dates}):")
		for number, notes in sorted((faq.get("entries") or {}).items(), key=lambda x: float(x[0])):
			for note in notes:
				text = note.get("en") or (note.get("ja", "") + "   [Japanese only]")
				print(f"  - [{number}] {readable(text, names)}")
		print(f"\n  Q&As that name this card: {len(data.get('qaIndex') or [])}")


def tag_ids(tags: dict, name: str) -> list[int]:
	for prefix in ("k:", "o:"):
		if prefix + name in tags:
			return tags[prefix + name]
	near = [t[2:] for t in tags if name.casefold() in t.casefold()]
	if len(near) == 1:
		return tag_ids(tags, near[0])
	sys.exit(f"rulings.py: no tag {name!r}" + (". Did you mean: " + "; ".join(near) if near else ""))


def show_qa(number: int, data: dict, names: dict[int, str], brief: bool) -> None:
	entry = data["qaData"].get("en")
	ja = data["qaData"].get("ja") or {}
	text = entry or ja
	date = (ja.get("thisSrc") or text.get("thisSrc") or {}).get("date", "?")
	print(f"\n#{number}  {date}  {BASE}/qa#{number}" + ("" if entry else "  [Japanese only]"))
	notes = data.get("notes") or {}
	for note in notes.get("precedent", []):
		print(f"  PRECEDENT: {note['body'].strip()}")
	for note in notes.get("invalid_tcg", []):
		print(f"  MAY DIFFER IN THE TCG: {note['body'].strip()}")
	if not ja:
		print("  NO JAPANESE ORIGINAL in the data: probably withdrawn by Konami, weaker evidence.")
	if entry and entry.get("translationStatus") == "outdated":
		print("  The English text is older than the Japanese one.")
	question = readable(text.get("question") or text.get("title"), names)
	if brief:
		print("  " + readable(text.get("title") or question, names)[:300].replace("\n", " "))
		return
	print("  Q: " + question.replace("\n", "\n     "))
	print("  A: " + readable(text.get("answer"), names).replace("\n", "\n     "))


def cmd_qa(args) -> None:
	names = {i: k for k, v in name_index().items() for i in v}
	numbers = [int(a[1:]) for a in args.terms if re.fullmatch(r"#\d+", a)]
	terms = [a for a in args.terms if not re.fullmatch(r"#\d+", a)]
	for number in numbers:
		data = get(f"/data/qa/{number}")
		if data is None:
			print(f"#{number}: no such Q&A")
		else:
			show_qa(number, data, names, args.brief)
	if not terms:
		return
	found = None
	for term in terms:
		if term.startswith("@"):
			ids = set(tag_ids(get("/data/idx/qa/tags"), term[1:]))
		else:
			ids = set((get(f"/data/card/{find_card(term)}") or {}).get("qaIndex") or [])
		found = ids if found is None else found & ids
	ordered = sorted(found, reverse=True)
	print(f"{len(ordered)} Q&A(s) involve all of: {', '.join(terms)}")
	shown = 0
	for read, number in enumerate(ordered):
		if (args.grep and read >= args.scan) or shown >= args.limit:
			print(f"\n... {len(ordered) - read} more not read (--limit, --scan)")
			break
		data = get(f"/data/qa/{number}")
		if data is None:
			continue
		if args.grep:
			whole = readable(json.dumps([data["qaData"], data.get("notes")], ensure_ascii=False), names)
			if not re.search(args.grep, whole, re.I):
				continue
		show_qa(number, data, names, args.brief)
		shown += 1
	if args.grep and not shown:
		print("none of the Q&As read matches the pattern")


def cmd_tags(args) -> None:
	tags = get("/data/idx/qa/tags")
	for tag, ids in sorted(tags.items(), key=lambda x: x[0].casefold()):
		if not args.regex or re.search(args.regex, tag, re.I):
			print(f"{len(ids):6}  @{tag[2:]}")


def main() -> None:
	signal.signal(signal.SIGPIPE, signal.SIG_DFL)
	parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	sub = parser.add_subparsers(dest="command", required=True)
	p = sub.add_parser("card", help="text, FAQ notes and number of Q&As")
	p.add_argument("cards", nargs="+")
	p.set_defaults(func=cmd_card)
	p = sub.add_parser("qa", help="Q&As that involve all the given cards and @tags, or #numbers")
	p.add_argument("terms", nargs="+")
	p.add_argument("--grep")
	p.add_argument("--limit", type=int, default=12)
	p.add_argument("--scan", type=int, default=60, help="with --grep: Q&As to download at most (default 60)")
	p.add_argument("--brief", action="store_true")
	p.set_defaults(func=cmd_qa)
	p = sub.add_parser("tags", help="topics, with the number of Q&As")
	p.add_argument("regex", nargs="?")
	p.set_defaults(func=cmd_tags)
	args = parser.parse_args()
	refresh_cache()
	args.func(args)


if __name__ == "__main__":
	main()
