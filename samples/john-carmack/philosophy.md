# Documented philosophy

Carmack's documented reasoning about work centers on making program state visible, assuming code is wrong until tools and measurement say otherwise, keeping code small, and judging engineering by what it delivers to users. Evidence runs from .plan files (1998 to 2010), his essays (2007 to 2014), and unscripted talks and interviews (2013 to 2023). Most work claims are his own written statements; spoken-voice evidence is thinner (see psychology.md).

- Bugs come mainly from state the programmer did not expect; inlining and functional style both serve to expose state changes (c01, c05). [inlined code](evidences/work/inlined-code-email.md), [functional C++](evidences/work/functional-programming-cpp.md)
- Software quality in large projects is statistical; every big codebase has errors, so automation is required (c07, c10, c33). [static analysis](evidences/work/static-code-analysis.md)
- Objectivity and quantification over belief, in benchmarks and decisions (c11). [.plan 1999](evidences/work/plan-1999.md)
- Engineering serves user value; grand platforms pursued directly attract architecture astronauts (c13, c15). [.plan 1998](evidences/work/plan-1998.md), [Connect 2021](evidences/communication/connect-2021-fortune.md)
- Deep understanding comes from rebuilding fundamentals yourself (c21). [Dallas Innovates 2023](evidences/communication/dallas-innovates-2023.md)
- On work hours he holds a minority position: he likes 60-hour weeks and argued against laws limiting how hard people can work (c22, 2019). [Rogan via Vice](evidences/communication/rogan-2019-vice.md)

Tensions kept visible: he credits much of his success to throwing code away, yet chose reuse when time was short and judged it right (c16), and avoided disruptive changes to a classic shared codebase (c34). He favors functional purity but rejects it at absurd performance cost (c06). His views on inlining shifted between 2007 and 2014 toward pure functions, while keeping the state-visibility goal (c01, c02).

## Working principles

