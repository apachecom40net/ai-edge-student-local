# AI Edge

**A build-first, measurement-driven course in agentic AI.**

The product is not the videos.

**The product is this repo.** By the end it holds nine working agentic systems, a structured log of several thousand measured LLM calls, a chart for every MAKE, and your own written findings about what you observed.

Your resume in a jar. Actually, in a repo.

---

## First: make your own copy

Click the green **"Use this template"** button above → **Create a new repository**.

This repo is the *template*. It is not yours and you cannot push to it. "Use this template" creates `github.com/<you>/ai-edge` in **your** account — independent, clean history, yours outright.

That matters. This repo is what you'll show people. A repo you don't own isn't a portfolio piece.

Then clone **your copy** (not this one) and open **[GET_STARTED.md](GET_STARTED.md)**.

---

## → Everything else: **[GET_STARTED.md](GET_STARTED.md)**

Setup, the contract, your first MAKE. About twenty minutes, most of it waiting on `pip`.

Do not improvise the setup from this page. There isn't one here on purpose.

---

## The three principles

**1. Build it before the framework hides it.**
Hand-write the agent loop → *then* meet LangGraph. Hand-wire tools → *then* meet MCP. A framework you adopt before you understand the problem it solves is a framework you cannot debug.

**2. It's probabilistic — so measure it.**
Every MAKE produces numbers, a chart, and a written finding. You cannot reason about a system whose behavior you have not measured.

**3. AI code generation is taught, not banned.**
The skill is not typing every character. It's *knowing enough to tell when the machine is lying to you*.

---

## The sequence

| MAKE | You build | You discover |
|---|---|---|
| **0** | The gate — setup, one logged call | Whether your four pillars actually stand up |
| **1** | The raw call | What irrelevant context costs you, for an identical answer |
| **2** | Structured output + retrieval | How uncomfortable it is to judge your own output |
| **3** | Chaining, tools, MCP | More tools makes your agent **worse** |
| **4** | Guardrails, HIL, the lethal trifecta | There is no free mitigation |
| **5** | Multi-agent orchestration | Where adding an agent starts making things worse |
| **6** | Evaluation and regression | Why the schema was worth it all along |
| **7** | Capstone — your system, your measurements | 1:1 with Dr. C |

---

## Layout

```
GET_STARTED.md         <-- read this
aiedge/                the shared contract (an installed package)
docs/
  THE_CONTRACT.md      why we own the schema and you own the measurement
  TROUBLESHOOTING.md   when it breaks
make0_the_gate/        <-- run this
make1_the_raw_call/    <-- then this
make2 ... make7/
```

---

## No grades. No exams.

There is nothing to pass. There is a repo that either contains nine working systems or does not.

Nobody is going to chase you. The work is the point, and the artifact is the proof.

---

> Nothing is a mistake. There's no win and no fail, there's only MAKE!
>
> — Sister Corita Kent, Rule 6

That is why we call them MAKEs.
