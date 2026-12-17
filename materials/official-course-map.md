# FinOps for Data & AI Leaders - source and number map (internal)
Read 2026-12-17. Learner: head of data, AI or analytics, or a product owner with a budget. No code. Output of each session = one page.

## 1. Sessions
1 Read the bill -> bill map · 2 Who spends what? -> showback report · 3 What does one answer cost? -> three unit costs · 4 Cut waste first -> savings list with a "do not cut" part (MAIN exercise) · 5 Commit, or stay flexible? -> commitment decision · 6 Own the budget -> 12-month budget and 5-minute pitch.
Workbook: `starter/finops-workbook.xlsx` (sheets: Bill, Bill map, Showback, Unit costs, Savings, Commitment, Budget). `starter/bill.csv` = same bill. Link from a session page: `../starter/finops-workbook.xlsx`.

## 2. Seams (link once, do not reteach)
How one platform charges: AWS for Data (learn-aws-with-phoebe), Azure (learn-azure-with-phoebe), Snowflake (learn-snowflake-with-phoebe), BigQuery (learn-bigquery-with-phoebe), Databricks (learn-databricks-with-phoebe). Making a model cheaper to run, caching: learn-llm-inference-with-phoebe. Testing if answers are right: learn-ai-evals-with-phoebe. Shorter AI requests: learn-context-engineering-with-phoebe. Project budgets: learn-data-pmo-with-phoebe. Funding and charging teams: learn-data-strategy-with-phoebe. Getting money approved, NPV, payback: learn-business-cases-roi-with-phoebe. Reading accounts: learn-finance-with-phoebe. Persuading people: learn-stakeholder-management-with-phoebe.
NOT covered: contract negotiation, tax and accounting rules, setup steps in a cloud console.

## 3. Case: Pellow Kitchens (constructed meal-kit company). Months of 30 days. Bill, June to November 2026
Totals: 14,286 / 15,370 / 20,166 / 26,126 / 27,786 / 29,046. Orders: 52,000 / 55,000 / 58,500 / 62,000 / 66,000 / 70,000 (+35%). Bill +103%. Cost for each order: $0.275 in June, $0.415 in November.
By service, June -> November: Warehouse 7,596 -> 13,416; AI models 1,320 -> 6,560; Machine learning 660 -> 3,240; Storage 1,610 -> 2,530; Network 800 -> 900; Security 1,000 -> 1,100; Support 1,300 -> 1,300.
Why it grew by 14,760: NEW things 6,240 (help assistant 4,800, unknown machine 1,440) = 42%; LEFT ON or SET HIGHER 6,288 (test warehouse 3,528, stock refresh 1,620, forecast machine 1,140) = 43%; MORE USE 2,232 = 15%.
November lines: morning stock report 1,080 (Operations); stock dashboard refresh 2,160 (no tag; Operations); order data pipeline 2,160 (shared); company dashboards 2,640 (shared); campaign analysis 1,056 (Marketing); test warehouse 4,320 (no tag; Data); forecast machine 1,800 (Data); live data 920 (Data); old copies 1,035 (no tag; Marketing); audit logs 575 (no tag; Data); network 900, security and monitoring 1,100, support plan 1,300 (shared); exp-cluster-7 "nobody knows" 1,440 (no tag; since September; it belonged to a Marketing trial that ended); help assistant 4,800 (Customer care; since August); review labels 1,760 (Marketing).
Without a tag: 2,137 in June (15%) -> 9,530 in November (33%). Five things. After tagging the two largest (test warehouse, refresh): 3,050 (11%, rounded up from 10.5). After all five: 0.
Prices (constructed): warehouse $3.00 per unit-hour, forecast machine $2.50 per hour, storage $0.023 per GB-month, cheaper storage $0.0125.

### Session 2, widget mode "split" (12 designs). Shared costs 8,100
Own cost, all tagged: Operations 3,240; Marketing 5,291; Customer care 4,800; Data 7,615. Total per team (all tagged):
equal parts (2,025 each): Operations 5,265; Marketing 7,316; Care 6,825; Data 9,640. By own cost: 4,492.94; 7,337.08; 6,656.20; 10,559.79. By use (dashboard queries 45/30/10/15%): 6,885; 7,721; 5,610; 8,830. Central: own cost only, 8,100 in one place.
Point: Operations goes from 4,493 to 6,885 and nothing changed except the rule. Same bill in every design.

