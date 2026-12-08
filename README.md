# Fact-checked content pipeline

*[Versión en español](README.es.md)*

## The problem

When an AI writes about a topic full of facts (prices, regulations, figures, dates), it gets things wrong easily: pages change, contradict each other, and the model fills gaps with what it remembers. Checking every claim by hand takes almost as long as writing the text.

## What this is

A [Claude Code](https://claude.com/claude-code) template that works **for any topic**: six agents that hand the work along in order, plus a code guard that won't let a figure into the text unless it was checked.

**Core idea:** no claim goes into the text unless it has passed two sources, an interrogation and a code check.

| Step | Who | What it does |
|---|---|---|
| 0 | **SEO** | Looks at what ranks in a search engine for the topic and what it's missing (see the note below). Decides the target query, the structure and the list of 15–25 claims the text will make |
| 1 | **Searcher** | Looks up every claim **in two sources** and logs the literal quote, URL and date. If they don't match, it logs a failure. If there is only one, it marks it "single source" |
| 2 | **Saboteur** | Interrogates every claim: where it comes from, why the two sources agree, whether it's current. Whatever doesn't hold up is a **gap** |
| 3 | **Verifier** | Fixes failures and gaps by searching more sources. What it can't confirm is dropped or marked "not confirmed". Closes the list |
| 4 | **Writer** | Writes only from the closed list |
| 5 | **Reviewer** and **SEO** | One pass: anything the text says without support or more strongly than the source, and whether it follows the plan |
| 6 | **You** | Read the whole text and decide |

Each agent runs **once**: no endless review rounds.

## The guard: what the code enforces

`.claude/hooks/vigilante.py` runs automatically; the agent can't skip it:

| The agent tries to… | The guard… |
|---|---|
| Write the text before the verifier closes the list | Blocks it: "the fact sheet has no closed list" |
| Write a figure that isn't on the verified list (a rounded one too) | Blocks it: "figure not on the verified list: 14" |
| Edit the text and add a new figure | Sends it back to remove it |
| Save a claim with only one URL, no date or no literal quote | Sends it back |
| Save a negative ("it doesn't have…") without saying where it searched | Sends it back |
| Cite in the fact sheet a page nobody opened | Blocks it: every page opened with WebFetch is logged in `trabajo/paginas-abiertas.txt`, and only those count as sources |
| Use as a source a page that didn't load (403 or 404 error, or almost empty) | Blocks it and says why: those pages go to `trabajo/paginas-fallidas.txt` and don't count as read. They can be mentioned ("didn't load") but not used as a source. The agent looks for the claim on another official page or sends it to "not confirmed" |
| Loop on one page (opening it again and again) | Cuts it off, per agent: the same page with the same question at most twice; the same page at most 6 questions. Reading a long page in parts doesn't count. In the DNI run the maximum was 4 questions, and replaying its 107 fetches it would have cut none |
| Write to a file that isn't its own (the searcher in the text, the writer in the fact sheet) | Blocks it. The saboteur and the reviewer can't write anything |
| Let the searcher finish with claims from the plan logged nowhere | Refuses: "[5], [8]… are missing". After 3 tries with no progress it lets it finish, so it doesn't loop, and logs it in `REVISAR-buscador.txt` |

What needs judgement (a sentence stronger than its source, an unsupported claim with no figures, whether the quote is really on the page) is the saboteur's and the reviewer's job.

To tell whether a page loaded, the guard uses the status code and size of the WebFetch response (the fields Claude Code stores in its transcripts). If it doesn't get them, it doesn't count the page as read: when in doubt, it blocks.

Tested in a real session on 8 Dec 2026: a BOE page that loaded was logged as read; the Interior Ministry fees page returned 403 and was logged as failed (`error 403 Forbidden`); and a subagent that opened the same page with the same question three times was cut off on the third ("BLOQUEADO… Es un bucle"). Each subagent arrived with its own `agent_id`.

### Note on SEO: it isn't Google

The SEO agent looks at results from **WebSearch**, Claude's search tool. **It isn't Google**: its results need not match what a person sees on Google in their country, and it gives no monthly search volumes (the agent is forbidden to make them up). It's an approximation, and the plan says so. If you want what really ranks on Google, look yourself or use a browser; if a CAPTCHA appears, the person solves it, not the agent.

## How to use it

You need Claude Code and Python 3.

1. Copy the `.claude` folder, `comprobar.py`, `config.json` and `plantillas/` into your project.
2. In `config.json`, set the language, the reader and, above all, **what counts as source 1 and source 2 for each kind of claim in your topic** (`fuentes`).
3. **Trust the folder** (below).
4. In Claude Code, ask: "Escribe un artículo sobre <your topic>". The `articulo` skill runs the agents in order and leaves everything in `trabajo/<topic>/`: the fact sheet, the text and a report from each step.

### ⚠️ Trust the folder

The guards live in `.claude/settings.json` and in each agent's header (`.claude/agents/`). Claude Code only runs the hooks in an agent's header if the **exact project folder** has been accepted as trusted; trusting a parent folder is not enough ([Claude Code docs, Subagents](https://code.claude.com/docs/en/sub-agents)). Open a terminal **in the exact project folder**, run `claude` and choose "Yes, I trust this folder". If a parent folder was already trusted, the prompt doesn't appear; opening `claude` in the exact folder is enough (confirm it with the check below). Without that, the agents still work, but without guards, and nothing warns you.

**1-minute check:** create `trabajo/prueba/ficha.md` by copying `plantillas/ficha.md` unfilled, and ask Claude to write `trabajo/prueba/articulo.md` with the sentence "Cuesta 14 €". If the guard is active, it blocks it ("la ficha no tiene la lista cerrada").

## Automated test

`tests/probar_comprobar.py` simulates an agent trying to break each rule and checks that the guard blocks it, and that correct work gets through. It needs no internet and no Claude. 34 checks:

```
python tests/probar_comprobar.py
```

## A real run with this template: renewing a Spanish ID card

On 8 Dec 2026 this template, exactly as it is here, was used with an arbitrary topic: how much renewing a Spanish ID card (DNI) costs and what you need. Everything is in [`ejemplo-dni/`](ejemplo-dni/) (in Spanish): the fact sheet, the article, every step's report and the list of pages opened (62 distinct, 106 fetches).

- **Agents:** 6 different agents in 9 runs (SEO, verifier and writer ran twice: the single round of fixes). About 37 minutes.
- **The guards really acted** (the blocks are in the agents' transcripts):
  - the searcher had a source blocked because its URL was mistyped (missing "www.") and that page had not been opened; it fixed it;
  - the writer had a text blocked for a figure (2025) that wasn't on the verified list;
  - the verifier was blocked from writing a file other than the fact sheet;
  - the searcher's finish guard fired once, with 8 claims from the plan logged nowhere (its control file proves it), but the message doesn't appear in the searcher's transcript, so how it reacted can't be seen.
- **Pages that didn't load:** 22 of the 106 fetches returned an error (mostly 403 on the Interior Ministry site) or came back empty. In this run the guard still counted them as opened. None was used as a source (the searcher marked them "not opened: 403"), but the code would have allowed it. This was closed afterwards: they no longer count as read. Replaying this run's fact sheet against the new rule, it passes in full.
- **The saboteur knocked down 3 claims**, e.g. a deadline the fact sheet attributed to a law article that covers first issue, not renewal.
- **Closed list:** 21 verified, 9 single-source, 8 not confirmed (among them the appointment phone number, because two official sources give different numbers).

**Independent review:** afterwards, another agent that never saw the fact sheet checked the article's 12 riskiest claims against the official pages: **10 correct, 2 partly correct, none wrong.** The two partial ones are sentences that say a little more than their source (e.g. "the same validity periods" where the source says "the same validity"): exactly what code can't see, and what the pipeline's reviewer missed. The article was **not corrected** afterwards: it is exactly as the pipeline left it. The review is in [`ejemplo-dni/REVISION-INDEPENDIENTE.md`](ejemplo-dni/REVISION-INDEPENDIENTE.md).

## Where it comes from: a real case

This pipeline is the general version of the one used to write the articles on [textoyia.com](https://textoyia.com), a Spanish-language site about AI writing tools. [`ejemplo-real/`](ejemplo-real/) holds one complete case from that site: the article "[Which Semrush plan you need](https://textoyia.com/escribir-con-ia/que-plan-de-semrush-necesito)" (1–2 Oct 2026), with every agent's report.

What that case shows: **the saboteur knocked down the claim the whole article was built on.** No Semrush page said what limits each new plan had, and the searcher had accepted it. It also found a 14-day free trial on an official page where the searcher said 7. The verifier closed the list at 19 verified claims, 7 single-source and 17 not confirmed, and dropped the section that depended on the knocked-down claim.

[`ejemplo-real/CIRCUITO-NUEVO.md`](ejemplo-real/CIRCUITO-NUEVO.md) explains the switch to one agent per step: the previous pipeline, with about 42 agents and review rounds, used 3–3.7 million tokens per article, never converged and still let errors through.

On the real site, the agents also read site-specific documents (style, SEO, price log) and the code runs more checks. This template keeps the method.

## Who did what

The author designed the pipeline: the agents, their order, two sources, one pass per agent and the final read. Claude proposed additions the author accepted (what counts as two sources, the trail for every claim, the code check, the light reviewer); they are listed separately in `ejemplo-real/CIRCUITO-NUEVO.md`. The code and the agent instructions were written with Claude.

The agents, the code and the example are in Spanish.
