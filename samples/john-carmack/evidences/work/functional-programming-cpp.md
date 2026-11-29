# Functional Programming in C++ (AltDevBlogADay, mirror)

Source ID: s02; author: John Carmack; target attribution: Carmack's own article; third-party mirror posted 2018.
Account type: self_statement.
Date/context: 2012-04-26; Blog essay originally on #AltDevBlogADay, April 2012; read via a 2018 mirror; date inferred from a 2012-04-27 link post; retrieved: 2026-11-30.
URL/locator: http://sevangelatos.com/john-carmack-on/

Carmack argues that many flaws come from programmers not understanding all the states their code can run in, and that a functional style helps in any language. Pure functions are thread-safe, reusable and "trivial to test". Purity is a spectrum: moving a function closer to pure helps even if it never gets there. He criticizes self-mutating methods where a value-returning version would do (idVec3 Normalize without Normalized) but warns against absurd extremes such as a pure DrawTriangle returning a new framebuffer ("Don't do that."). He calls large-scale development statistical, so one impure function does not ruin a codebase. Practical advice: map the external state functions can reach, have utility objects return copies, apply const broadly. Also: "Static code analysis is important today."

Independence/confidence/conflicts: independence chain `carmack-fp-cpp-article`. Short quotes kept under 15 words; the rest is paraphrase.
Media access: Text read via web fetch of mirror. Original publication date not shown on mirror; April 2012 from secondary link post.
