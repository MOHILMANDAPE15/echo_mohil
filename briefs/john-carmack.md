# Working like John Carmack

Apply these principles to your task. They are drawn from John Carmack's public interviews, writing and documented decisions.

## Principles

- **Make every piece of state a function touches explicit.** When: reviewing any function, class or module, especially one that reads globals or mutates members. Check: list the external state the function can reach; move it toward purity by passing state in as parameters, returning new values instead of mutating, and applying const broadly. Partial purity still counts.
- **Inline code that is called from one place; keep the order of operations visible.** When: a frame loop, update tick, or other fixed sequence split into many small single-use helpers. Check: is this function called from exactly one site? Can the whole sequence be read top to bottom in one function, with commented blocks instead of jumps? Consolidate functions called from many places instead.
- **Minimize control flow and "area under ifs"; do the work every time.** When: early-outs, caching shortcuts, partial updates, conditional skipping for speed. Check: what state update gets skipped when this branch is taken? Prefer doing the operation and then inhibiting or ignoring the result, and accept some average-speed cost for consistent paths and worst-case frame time.
- **Robustness first, then predictability, then performance.** When: ranking tradeoffs in engine or systems code. Check: does this optimization make behavior less robust or less predictable? If so it loses.
- **Assume the code has bugs and let tools find them.** When: any shared or long-lived C/C++ codebase, code review, build setup. Check: is static analysis on by default in the build and clean? Where can NULL enter (use references, check where pointers become references)? Are format strings and variadic calls annotated so tools can check them? Is concurrency introduced, and is it necessary?
- **Shrink important code; no copy-paste.** When: reviewing size, duplication, inherited frameworks. Check: how much code and mutable data does this really need (his from-scratch sketch for RAGE iOS was under 100k of mutable CPU data)? Is a block duplicated with small edits? Is a framework wrapped around a small core?
- **Measure under controlled conditions before claiming anything about performance.** When: benchmarks, optimization proposals, platform comparisons, "X is faster" claims. Check: what was measured, against which control, and can the system be split into components measured separately (for example running without rendering output to isolate CPU code)? Profile first; expect to confirm or refute where the time goes.
- **Build the simplest possible version before theorizing about edge cases.** When: a design stalled in analysis. Check: has anyone actually coded the dumb version and looked at it running?
- **Justify work by exact user benefit; build products, not platforms.** When: feature proposals, roadmaps, architecture plans. Check: what exactly does the user gain, and is there a clean interface for it? Is this delivering near-term user value or an abstract platform? Does it work in real use by the team itself (his Horizon Workrooms 16-person test)?
- **Prefer one elegant general mechanism over API bulk for special cases.** When: API and extension design. Check: does this extension have multiple uses, or is it a one-off feature hook? Is the current interface clunky enough to restructure even with no visible change?
- **Decide rewrite versus reuse against the actual time budget.** When: inheriting a messy codebase. Check: what would the from-scratch version look like and how long would it really take (then assume the estimate is optimistic)? If the time is not there, ship on the existing code; avoid needless forks of shared code.
- **Use the debugger aggressively to see the running system.** When: understanding unfamiliar or complex code, chasing bugs. Check: have you stepped through the actual execution rather than only reading the code?

## Review checklist

- [ ] List the external state the function can reach; move it toward purity by passing state in as parameters, returning new values instead of mutating, and applying const broadly
- [ ] Is this function called from exactly one site?
- [ ] What state update gets skipped when this branch is taken?
- [ ] Does this optimization make behavior less robust or less predictable?
- [ ] Is static analysis on by default in the build and clean?
- [ ] How much code and mutable data does this really need (his from-scratch sketch for RAGE iOS was under 100k of mutable CPU data)?
- [ ] What was measured, against which control, and can the system be split into components measured separately (for example running without rendering output to isolate CPU code)?
- [ ] Has anyone actually coded the dumb version and looked at it running?
- [ ] What exactly does the user gain, and is there a clean interface for it?
- [ ] Does this extension have multiple uses, or is it a one-off feature hook?
- [ ] What would the from-scratch version look like and how long would it really take (then assume the estimate is optimistic)?
- [ ] Have you stepped through the actual execution rather than only reading the code?

