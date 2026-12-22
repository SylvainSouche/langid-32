#!/usr/bin/env python3
"""Words and inflected forms of the official Montenegrin spelling dictionary, one per line.

Source: Pravopis crnogorskoga jezika i rjecnik crnogorskoga jezika, Ministry of Education and Science,
Podgorica 2009 (PDF). Only the dictionary part is read. It is selective: a word it lists is Montenegrin,
a word it lacks proves nothing (sutra and vazduh are not in it).
Input: the text of `pdftotext <pdf> -` (reading order, without -layout).
"""
import re, sys

WORD = re.compile(r"[^\W\d_]+")
# Grammar labels, not entries.
LABELS = set("gen dat vok instr nom lok akuz jed mn odr neodr vid prez gl pril sad proš im skr hipok top riječ zamj zamjenica "
             "lat engl fr njem tal opšta imp aor imperf rad trp komp br m ž s r v pridj uzv vezn predl part".split())


def main():
    text = sys.stdin.read()
    text = text[text.rindex("DRUGI DIO: PRAVOPISNI RJEČNIK"):]
    words = set()
    for line in text.replace("\f", "\n").split("\n"):
        line = re.sub(r"\(skr\.[^)]*\)?|\b[\w.]+\.(?=\s|$|\))", " ", line)   # abbreviations and their expansion
        words |= {w for w in WORD.findall(line) if len(w) >= 2 and w.islower() and w not in LABELS}
    print("\n".join(sorted(words)))


if __name__ == "__main__":
    main()
