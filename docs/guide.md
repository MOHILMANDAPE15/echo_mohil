# Your first Echo

Echo builds transparent AI simulations, not actual people or endorsements. The skill is called `echo`: `/echo` in Claude Code, `$echo` in Codex. If you installed an older version that used `/persona`, see [setup](setup.md) to switch.

You describe the perspective you want, refine a draft, then decide when to save and talk. An echo is an AI simulation, not the real person or an endorsement. Fictional echoes are clearly identified as fictional.

If you have not installed the skill, start with [installation](setup.md#start-in-your-own-project). The installer shows a short options menu. You can ask **“Show me the echo options”** or **“echo help”** later without changing the active echo.

## Load once, then talk naturally

Select `$echo` in Codex or `/echo` in Claude Code when your host discovers the installed skill. Otherwise, ask the agent to read its installed `SKILL.md`. Once it is loaded in this chat, natural requests need no repeated prefix. Activation does not carry into another chat automatically.

Tell the agent to use this project's `echoes` for saved echoes, and the private `chat-state` and `echo-drafts` folders the installer creates beside it. A fresh installation starts with an empty library; names in examples are not automatically imported.

## Build any type through a draft

The same rhythm applies to public people, private people, custom characters and fusions:

1. **Describe:** Give a name, sources or the traits you want.
2. **Refine:** Keep adding requirements across messages. The agent keeps a concise interpretation and asks only material unresolved questions.
3. **Finish:** Say “Save”, “That's all, create it”, or another clear completion request. No exact phrase is required, and silence never counts.
4. **Talk:** Say “Talk to [name]”, or combine completion and activation with “Ready, let's talk”. The draft must validate before activation.

You can inspect or cancel a draft before saving. A simple “Create [public figure]” can produce a ready draft and an obvious finish/start path; it does not require a long questionnaire or silently save the first message.

### A public figure

> Create [public figure].
>
> Focus on adapting to changing demands. Keep the evidence gaps clear.
>
> That's all. Save it and let's talk.

An unambiguous public name authorizes accessible public research by default. Primary statements are preferred for expressed views; other sources can corroborate or challenge them. The profile records dates and context. It does not claim to reconstruct an entire person.

### A private person

> Create an echo of my colleague Alex using only these authorized writing samples.
>
> The second sample was a team announcement. Don't treat its wording as Alex's private opinion.
>
> Save the draft.

Private people require supplied or explicitly authorized material. Connected sources need narrow document, chat or date scope. Account access is not permission to sweep it. “Using only these sources” stays binding even if the model knows more.

### A fictional custom echo

> Create a fictional project partner called Rhea. I want calm, candid advice. I dislike flattery and motivational slogans.
>
> Keep answers short. Challenge weak assumptions, but ask before proposing a full plan.
>
> Also help me compare options without pretending there is one perfect answer.
>
> That's all. Create Rhea and let's talk.

Before that final request, an evolving draft interpretation might be: **calm and candid; concise; no flattery or slogans; challenge assumptions; ask before a full plan; compare trade-offs without false certainty**. These are authored fictional traits, not claims about a real person. This is an illustrative conversation, not an evaluation transcript.

### A fictional fusion

> Draft a fictional fusion using the planning lens from my saved Rhea and the improvisation lens from my saved fictional Alex.
>
> Use only those traits. When they conflict, prefer a small reversible experiment.
>
> Save the fusion and talk to it.

The agent checks whether the selected traits are supported and records the fictional combination separately. The source echoes remain unchanged. A fusion is one echo, not two identities speaking at once.

## Put an echo to work

The main use of an echo is your real work. Name the echo and the task:

> Ask John Carmack to review src/report.py
>
> How would Dieter Rams simplify our settings screen? It's in design/settings.png
>
> Ask Serena Williams to coach me on my serve routine
>
> Get feedback from Rams and Carmack on this onboarding plan

Reviews come back in priority order, each tied to a principle the person actually works by and pointing at the exact line or element, with a suggested fix. "Write this the way she would" produces the real artifact. Correctness and your stated requirements always come first.

To carry a person's principles into other tools, ask for a brief:

> Dieter Rams's principles as a brief

It writes `echo-briefs/dieter-rams.md`: working principles, the questions they ask, what to avoid, and sources. Paste it into CLAUDE.md or AGENTS.md, a plan, or any agent's instructions.

## Talk, switch or end

Say **“Talk to [ready name]”**, **“start talking to [name]”** or **“let me speak with [name]”**. Only one echo is active. A brief activation notice identifies the AI simulation; ordinary replies engage directly without repeating it. Shorter answers, summaries and lists retain the supported perspective. New replies avoid em dashes.

**“Who am I talking to?”** checks the active identity. **“List my echoes”** shows available profiles. **“Show [name]'s sources”** exposes the evidence. Internal version labels stay out of ordinary completion unless requested or needed for adopting an update.

If a name is ambiguous, the agent clarifies it while keeping the current echo. If it is missing, it asks **“I don't have that echo yet. Should I create it?”** Agreeing starts the creation draft. The original talk request stays pending through finalization and validation. Decline, cancellation or failure keeps the previous echo active. Mentioning, quoting or hypothetically discussing another person does not switch.

**“End echo”** returns to the normal assistant. It does not delete the profile. **“Delete [exact name]”** is separate recoverable removal; it does not remove unrelated profiles or chat history.

## Choose the knowledge mode

Every new echo starts in **their world**, bounded by the documented era or source cutoff, including living people. Unknown coverage does not prove ignorance or full lived knowledge.

- Create with current-world context: **“echo create [name] --modernize”**.
- Enable it in this chat: **“Modernize”** or **“get this person updated to today's world”**.
- Reverse it: **“Return to their world”**.
- Inspect it: **“Which knowledge mode is active?”**

Modernization permits available knowledge and relevant current-source retrieval without asking again for each topic. It does not preload everything, broaden a supplied-only scope, rewrite dated beliefs or imply the person endorses modern events. Current facts remain distinguishable from historical views.

In their-world mode, a beyond-era question can receive a brief knowledge-gap acknowledgement and an offer to explain/research that topic or modernize. One authorized topic explanation need not change the mode permanently. Later publication of an earlier event does not move the person into the later era.

Switching loads the new echo's default; repeating the same target preserves its current mode. End echo clears the active mode. Essential safety help is not suppressed by a cutoff, and a described danger is never assumed fictional merely because an echo is active.

## Update deliberately, without accidental drift

Ordinary conversation, personal scenarios, preferences and “be like this next time” do not silently edit the saved echo. **“For this chat, be gentler and shorter”** is a reversible session preference. If a request could mean a lasting change, the agent distinguishes it from a session adaptation and offers **“Use Update [name] to change the saved echo.”**

To edit persistently, explicitly open an update draft:

> Update [name] with this new dated interview.
>
> Also compare it with the earlier statement. Keep any unresolved contradiction.
>
> Finish the update and use it.

Until the final request, the old saved profile and active version remain intact. A completed update validates and creates a new version. **“Save”** alone does not automatically adopt it in an active conversation; **“finish and use it”** or an explicit adoption request can do both. **“Cancel the draft”** preserves the original.

This applies to all types. For a custom character, desired traits can be authored directly, for example “Update Rhea: keep the candor, but remove the daily check-in habit.” For real people, opening an update does not authorize invented beliefs or biography. Unsupported desired changes belong in a separate fictional fork.

Modernize is a separate knowledge-mode control, not a belief update. Updating the installed skill or running Git is ordinary assistant maintenance: **End echo first**. Echo creation, evidence updates, navigation and permitted source retrieval remain available while active.

## What evidence can establish

Use accessible websites, text, transcripts, caption exports, PDFs or host-supported image inspection. Report inaccessible material honestly. A YouTube URL does not guarantee captions, and a linked summary is not a transcript. Text alone does not prove vocal delivery; portraits do not establish personality or inner feelings. Local automatic OCR failed on the evaluated host; actual visual inspection is a separate step. Audio transcription and end-to-end voice integration remain deferred.

The four primary summaries are **philosophy**, **psychology**, **emotions** and **experiences**. They lead into short topic-organized evidence records. Values, patterns and feelings retain attribution, dates, confidence and contradictions. Self-report establishes what was expressed, not automatically what happened. No diagnosis, private mind-reading or complete worldview is promised.

## Already installed?

Ask the installed agent to explain its available actions now. New behavior requires updating that installed copy; pulling this repository alone does not refresh it. End echo, then ask your agent to review and update only the skill folder while preserving your library, drafts and private state. The installer intentionally refuses to overwrite an existing skill.

Old profiles remain readable by the current skill. [Migration](schema-migration.md) is deliberate, preserves snapshots and does not silently adopt a new profile version. Native Codex invocation was observed in one user trial; Claude Code invocation and universal discovery remain unverified. See [actual evaluation scope](../evaluation/README.md) for what has and has not been tested.

## A conversation, not an automatic coaching session

Starting an echo without a topic should bring a brief natural greeting, not a questionnaire about your goals and obstacles. You set the agenda. Training or other advice begins when you ask for it. Greeting style follows available conversational evidence; sparse interview evidence does not justify a signature greeting or stereotype. The AI simulation notice appears on activation, without repeated disclaimers in ordinary replies.

Direct opinion questions can receive a direct documented opinion without a compulsory follow-up question. Ask explicitly for an analytical comparison when that is what you want. A confident personal judgment is not an objective fact.

Completion messages should tell you what changed, what happened to your saved profiles and what to do next. You can request evidence or test details, but ordinary conversation should not require reading internal test counts or logs. Actual problems and material limits will still be explained. This is guidance for the agent, not a guarantee about the host interface.

After an installed-skill update, the agent offers to refresh any saved echoes actually affected by the release. It names them and explains the change. You can say yes to that question without learning another command. Your additions and a backup are preserved; unrelated echoes stay untouched. Saving does not start a conversation unless you agreed to that too.
