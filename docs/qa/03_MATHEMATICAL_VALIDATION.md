# Independent validation

backend/test_oracle.py implements a two-row dynamic program without RapidFuzz. Exhaustive ordered pairs of 30 nonempty binary-token sequences (length 1–4) against 31 outputs including empty give 930 comparisons of minimum cost, alignment reconstruction and code-point CER. Ambiguous edits use cost, not a prescribed alignment. All passed.

|Case|Verified outcome|
|---|---|
|Exact / one substitution in two|0 / 50%|
|One deletion from three / one insertion into two|33⅓% / 50%|
|All deleted / three insertions after one|100% / 300%|
|Repeated go, one removed|33⅓%|
|Blank or both blank reference|No score|
|Hindi, Marathi and code-mix single substitution|25% each|
|Deleted not|20% plus flag|
|cat → cut, abc → ab or abcd, abc → xyz|CER ⅓, ⅓, ⅓, 1|
|कि → क|CER ½, grapheme rate 1|
|RTF 2/10 and 10/5|0.2 and 2|
|1/2 + 1/8 errors|micro 20%, macro 31.25%|
|10% → 15%|+5 points, +50% relative, zero baseline undefined|

Normalized scores use NFC, case folding, whitespace collapse, optional punctuation and decimal digit folding and configured filler removal. Raw CER includes spaces and combining marks. Script cases include nukta, join-sensitive conjuncts and zero width. No general equivalence of grouped numbers, currency, words and native scripts. Critical signs are checked separately even when punctuation normalization collapses a sign. Counts are review flags and can overlap. Low WER does not rule out a critical mismatch.

At 20% inclusive, the ordered 3/5/11/18/25/40% sequence passes 15 dB and fails 10 dB. Separate fixtures cover exact limit, never failing, initial failure, gaps and later recovery. WER is the only configured constraint. Missing observations are explicitly uncertain. No paid recognition claims follow from text tests. See evidence/validation.json.
