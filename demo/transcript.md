# Company OS: 10-minute demo transcript

Written explanation accompanying the silent replay of the real offline CLI run. All business data is synthetic.

## 00:00 — The autonomous company experiment

Welcome to Company O S, an example of a self-operating business built around a single reusable agent runtime. Instead of writing a separate agent for every department, we create personalities and give each one a limited set of permissions. In this walkthrough, I will replay an actual two-day run of the Python project. We will watch work make its way from the chief executive to specialized roles, see how skills are discovered as needed, and close the loop with analytics. Everything you see is simulated: the business records are fictional, and no real external action takes place.

## 00:26 — Run the project

The project is checked into the Company Operations repository under Datum Girl. Clone it, enter the repository folder, and use Python three point eleven or newer. No third-party packages or model keys are required for the offline demo. The run command creates a persistent SQLite database and starts the company's first operating day. The trace command shows what the runtime observed and selected. The artifacts command shows actual outputs of the business tasks. These three commands are the main entry points. The first execution completed all nine tasks, including the chief executive's kickoff and final daily report.

## 00:55 — Personality is configuration

The configuration file describes eight personalities, their role, objectives, style and permissions. For example, Maya is a creative growth marketer who makes measurable experiments, while Morgan is a conservative financial controller who protects cash. These are not eight different agent implementations. They are eight instances of the same class, with different configuration. A new department such as recruiting would follow the same pattern: declare a persona, set the allowed scopes, and give it a business goal. Its personality changes how it approaches work; its permissions change what actions it is allowed to perform.

## 01:23 — The one reusable agent

This is the critical design decision. Every personality calls the same Agent run method. There is no marketing agent class and no finance agent class. The method checks which task capabilities remain unfinished, discovers eligible skills, and presents the summaries to a planner. After a skill is selected, it loads the full instructions, calls an authorized adapter, and persists the result. The loop repeats until the goal has been satisfied, or a configured step limit is reached. This makes the architecture easier to maintain. We can change a role or add a skill without duplicating the reasoning, memory, execution, or audit mechanism.

## 01:52 — Progressive skill discovery

The skill catalog implements three levels of progressive disclosure. At the first level, agents read lightweight metadata such as a skill's name, description, scope and prerequisites. The planner does not need the full instruction files to choose. At the second level, the selected skill's markdown instructions are loaded into context. At the third level, extra supporting material is read only on demand. In our research task there are two eligible skills, market research and market research lite. The demo selected the first. The alternate instructions were never loaded. This becomes valuable when companies have many specialized skill packages.

## 02:22 — Starting the business day

The first task belongs to the chief executive. Its goal is to set the company's operating priorities and delegate the day's work. The runtime discovers the operating plan skill, activates it, and calls a trusted adapter that generates tasks from the founder-approved workflow configuration. The company's mission is to help small businesses automate repetitive workflows with privacy-first artificial intelligence. In this simulation, the daily spend ceiling is forty dollars. On the first morning, no earlier feedback exists, so the initial priority is to validate a new workflow pain point. The operating plan creates eight additional tasks and stores the decisions.

## 02:52 — Dependencies and handoffs

The scheduler represents the business as a directed graph of dependencies. Research and delivery can begin after the kickoff completes. Marketing and sales wait for research; customer success waits for delivery. Finance reads the proposed spending, and analytics waits for the relevant workstreams. Finally the chief executive receives the daily digest. The prototype runs ready tasks sequentially, although independent tasks could later run concurrently with a durable distributed queue. This dependency structure is important because an agent should not invent upstream work that has not happened. When a prerequisite fails, downstream tasks are blocked instead of incorrectly reported as successful.

## 03:23 — Research takes the first workstream

Riya receives the goal of identifying a customer problem and recommending a promising segment. The system presents two eligible research skills. The deterministic planner chooses market research, and the adapter reads the fictional market survey and interview fixtures. Twelve of twenty simulated service business respondents described manual appointment follow-up, and seven of ten simulated software teams described support triage. The resulting recommendation is to test appointment follow-up automation with local service businesses. Notice that we clearly label the evidence as synthetic. In a real company this adapter would connect to approved research sources and preserve verifiable citations.

## 03:53 — Marketing: first discover content

Maya gets a campaign task that requires two capabilities: content strategy and a distribution proposal. At the start, only the content strategy skill is eligible, because distribution depends on a completed draft. The agent reads its selected instructions and then explicitly loads the brand reference. The reference says to be practical, privacy-first and avoid unsupported promises. Marketing produces a LinkedIn draft with a call to action for an exploratory demo, and stores qualified demo requests as its success metric. This is a concrete demonstration of the third level of disclosure, because the brand reference was not loaded by the other personalities.

## 04:24 — Marketing: discover the next skill

Once the content artifact exists, the same marketing agent discovers skills again. Now the distribution proposal becomes eligible. It activates the new skill without needing all the other marketing instructions preloaded. The adapter creates an approval record for a twenty dollar campaign instead of using a real social media publishing API. This sequence is the heart of progressive discovery. Skills become available when the context and task state justify them. The agent does not receive a massive up-front prompt; nor can the planner choose arbitrary tools. The trusted runtime validates the choice against scope, capability, prerequisites and the adapter's required risk category.

## 04:55 — Sales: qualify, then propose

