"""The import tool for European School S6-S7 revision sheets (docs/EURSC_MATHS_S6_S7_LESSONS_PLAN.md, sections 4
and 15). `scripts/eursc_maths67_import.py` is the command; this package holds its parts:

* `dom`      a small HTML tree on the standard library's parser;
* `mathml`   the sheets' maths (MathJax's assistive MathML) back to TeX, and the round trip through MathJax in Node
             (`tex2mml.js`);
* `figures`  the sheets' SMIL animations slimmed, with a numeric frame check;
* `sheet`    a sheet and its solutions sheet read into ideas, figures, questions and solutions;
* `draft`    the draft lesson pages, figures, MCQ stubs and formula list the tool writes.

`sample/` holds a made-up sheet pair in the sheets' structure, typeset by MathJax (`typeset.js`), for the smoke.
"""