### Session 3, widget mode "unit" (12 designs). 240,000 answers a month, 3,500 tokens in, 300 out
Right answers in 100 (constructed test): large 96, medium 94, small 84, small first 93 (30 of 100 questions go on to the large model). Bill: 4,800 / 2,400 / 120 / 1,560. One answer: 2.00 / 1.00 / 0.05 / 0.65 cents. One right answer: 2.08 / 1.06 / 0.06 / 0.70 cents.
One wrong answer in ten becomes a call: 960 / 1,440 / 3,840 / 1,680 calls. Bill and calls: at $3 a call 7,680 / 6,720 / 11,640 / 6,600 (small first lowest); at $4 8,640 / 8,160 / 15,480 / 8,280 (medium lowest); at $6 10,560 / 11,040 / 23,160 / 11,640 (large lowest).
Point: the lowest bill has the highest total, and the best model depends on the cost of a mistake.
Other unit costs: morning stock report 1,080 for 30 reports = $36 each; dashboards 2,640. Review label: large 0.44 cents, medium overnight 0.11, small overnight 0.0055 (1,760 / 440 / 22 for 400,000).

### Session 4, widget mode "cuts" (972 designs). Six promises: morning stock report by 07:30; buyers see today's stock at 14:00; 92 of 100 help answers right; 90 of 100 labels right; audit logs for 12 months; forecast ready on Monday morning
One change alone, saved per month, days of work, broken promise: stop nights and weekends 5,316, 1 day, breaks the Monday forecast (it runs on Sunday night); stop but not Sunday night 5,256, 1 day; half the morning machine 0 saved, 1 day, ready at 08:00, breaks; repair the slow query 648, 5 days, ready 05:36; refresh 4 times a day 1,800, half a day; once a day 2,070, half a day, breaks 14:00; move old data 735, 2 days; delete after 3 months 1,466, 1 day, breaks the logs; help: medium 2,400, 2 days; small 4,680, 2 days, breaks (84); small first 3,240, 8 days; labels: medium overnight 1,320, 2 days; small overnight 1,738, 2 days (93 right).
144 of 972 designs keep all six. Lowest of them: 15,629 (stop but not Sunday, repair, 4 times, move, small first, small overnight), 18.5 days, $0.22 for each order. Lowest of all: 13,128, breaks four promises.
Stop machines + refresh 4 times = 7,056 saved with 1.5 days of work. PELLOW'S PLAN uses the medium model, because at $4 a call it is the lowest total: bill 16,469, saves 12,577 a month (43%), 12.5 days. Payback at $500 a day: 0.1, 0.1, 0.4, 0.6, 1.4, 3.9 months (order of the Savings sheet). First year, net: 144,674.
Test warehouse: 720 hours a month on, needed in 264 (12 hours on 22 days) = 37%. Half a machine for twice as long costs the same.

### Session 5, widget mode "commit" (8 designs). Warehouse computing only; $3.00, or $2.10 committed (30% lower), one year, unused units expire each hour. Break-even: 70% of committed hours used
Saved in a normal year / if demand is 60% / if demand is 150%. Cuts NOT done: 1 unit 7,776 / 7,776 / 7,776; 2 units 15,552 / 15,552 / 15,552; 4 units 31,104 / 5,760 / 31,104 (100% used). Cuts DONE: 1 unit 7,776 / 2,419 / 7,776 (100% used, 79.3% at low demand); 2 units 2,160 / -4,910 / 8,856 (74.2% used); 4 units -13,752 / -23,443 / -4,320 (56.7% used).
Year of warehouse computing: 160,992 without cuts, 98,784 with cuts, no commitment. 4 units and then the cuts: 112,536. Point: commit AFTER the cuts; 4 units looked certain because machines ran at night for nobody.

### Session 6 (no widget). Budget sheet: base 16,469; orders +3% a month, storage +4%, 5% reserve, 1 unit committed (-648 a month)
Budget December 2026 16,764 -> November 2027 18,828; year 212,838. Cost for each order $0.233 -> $0.189. The old bill for 12 months without any change or growth: 348,552.
Alert example: on day 9 a fault makes the assistant ask each question ten times: 720 extra a day (549 -> 1,269). An alert at 80% of the monthly budget comes on day 16, after 5,760 extra. A daily alert ("more than 1.5 times a usual day") comes on day 10, after at most 1,440. Nobody looks until the month ends: 15,840. In a normal month, 80% is reached on day 25.

