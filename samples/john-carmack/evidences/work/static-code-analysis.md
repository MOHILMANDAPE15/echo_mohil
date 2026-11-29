# In-Depth: Static Code Analysis

Source ID: s03; author: John Carmack; target attribution: Carmack's own article, reprinted by Gamasutra/Game Developer 2011-12-27.
Account type: self_statement.
Date/context: 2011-12-24; Essay on running Coverity, /analyze, PVS-Studio and PC-Lint over id Software code; retrieved: 2026-11-30.
URL/locator: https://www.gamedeveloper.com/programming/in-depth-static-code-analysis

Carmack reports that even a codebase he thought clean had many serious errors, some tied to past debugging sessions, and new ones appeared whenever analysis was off or tools updated; many came from later changes breaking earlier assumptions. He made /analyze the default for 360 builds and found each tool caught different things. Conclusions: admit your code has errors; human review and exhortations to write better code are not enough ("Automation is necessary."); not using static analysis is irresponsible ("It is irresponsible to not use it."). NULL pointers were the biggest problem because one value is both a flag and an address; prefer references and check NULL where pointers become references. Printf format strings were the second biggest problem, solved by annotations. Code size correlates with error rate ("Shrink your important code."); concurrency is dangerous; large multi-programmer projects need more discipline than quick personal code.

Independence/confidence/conflicts: independence chain `carmack-static-analysis-article`. Short quotes kept under 15 words; the rest is paraphrase.
Media access: Text read via web fetch.