Sam, the sales personality, follows a separate task but calls exactly the same runtime. It first activates the lead qualification skill and evaluates three fictional opportunities. Two meet the configured threshold of point seven five. The lower-scoring opportunity is excluded. When qualification is complete, the outreach proposal skill becomes eligible. Sam drafts a short consultative message and proposes contacting the two qualified leads. The proposal is placed in the founder's review queue, not sent to anyone. This pattern keeps prospect selection separate from outreach and allows the owner to inspect the proposed recipients and message content before any real-world integration could act.

## 05:27 — Operations and customer support

Jordan takes the delivery backlog and prioritizes the two fictional projects. The appointment automation proof of concept needs a failover check, and the support routing demonstration needs acceptance criteria. Taylor then reviews customer questions from the sample ticket fixture. The scheduling webhook timeout is high severity and is escalated to operations. A report export question becomes a draft response. Notice the separation between an actionable internal plan and a real production action. These adapters do not deploy code or send customer replies. The system stores business artifacts that can be reviewed, audited and connected to approved tooling later.

## 05:56 — Finance guards the budget

Finance receives the current approval records and calculates the company's fictional financial snapshot. The baseline contains five thousand dollars in cash, six hundred dollars in recognized revenue and two hundred forty dollars in operating costs. The resulting operating profit is three hundred sixty dollars. At the moment of the finance task, twenty dollars is proposed for the campaign, but none has been approved. That leaves twenty dollars available under the forty dollar daily limit. These numbers are not actual business income. The budget gate also prevents new proposals that would exceed the ceiling, including commitments still awaiting an operator decision.

## 06:26 — Analytics and learning

Avery analyzes synthetic prior-day funnel metrics rather than pretending today's draft has already generated sales. The sample funnel has twelve hundred impressions, forty-eight clicks, three qualified leads and one sale. That corresponds to a four percent click-through rate, a six point two five percent conversion from clicks to qualified leads, and a one-third conversion from leads to a sale. The sample is too small to claim a reliable causal effect. The learning skill therefore proposes testing a clearer call to action rather than increasing spending. Its experiment is persisted to the feedback table, where tomorrow's chief executive can retrieve it.

## 06:55 — End-of-day executive digest

At the end of the day the chief executive activates the executive reporting skill, which summarizes the status of all workstreams and lists pending founder decisions. The run has nine completed tasks and twelve actual skill activations. Before operator decisions there are fifty-five trace events. Two proposals remain: paid campaign publication and outreach to qualified leads. Tomorrow's experiment has also been stored. The digest is an end-of-day snapshot, while the status command shows any subsequent decision updates. So a founder can spend attention on exceptions and decisions, rather than manually running every department's repetitive work.

## 07:23 — Review and approve selectively

Let's simulate the human approval process. We run the approve command for the campaign proposal, which changes that record to simulated executed. Then we explicitly reject the sales outreach proposal. Both actions append an operator decision to the audit trace. No actual post, external message, or payment occurs even after approval because the example contains no live execution adapters. The important idea is that permission is tied to a specific proposed action. Re-running the same day does not recreate the approval or repeat the action. In a production deployment, approvals would require authenticated identities, scoped capabilities, reconciliation and idempotency keys.

## 07:54 — Day two: the feedback loop

Now we run the second business day using the same SQLite database. When the chief executive starts, its operating plan reads the feedback recorded the previous day. Its priority is no longer the generic baseline experiment. It now asks the company to compare two call-to-action drafts and collect enough evidence before scaling. Marketing sees that prior learning and adds a second creative variant. All nine tasks complete again. This is a simple but observable adaptive operating loop. The system does not claim that the underlying language model has learned new weights; the adaptation comes through persistent structured memory and the business workflow.

## 08:22 — Swap in a real model

So far we used a deterministic planner because it is reproducible without a model key. The repository also includes an optional Open AI compatible planner. With a configured model name and API key, the same agent loop sends the role personality, task goal, eligible skill summaries, and relevant artifacts to the model. It can decide which eligible skill fits and can generate internal drafts using the selected instruction text. It cannot invent a new executable tool or bypass the runtime's scope and approval checks. The live model path is deliberately optional and was not exercised during this recorded offline demo.

## 08:51 — How to make this production-ready

Moving from this reference to a real operating company requires integration work. The trusted adapters would connect to approved systems such as a customer relationship manager, ticketing, content publishing and finance systems. A durable queue would support safe concurrent execution, retries and recovery. Every tool would have least-privilege credentials, measured cost, traceability and human escalation. We would add evaluation datasets and monitor outputs, unauthorized action attempts, latency and spending. The scheduler could wake the system every morning and send the founder an exception report. Real-world posts, payments and deployments should remain disabled until the corresponding permissions and tests are in place.

## 09:24 — Recap: the operating company

To recap, this demonstration ran a simulated company for two days using the published project. There were eighteen completed tasks, twenty-four skill activations and one hundred twelve recorded trace events, including the two first-day operator decisions. We saw that different departments shared one agent implementation, that full skill instructions were loaded only when selected, and that a completed capability unlocked the next skill. We also saw how a prior-day experiment changed the following day's marketing output. The result is a starting framework for a configurable agent-powered company. Clone the repository, run the demo, inspect its actual traces, and extend it one trusted business integration at a time.