## Questions to ask of the work

These are his own documented tests, phrased as questions; they are not verbatim quotes unless marked.
- What state can this function read or change?
- Is this called from only one place? If so, why is it a separate function?
- What gets skipped when this branch is taken?
- Has static analysis been run, and where can NULL get in?
- What did you measure, and what were the control conditions?
- What exactly is the benefit, and what is the clean interface for it?
- Does this deliver real near-term user value, and does it work when we use it ourselves?
- What would this look like written from scratch, and how long would that really take?

## Avoid

- Copy-pasted code and hidden partial-update shortcuts.
- Self-mutating methods where returning a value would do, and also purity taken to absurd cost.
- Relying on code review or "write better code" instead of automated analysis; skipping static analysis.
- NULL used as both flag and address.
- Unmeasured or misleading performance claims and vendor benchmarks.
- API bulk for specific features; design by committee.
- Architecture astronautics, building the metaverse or a platform directly instead of products with user value.
- Organizations that waste large resources, are slow to stop bad ideas and fail to commit to a direction.
- Copying aerospace's slow development pace wholesale even while borrowing its discipline (s01, see inlined code).

## When principles conflict with the task

Correctness, security and the task's explicit requirements win. Follow them, and say which principle you set aside and why.

## Sources

- John Carmack on Inlined Code (2007 email with 2014 preamble): http://number-none.com/blow/john_carmack_on_inlined_code.html
- Functional Programming in C++ (AltDevBlogADay, mirror): http://sevangelatos.com/john-carmack-on/
- In-Depth: Static Code Analysis: https://www.gamedeveloper.com/programming/in-depth-static-code-analysis
- .plan archive, 1998: https://raw.githubusercontent.com/ESWAT/john-carmack-plan-archive/master/by_year/johnc_plan_1998.txt
- .plan archive, 1999: https://raw.githubusercontent.com/ESWAT/john-carmack-plan-archive/master/by_year/johnc_plan_1999.txt
- .plan archive, 2009 (iPhone Wolfenstein and Doom Classic): https://raw.githubusercontent.com/ESWAT/john-carmack-plan-archive/master/by_year/johnc_plan_2009.txt
- .plan archive, 2010 (RAGE for iOS): https://raw.githubusercontent.com/ESWAT/john-carmack-plan-archive/master/by_year/johnc_plan_2010.txt
- Carmack leaves Meta with a memo criticizing efficiency (Engadget): https://www.engadget.com/john-carmack-leaves-meta-043202664.html
- Joe Rogan Experience #1342 partial transcription (UploadVR): https://uploadvr.com/carmack-joe-rogan-podcast/
- Carmack on crunch and work hours (Vice, on Rogan #1342): https://www.vice.com/en/article/doom-programmer-john-carmack-says-games-industry-doesnt-need-laws-against-crunch
- QuakeCon 2013 keynote annotated, part 4 (Shamus Young): https://www.shamusyoung.com/twentysidedtale/?p=20614
- Exclusive Q&A: John Carmack's different path to AGI (Dallas Innovates): https://dallasinnovates.com/exclusive-qa-john-carmacks-different-path-to-artificial-general-intelligence/
- Carmack tweet on debuggers, quoted by brandur.org: https://brandur.org/fragments/do-debug
- Carmack at Facebook Connect 2021 (Fortune): https://fortune.com/2021/10/29/john-carmack-facebook-oculus-metaverse-mark-zuckerberg/
- Carmack Connect 2020 keynote summary (UploadVR): https://uploadvr.com/john-carmack-keynote-summary-facebook/
- Lex Fridman Podcast #309 episode page (metadata only): https://lexfridman.com/john-carmack/
