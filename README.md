# 🧑‍🍳 The FDE Cookbook

**How to become a top 1% Forward Deployed Engineer: 30 AI system design recipes, each with an app you can run, plus the customer skills code won't teach you.**

[![Stars](https://img.shields.io/github/stars/priyankavergadia/fde-cookbook?style=for-the-badge&logo=github&color=D54852)](https://github.com/priyankavergadia/fde-cookbook/stargazers)
![A new recipe every day in December](https://img.shields.io/badge/new_recipe-daily_in_December-4FB8BF?style=for-the-badge)
![Apps run with no API key](https://img.shields.io/badge/apps-no_API_key_needed-4FB8BF?style=for-the-badge)

**[What is an FDE?](01-what-is-an-fde/README.md)** · **[Recipes](#the-recipes)** · **[Run an app](#run-your-first-app)** · **[Soft skills](03-soft-skills/README.md)** · **[Interview prep](04-interview-prep/README.md)** · **[Roadmap](05-roadmap/README.md)**

⭐ **Star the repo** to find it again when the next recipe lands.

## 👋 Why listen to me

I'm **Priyanka Vergadia**. I built the outcomes-based forward deployed engineering function for GitHub Copilot, and I've led customer-facing teams for almost 15 years in tech, at Google and Microsoft. Everything in this cookbook comes from that experience.

**Follow my work:** [Substack](https://priyankavergadia.substack.com) · [LinkedIn](https://www.linkedin.com/in/pvergadia/) · [Instagram](https://www.instagram.com/pvergadia) · [X](https://x.com/pvergadia) · [thecloudgirl.dev](https://thecloudgirl.dev)

<!-- status:start -->
> 📅 **A 30-day series: one new recipe and app every day, 1 to 30 December.** 30 of 30 are out now. I'll keep updating this cookbook, so ⭐ it and check back.
<!-- status:end -->

![What makes a top 1% FDE: engineering is the tip of the iceberg, five soft skills sit under the water](assets/top-1-percent-fde-iceberg.png)

## Start here

| | |
|---|---|
| 🤔 [**What the heck is an FDE?**](01-what-is-an-fde/README.md) | The role, and why engineering alone isn't enough |
| 🛠️ [**Half 1: Engineering**](02-engineering/README.md) | The seven-step answer and a 30-day series of recipes |
| 🤝 [**Half 2: Soft skills**](03-soft-skills/README.md) | Five skills, the CRAZY Method and templates |
| 🎯 [**Interview prep**](04-interview-prep/README.md) | The five rounds and a four-week plan |
| 🗺️ [**Roadmap**](05-roadmap/README.md) | 90 days, from wherever you are now |

## Run your first app

No API key, nothing to install. Python 3.9 or newer.

```bash
cd apps/01-answer-framework
```

```bash
python3 app.py
```

## The recipes

Each recipe is an interview question, answered in seven steps, with an app that codes those same steps. Every recipe that is out has the full write-up.

<!-- recipes:start -->
### Part 1: Knowledge systems

| # | Recipe | Write-up | App |
|---|---|---|---|
| 01 | [Design an AI Assistant for 8,000 Field Technicians](02-engineering/recipes/1-knowledge-systems/01-answer-framework/README.md) | [📖 Read](02-engineering/recipes/1-knowledge-systems/01-answer-framework/README.md) | [▶ Run](apps/01-answer-framework/README.md) |
| 02 | [Design Search and Q&A Over 10 Million Bank Documents](02-engineering/recipes/1-knowledge-systems/02-enterprise-search-permissions/README.md) | [📖 Read](02-engineering/recipes/1-knowledge-systems/02-enterprise-search-permissions/README.md) | [▶ Run](apps/02-enterprise-search-permissions/README.md) |
| 03 | [Design a Telecom Support Assistant That Can Issue Credits](02-engineering/recipes/1-knowledge-systems/03-support-assistant-credits/README.md) | [📖 Read](02-engineering/recipes/1-knowledge-systems/03-support-assistant-credits/README.md) | [▶ Run](apps/03-support-assistant-credits/README.md) |
| 04 | [Design a Pipeline for 200,000 Claim Documents a Day](02-engineering/recipes/1-knowledge-systems/04-document-extraction-review/README.md) | [📖 Read](02-engineering/recipes/1-knowledge-systems/04-document-extraction-review/README.md) | [▶ Run](apps/04-document-extraction-review/README.md) |
| 05 | [Design Text-to-SQL in Slack for a Retailer's Sales Data](02-engineering/recipes/1-knowledge-systems/05-text-to-sql/README.md) | [📖 Read](02-engineering/recipes/1-knowledge-systems/05-text-to-sql/README.md) | [▶ Run](apps/05-text-to-sql/README.md) |
| 06 | [Design RAG Ingestion That Never Quotes a Deleted Document](02-engineering/recipes/1-knowledge-systems/06-index-freshness/README.md) | [📖 Read](02-engineering/recipes/1-knowledge-systems/06-index-freshness/README.md) | [▶ Run](apps/06-index-freshness/README.md) |

### Part 2: Agents

| # | Recipe | Write-up | App |
|---|---|---|---|
| 07 | [Design a Coding Agent That Fixes Failing CI Runs](02-engineering/recipes/2-agents/07-coding-agent-ci/README.md) | [📖 Read](02-engineering/recipes/2-agents/07-coding-agent-ci/README.md) | [▶ Run](apps/07-coding-agent-ci/README.md) |
| 08 | [Design a Tool Gateway Between AI Agents and 5,000 Internal Services](02-engineering/recipes/2-agents/08-tool-gateway/README.md) | [📖 Read](02-engineering/recipes/2-agents/08-tool-gateway/README.md) | [▶ Run](apps/08-tool-gateway/README.md) |
| 09 | [Design an Agent That Reconciles Invoices Against Purchase Orders](02-engineering/recipes/2-agents/09-durable-agent-workflows/README.md) | [📖 Read](02-engineering/recipes/2-agents/09-durable-agent-workflows/README.md) | [▶ Run](apps/09-durable-agent-workflows/README.md) |
| 10 | [Design Memory for a Sales Copilot Used by 3,000 Reps](02-engineering/recipes/2-agents/10-agent-memory/README.md) | [📖 Read](02-engineering/recipes/2-agents/10-agent-memory/README.md) | [▶ Run](apps/10-agent-memory/README.md) |
| 11 | [Design a Research Assistant That Writes a Cited Brief in 20 Minutes](02-engineering/recipes/2-agents/11-multi-agent-research/README.md) | [📖 Read](02-engineering/recipes/2-agents/11-multi-agent-research/README.md) | [▶ Run](apps/11-multi-agent-research/README.md) |
| 12 | [Design Approvals and Undo for an AI Agent That Refunds up to \$5,000](02-engineering/recipes/2-agents/12-refund-approvals-undo/README.md) | [📖 Read](02-engineering/recipes/2-agents/12-refund-approvals-undo/README.md) | [▶ Run](apps/12-refund-approvals-undo/README.md) |

### Part 3: Serving, latency and cost

| # | Recipe | Write-up | App |
|---|---|---|---|
| 13 | [Design One LLM Gateway for 40 Teams and 3 Model Providers](02-engineering/recipes/3-serving-and-cost/13-llm-gateway/README.md) | [📖 Read](02-engineering/recipes/3-serving-and-cost/13-llm-gateway/README.md) | [▶ Run](apps/13-llm-gateway/README.md) |
| 14 | [Serve an Open-Weights Model at 2,000 Requests per Second: How Many GPUs?](02-engineering/recipes/3-serving-and-cost/14-gpu-fleet-sizing/README.md) | [📖 Read](02-engineering/recipes/3-serving-and-cost/14-gpu-fleet-sizing/README.md) | [▶ Run](apps/14-gpu-fleet-sizing/README.md) |
| 15 | [Design a Clinic Phone Agent That Replies Within 800 ms](02-engineering/recipes/3-serving-and-cost/15-voice-agent-latency/README.md) | [📖 Read](02-engineering/recipes/3-serving-and-cost/15-voice-agent-latency/README.md) | [▶ Run](apps/15-voice-agent-latency/README.md) |
| 16 | [Cut a \$400,000-a-Month Model API Bill in Half Without a Quality Drop](02-engineering/recipes/3-serving-and-cost/16-halving-the-bill/README.md) | [📖 Read](02-engineering/recipes/3-serving-and-cost/16-halving-the-bill/README.md) | [▶ Run](apps/16-halving-the-bill/README.md) |
| 17 | [Classify and Rewrite 500 Million Product Listings in One Week](02-engineering/recipes/3-serving-and-cost/17-batch-pipeline/README.md) | [📖 Read](02-engineering/recipes/3-serving-and-cost/17-batch-pipeline/README.md) | [▶ Run](apps/17-batch-pipeline/README.md) |
| 18 | [Add AI to a SaaS Product Without Leaking Data Between 10,000 Customers](02-engineering/recipes/3-serving-and-cost/18-multi-tenant-isolation/README.md) | [📖 Read](02-engineering/recipes/3-serving-and-cost/18-multi-tenant-isolation/README.md) | [▶ Run](apps/18-multi-tenant-isolation/README.md) |

### Part 4: Evals, safety and governance

| # | Recipe | Write-up | App |
|---|---|---|---|
| 19 | [Design an Eval System for a Team That Ships Prompts Daily](02-engineering/recipes/4-evals-and-safety/19-eval-system/README.md) | [📖 Read](02-engineering/recipes/4-evals-and-safety/19-eval-system/README.md) | [▶ Run](apps/19-eval-system/README.md) |
| 20 | [The Assistant Got Worse Last Week: Prove It and Find the Cause](02-engineering/recipes/4-evals-and-safety/20-llm-observability/README.md) | [📖 Read](02-engineering/recipes/4-evals-and-safety/20-llm-observability/README.md) | [▶ Run](apps/20-llm-observability/README.md) |
| 21 | [Design an Email Assistant That Attackers Can Email](02-engineering/recipes/4-evals-and-safety/21-prompt-injection-email/README.md) | [📖 Read](02-engineering/recipes/4-evals-and-safety/21-prompt-injection-email/README.md) | [▶ Run](apps/21-prompt-injection-email/README.md) |
| 22 | [Draft Visit Notes From Doctor–Patient Conversations, Safely](02-engineering/recipes/4-evals-and-safety/22-regulated-deployment/README.md) | [📖 Read](02-engineering/recipes/4-evals-and-safety/22-regulated-deployment/README.md) | [▶ Run](apps/22-regulated-deployment/README.md) |
| 23 | [Decide Which AI Security Patches a Human Reviews](02-engineering/recipes/4-evals-and-safety/23-agent-patch-checks/README.md) | [📖 Read](02-engineering/recipes/4-evals-and-safety/23-agent-patch-checks/README.md) | [▶ Run](apps/23-agent-patch-checks/README.md) |
| 24 | [Migrate 300 Prompts and 2 Million Users to a New Model](02-engineering/recipes/4-evals-and-safety/24-model-migration/README.md) | [📖 Read](02-engineering/recipes/4-evals-and-safety/24-model-migration/README.md) | [▶ Run](apps/24-model-migration/README.md) |

### Part 5: In the field

| # | Recipe | Write-up | App |
|---|---|---|---|
| 25 | [“We Want AI”: Scope a Bank’s Fraud Project in One Hour](02-engineering/recipes/5-in-the-field/25-vague-ask-scope/README.md) | [📖 Read](02-engineering/recipes/5-in-the-field/25-vague-ask-scope/README.md) | [▶ Run](apps/25-vague-ask-scope/README.md) |
| 26 | [Connect AI to a 25-Year-Old ERP With No API](02-engineering/recipes/5-in-the-field/26-legacy-erp/README.md) | [📖 Read](02-engineering/recipes/5-in-the-field/26-legacy-erp/README.md) | [▶ Run](apps/26-legacy-erp/README.md) |
| 27 | [Design Job-to-Candidate Ranking for 100M Listings With an LLM](02-engineering/recipes/5-in-the-field/27-llm-ranking/README.md) | [📖 Read](02-engineering/recipes/5-in-the-field/27-llm-ranking/README.md) | [▶ Run](apps/27-llm-ranking/README.md) |
| 28 | [Contract Review in House Style: Prompt, RAG or Fine-Tune?](02-engineering/recipes/5-in-the-field/28-prompt-rag-finetune/README.md) | [📖 Read](02-engineering/recipes/5-in-the-field/28-prompt-rag-finetune/README.md) | [▶ Run](apps/28-prompt-rag-finetune/README.md) |
| 29 | [Take an AI Pilot From 20 Users to 8,000 in Six Countries](02-engineering/recipes/5-in-the-field/29-pilot-to-production/README.md) | [📖 Read](02-engineering/recipes/5-in-the-field/29-pilot-to-production/README.md) | [▶ Run](apps/29-pilot-to-production/README.md) |
| 30 | [Design an AI Claims-Processing Agent for an Insurer](02-engineering/recipes/5-in-the-field/30-capstone-claims-agent/README.md) | [📖 Read](02-engineering/recipes/5-in-the-field/30-capstone-claims-agent/README.md) | [▶ Run](apps/30-capstone-claims-agent/README.md) |
<!-- recipes:end -->

## Go further

- 🎓 [**Top 1% FDE Masterclass**](https://maven.com/pvergadia/fde-masterclass?promoCode=LLPEEPS250): practise discovery, scoping and storytelling live
- 📬 [**Substack**](https://priyankavergadia.substack.com): get each new recipe as it publishes

- 💬 [**Discussions**](https://github.com/priyankavergadia/fde-cookbook/discussions): share your answer to a recipe, or ask a question
- 🛠️ [**Contribute**](CONTRIBUTING.md): fix a mistake or improve an app

If this helps you, ⭐ the repo so others can find it.