## 4. Verified sources (use these words only in quotation marks)
FINOPS FOUNDATION (a membership foundation; it also sells training and certificates, so it has an interest)
- DEF, updated December 2026: FinOps is "an operational framework and cultural practice which maximizes the business value of technology". Word from 'Finance' and 'DevOps'.
- PRIN, six: "Teams need to collaborate"; "Business value drives technology decisions"; "Everyone takes ownership for their technology usage"; "FinOps data should be accessible, timely, and accurate"; "FinOps should be enabled centrally"; "Take advantage of the variable cost model of the cloud."
- PHASES: Inform, Optimize, Operate (paraphrase).
- ALLOC: "Define strategies to assign and share cost and usage using accounts, tags, labels, and other metadata". Shared cost may stay central on purpose (paraphrase).
- UNIT: "Unit Economics brings together what an organization spends on technology and the value that technology spending creates." Examples: "cost per tenant, cost per transaction, cost to serve, cost per case resolved."
- RATE: commitment discounts are "similar to coupons that can cover certain types of resources that are running."
- SHOW: "The primary difference between showback and chargeback is the formality". "Showback is always required in any FinOps practice, but chargeback is dependent on organizational accounting policies." Neither is more mature (paraphrase).
- AI, updated 2 December 2026: "Cost equals price times quantity." "Models are released and repriced often." "The right model is the least expensive one that meets the quality bar for the task." "New SKUs and direct model provider bills often lack native tagging."
- STATE of FinOps 2026: "1,192 respondents", "$83bn+ in annual cloud spend". "98% of respondents now manage AI spend", from 31% two years earlier. "Workload optimization and waste reduction remain the single top current priority for FinOps teams." People who answer are already interested in FinOps: not a picture of all companies.
- FOCUS 1.5, ratified 3 December 2026: "FOCUS is a technical specification that normalizes billing data across technology vendors." Four costs (PARAPHRASE only): list cost = public price; contracted cost = after your negotiated price; billed cost = what is on the invoice; effective cost = after discounts, with prepaid commitments spread over the time they cover.
AWS: Savings Plans "provide savings beyond On-Demand rates in exchange for a commitment of using a specified amount of compute power (measured per hour) for a one or three year period." "You can save up to 72% on your AWS compute workloads." Return only within 7 days, same calendar month, hourly commitment of $100 or less (paraphrase). Tags: "You must activate both types of tags separately before they can appear in Cost Explorer or on a cost allocation report."; "All tags can take up to 24 hours to appear". Budgets: "AWS Budgets information is updated up to three times a day." "There can be a delay between when you incur a charge and when you receive a notification". Anomaly detection: "it can take up to 24 hours to detect an anomaly after a usage occurs." Well-Architected (page marked historical): test environments used 40 of 168 hours: "a potential cost savings of 75% (40 hours versus 168 hours)."
AZURE savings plans: "Unused commitment for an hour expires and doesn't roll over." "Savings plan purchases can't be canceled or refunded."
GOOGLE CLOUD: committed use "for a term duration of one or three years". Budgets: "Setting an alerts-only budget doesn't automatically cap Google Cloud or Google Maps Platform usage or spending." BigQuery on demand $6.25 per TiB, first 1 TiB a month free; storage not changed for 90 days is cheaper.
SNOWFLAKE: warehouses "consume credits while running, regardless of whether they are performing any work"; "credits are billed per-second, with a 60-second (1-minute) minimum."
REDSHIFT: "While the cluster is paused, on-demand billing is suspended. Only the cluster's storage incurs charges."
AI PRICES 17 Dec 2026, $ per million tokens in / out: 4 / 20 Claude Opus 5.5 and Gemini 4 Carbon; 2 / 10 Claude Sonnet 5.5 and OpenAI gpt-6.2-sol; 0.10 / 0.50 Claude Haiku 5.5 (requests up to 100,000 tokens) and OpenAI gpt-6-luna. All three list 50% off for batch. Gemini 3.8 Flash: input $0.75 until 31 December 2026, then $1.50; output $3.75, then $7.50 (a real price that doubles).

## 5. Contested or limited
- Showback or chargeback: the Foundation says neither is more mature; many people still treat chargeback as the final step. Show both.
- Commit early or late: sellers stress the discount; the risk is yours. "Up to 72%" is a maximum, not what you will get.
- Percentages from surveys of FinOps people do not describe all companies.