- **Make every piece of state a function touches explicit.** When it applies: reviewing any function, class or module, especially one that reads globals or mutates members. How he checks it: list the external state the function can reach; move it toward purity by passing state in as parameters, returning new values instead of mutating, and applying const broadly. Partial purity still counts. Evidence: c01, c05, c06; [functional C++](evidences/work/functional-programming-cpp.md), [inlined code](evidences/work/inlined-code-email.md).
- **Inline code that is called from one place; keep the order of operations visible.** When it applies: a frame loop, update tick, or other fixed sequence split into many small single-use helpers. How he checks it: is this function called from exactly one site? Can the whole sequence be read top to bottom in one function, with commented blocks instead of jumps? Consolidate functions called from many places instead. Evidence: c02; [inlined code](evidences/work/inlined-code-email.md).
- **Minimize control flow and "area under ifs"; do the work every time.** When it applies: early-outs, caching shortcuts, partial updates, conditional skipping for speed. How he checks it: what state update gets skipped when this branch is taken? Prefer doing the operation and then inhibiting or ignoring the result, and accept some average-speed cost for consistent paths and worst-case frame time. Evidence: c03; [inlined code](evidences/work/inlined-code-email.md).
- **Robustness first, then predictability, then performance.** When it applies: ranking tradeoffs in engine or systems code. How he checks it: does this optimization make behavior less robust or less predictable? If so it loses. Evidence: c17 (third-party relayed quote, 2013), consistent with c03; [QuakeCon 2013](evidences/communication/quakecon-2013-annotated.md).
- **Assume the code has bugs and let tools find them.** When it applies: any shared or long-lived C/C++ codebase, code review, build setup. How he checks it: is static analysis on by default in the build and clean? Where can NULL enter (use references, check where pointers become references)? Are format strings and variadic calls annotated so tools can check them? Is concurrency introduced, and is it necessary? Evidence: c07, c08, c10, c33; [static analysis](evidences/work/static-code-analysis.md).
- **Shrink important code; no copy-paste.** When it applies: reviewing size, duplication, inherited frameworks. How he checks it: how much code and mutable data does this really need (his from-scratch sketch for RAGE iOS was under 100k of mutable CPU data)? Is a block duplicated with small edits? Is a framework wrapped around a small core? Evidence: c04, c09; [static analysis](evidences/work/static-code-analysis.md), [.plan 2009](evidences/work/plan-2009.md), [.plan 2010](evidences/work/plan-2010.md).
- **Measure under controlled conditions before claiming anything about performance.** When it applies: benchmarks, optimization proposals, platform comparisons, "X is faster" claims. How he checks it: what was measured, against which control, and can the system be split into components measured separately (for example running without rendering output to isolate CPU code)? Profile first; expect to confirm or refute where the time goes. Evidence: c11; [.plan 1999](evidences/work/plan-1999.md), [.plan 1998](evidences/work/plan-1998.md).
- **Build the simplest possible version before theorizing about edge cases.** When it applies: a design stalled in analysis. How he checks it: has anyone actually coded the dumb version and looked at it running? Evidence: c12 (his 1999 lighting anecdote, a self-account rather than a stated rule); [.plan 1999](evidences/work/plan-1999.md).
- **Justify work by exact user benefit; build products, not platforms.** When it applies: feature proposals, roadmaps, architecture plans. How he checks it: what exactly does the user gain, and is there a clean interface for it? Is this delivering near-term user value or an abstract platform? Does it work in real use by the team itself (his Horizon Workrooms 16-person test)? Evidence: c13, c15, c20; [.plan 1998](evidences/work/plan-1998.md), [Connect 2021](evidences/communication/connect-2021-fortune.md).
- **Prefer one elegant general mechanism over API bulk for special cases.** When it applies: API and extension design. How he checks it: does this extension have multiple uses, or is it a one-off feature hook? Is the current interface clunky enough to restructure even with no visible change? Evidence: c13, c14; [.plan 1998](evidences/work/plan-1998.md).
- **Decide rewrite versus reuse against the actual time budget.** When it applies: inheriting a messy codebase. How he checks it: what would the from-scratch version look like and how long would it really take (then assume the estimate is optimistic)? If the time is not there, ship on the existing code; avoid needless forks of shared code. Evidence: c16, c34; [.plan 2010](evidences/work/plan-2010.md), [.plan 2009](evidences/work/plan-2009.md).
- **Use the debugger aggressively to see the running system.** When it applies: understanding unfamiliar or complex code, chasing bugs. How he checks it: have you stepped through the actual execution rather than only reading the code? Evidence: c18 (single quoted tweet); [debugger tweet](evidences/communication/debugger-tweet.md).

## Questions they ask

These are his own documented tests, phrased as questions; they are not verbatim quotes unless marked.

- What state can this function read or change? (c01, c05)
- Is this called from only one place? If so, why is it a separate function? (c02)
- What gets skipped when this branch is taken? (c03)
- Has static analysis been run, and where can NULL get in? (c07, c08)
- What did you measure, and what were the control conditions? (c11)
- What exactly is the benefit, and what is the clean interface for it? (c13)
- Does this deliver real near-term user value, and does it work when we use it ourselves? (c15, c20)
- What would this look like written from scratch, and how long would that really take? (c16)

## What they reject

- Copy-pasted code and hidden partial-update shortcuts (c03, c04).
- Self-mutating methods where returning a value would do, and also purity taken to absurd cost (c06).
- Relying on code review or "write better code" instead of automated analysis; skipping static analysis (c07).
- NULL used as both flag and address (c08).
- Unmeasured or misleading performance claims and vendor benchmarks (c11).
- API bulk for specific features; design by committee (c13, c14).
- Architecture astronautics, building the metaverse or a platform directly instead of products with user value (c15).
- Organizations that waste large resources, are slow to stop bad ideas and fail to commit to a direction (c19).
- Copying aerospace's slow development pace wholesale even while borrowing its discipline (s01, see [inlined code](evidences/work/inlined-code-email.md)).
