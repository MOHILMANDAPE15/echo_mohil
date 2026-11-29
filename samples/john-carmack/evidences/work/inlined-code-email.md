# John Carmack on Inlined Code (2007 email with 2014 preamble)

Source ID: s01; author: John Carmack; target attribution: Carmack's own internal email and later preamble, hosted on Jonathan Blow's site.
Account type: self_statement.
Date/context: 2007-03-13; Internal id Software email on code organization (Mar 13 2007), republished with a Sep 26 2014 preamble; retrieved: 2026-11-30.
URL/locator: http://number-none.com/blow/john_carmack_on_inlined_code.html

Carmack compares three code layouts and recommends keeping minor operations inline, as commented blocks inside one large function, when they run in a fixed sequence. Functions called from only one place should usually be inlined; functions called from many places should be consolidated. He argues most bugs come from execution state not matching what the programmer expects, and that partial-update shortcuts and calling functions in unexpected circumstances cause many of them. He prefers doing an operation and then inhibiting or ignoring the result over conditionally skipping work, because skipped work often skips needed state updates, and he values consistent execution paths and frame times over average speed. He found copy-pasted code a frequent source of subtle bugs. He cites the Saab Gripen flight-software rules (relayed from Henry Spencer) and his own trial of inlining Armadillo Aerospace flight code, which exposed variables set multiple times, while warning not to copy aerospace's slow pace wholesale. Short quotes: "Minimize control flow complexity and area under ifs" (summary list). 2014 preamble: he is now more favorable to pure functional style; "The real enemy addressed by inlining is unexpected dependency and mutation of state." He recounts a one-frame input latency bug that nearly shipped in Doom 3 BFG.

Independence/confidence/conflicts: independence chain `carmack-inlined-code-email`. Short quotes kept under 15 words; the rest is paraphrase.
Media access: Text read via web fetch; quotes reported by fetch tool, checked for length only.
