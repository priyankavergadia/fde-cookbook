# AI system design recipes

A 30-day series. **30 of 30 recipes are out.** All 30 are out, and the cookbook keeps getting updated.

Each recipe is one interview question answered in [the same seven steps](../seven-step-answer.md). Each write-up comes with a [runnable app](../../apps/README.md) that codes the same seven steps.

Every recipe that is out has the full write-up.

## Part 1: Knowledge systems

Let people ask questions of their own data.

| # | Recipe | Write-up | App |
|---|---|---|---|
| 01 | [Design an AI Assistant for 8,000 Field Technicians](1-knowledge-systems/01-answer-framework/README.md) | [📖 Read](1-knowledge-systems/01-answer-framework/README.md) | [▶ Run](../../apps/01-answer-framework/README.md) |
| 02 | [Design Search and Q&A Over 10 Million Bank Documents](1-knowledge-systems/02-enterprise-search-permissions/README.md) | [📖 Read](1-knowledge-systems/02-enterprise-search-permissions/README.md) | [▶ Run](../../apps/02-enterprise-search-permissions/README.md) |
| 03 | [Design a Telecom Support Assistant That Can Issue Credits](1-knowledge-systems/03-support-assistant-credits/README.md) | [📖 Read](1-knowledge-systems/03-support-assistant-credits/README.md) | [▶ Run](../../apps/03-support-assistant-credits/README.md) |
| 04 | [Design a Pipeline for 200,000 Claim Documents a Day](1-knowledge-systems/04-document-extraction-review/README.md) | [📖 Read](1-knowledge-systems/04-document-extraction-review/README.md) | [▶ Run](../../apps/04-document-extraction-review/README.md) |
| 05 | [Design Text-to-SQL in Slack for a Retailer's Sales Data](1-knowledge-systems/05-text-to-sql/README.md) | [📖 Read](1-knowledge-systems/05-text-to-sql/README.md) | [▶ Run](../../apps/05-text-to-sql/README.md) |
| 06 | [Design RAG Ingestion That Never Quotes a Deleted Document](1-knowledge-systems/06-index-freshness/README.md) | [📖 Read](1-knowledge-systems/06-index-freshness/README.md) | [▶ Run](../../apps/06-index-freshness/README.md) |

## Part 2: Agents

Sandboxes, permissions, state and who approves what.

| # | Recipe | Write-up | App |
|---|---|---|---|
| 07 | [Design a Coding Agent That Fixes Failing CI Runs](2-agents/07-coding-agent-ci/README.md) | [📖 Read](2-agents/07-coding-agent-ci/README.md) | [▶ Run](../../apps/07-coding-agent-ci/README.md) |
| 08 | [Design a Tool Gateway Between AI Agents and 5,000 Internal Services](2-agents/08-tool-gateway/README.md) | [📖 Read](2-agents/08-tool-gateway/README.md) | [▶ Run](../../apps/08-tool-gateway/README.md) |
| 09 | [Design an Agent That Reconciles Invoices Against Purchase Orders](2-agents/09-durable-agent-workflows/README.md) | [📖 Read](2-agents/09-durable-agent-workflows/README.md) | [▶ Run](../../apps/09-durable-agent-workflows/README.md) |
| 10 | [Design Memory for a Sales Copilot Used by 3,000 Reps](2-agents/10-agent-memory/README.md) | [📖 Read](2-agents/10-agent-memory/README.md) | [▶ Run](../../apps/10-agent-memory/README.md) |
| 11 | [Design a Research Assistant That Writes a Cited Brief in 20 Minutes](2-agents/11-multi-agent-research/README.md) | [📖 Read](2-agents/11-multi-agent-research/README.md) | [▶ Run](../../apps/11-multi-agent-research/README.md) |
| 12 | [Design Approvals and Undo for an AI Agent That Refunds up to \$5,000](2-agents/12-refund-approvals-undo/README.md) | [📖 Read](2-agents/12-refund-approvals-undo/README.md) | [▶ Run](../../apps/12-refund-approvals-undo/README.md) |

## Part 3: Serving, latency and cost

Gateways, GPUs, voice latency and the monthly bill.

| # | Recipe | Write-up | App |
|---|---|---|---|
| 13 | [Design One LLM Gateway for 40 Teams and 3 Model Providers](3-serving-and-cost/13-llm-gateway/README.md) | [📖 Read](3-serving-and-cost/13-llm-gateway/README.md) | [▶ Run](../../apps/13-llm-gateway/README.md) |
| 14 | [Serve an Open-Weights Model at 2,000 Requests per Second: How Many GPUs?](3-serving-and-cost/14-gpu-fleet-sizing/README.md) | [📖 Read](3-serving-and-cost/14-gpu-fleet-sizing/README.md) | [▶ Run](../../apps/14-gpu-fleet-sizing/README.md) |
| 15 | [Design a Clinic Phone Agent That Replies Within 800 ms](3-serving-and-cost/15-voice-agent-latency/README.md) | [📖 Read](3-serving-and-cost/15-voice-agent-latency/README.md) | [▶ Run](../../apps/15-voice-agent-latency/README.md) |
| 16 | [Cut a \$400,000-a-Month Model API Bill in Half Without a Quality Drop](3-serving-and-cost/16-halving-the-bill/README.md) | [📖 Read](3-serving-and-cost/16-halving-the-bill/README.md) | [▶ Run](../../apps/16-halving-the-bill/README.md) |
| 17 | [Classify and Rewrite 500 Million Product Listings in One Week](3-serving-and-cost/17-batch-pipeline/README.md) | [📖 Read](3-serving-and-cost/17-batch-pipeline/README.md) | [▶ Run](../../apps/17-batch-pipeline/README.md) |
| 18 | [Add AI to a SaaS Product Without Leaking Data Between 10,000 Customers](3-serving-and-cost/18-multi-tenant-isolation/README.md) | [📖 Read](3-serving-and-cost/18-multi-tenant-isolation/README.md) | [▶ Run](../../apps/18-multi-tenant-isolation/README.md) |

## Part 4: Evals, safety and governance

Prove it works, and keep it from doing harm.

| # | Recipe | Write-up | App |
|---|---|---|---|
| 19 | [Design an Eval System for a Team That Ships Prompts Daily](4-evals-and-safety/19-eval-system/README.md) | [📖 Read](4-evals-and-safety/19-eval-system/README.md) | [▶ Run](../../apps/19-eval-system/README.md) |
| 20 | [The Assistant Got Worse Last Week: Prove It and Find the Cause](4-evals-and-safety/20-llm-observability/README.md) | [📖 Read](4-evals-and-safety/20-llm-observability/README.md) | [▶ Run](../../apps/20-llm-observability/README.md) |
| 21 | [Design an Email Assistant That Attackers Can Email](4-evals-and-safety/21-prompt-injection-email/README.md) | [📖 Read](4-evals-and-safety/21-prompt-injection-email/README.md) | [▶ Run](../../apps/21-prompt-injection-email/README.md) |
| 22 | [Draft Visit Notes From Doctor–Patient Conversations, Safely](4-evals-and-safety/22-regulated-deployment/README.md) | [📖 Read](4-evals-and-safety/22-regulated-deployment/README.md) | [▶ Run](../../apps/22-regulated-deployment/README.md) |
| 23 | [Decide Which AI Security Patches a Human Reviews](4-evals-and-safety/23-agent-patch-checks/README.md) | [📖 Read](4-evals-and-safety/23-agent-patch-checks/README.md) | [▶ Run](../../apps/23-agent-patch-checks/README.md) |
| 24 | [Migrate 300 Prompts and 2 Million Users to a New Model](4-evals-and-safety/24-model-migration/README.md) | [📖 Read](4-evals-and-safety/24-model-migration/README.md) | [▶ Run](../../apps/24-model-migration/README.md) |

## Part 5: In the field

Vague asks, legacy systems and the road to production.

| # | Recipe | Write-up | App |
|---|---|---|---|
| 25 | [“We Want AI”: Scope a Bank’s Fraud Project in One Hour](5-in-the-field/25-vague-ask-scope/README.md) | [📖 Read](5-in-the-field/25-vague-ask-scope/README.md) | [▶ Run](../../apps/25-vague-ask-scope/README.md) |
| 26 | [Connect AI to a 25-Year-Old ERP With No API](5-in-the-field/26-legacy-erp/README.md) | [📖 Read](5-in-the-field/26-legacy-erp/README.md) | [▶ Run](../../apps/26-legacy-erp/README.md) |
| 27 | [Design Job-to-Candidate Ranking for 100M Listings With an LLM](5-in-the-field/27-llm-ranking/README.md) | [📖 Read](5-in-the-field/27-llm-ranking/README.md) | [▶ Run](../../apps/27-llm-ranking/README.md) |
| 28 | [Contract Review in House Style: Prompt, RAG or Fine-Tune?](5-in-the-field/28-prompt-rag-finetune/README.md) | [📖 Read](5-in-the-field/28-prompt-rag-finetune/README.md) | [▶ Run](../../apps/28-prompt-rag-finetune/README.md) |
| 29 | [Take an AI Pilot From 20 Users to 8,000 in Six Countries](5-in-the-field/29-pilot-to-production/README.md) | [📖 Read](5-in-the-field/29-pilot-to-production/README.md) | [▶ Run](../../apps/29-pilot-to-production/README.md) |
| 30 | [Design an AI Claims-Processing Agent for an Insurer](5-in-the-field/30-capstone-claims-agent/README.md) | [📖 Read](5-in-the-field/30-capstone-claims-agent/README.md) | [▶ Run](../../apps/30-capstone-claims-agent/README.md) |
