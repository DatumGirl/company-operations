"""Trusted, typed tool adapters. Model output never directly calls a write API."""
from dataclasses import dataclass


@dataclass
class ToolContext:
    store: object
    day: str
    task: dict
    persona: dict
    config: dict
    fixtures: dict
    planner: object

    @property
    def prior(self):
        return self.store.previous_feedback(self.day)

    @property
    def inputs(self):
        # Only dependency results and this agent's earlier results are shown.
        allowed = set(self.task["deps"]) | {self.task["id"]}
        return [a for a in self.store.artifacts(self.day) if a["task"] in allowed]

    def draft(self, skill, fallback, additional=None):
        return self.planner.draft(self.persona,self.task["goal"],skill.instructions,
                                  {"artifacts":self.inputs,"prior_feedback":self.prior,
                                   "facts":additional or {}}, fallback)

    def propose(self, action, payload, cost=0):
        return self.store.propose(self.day,self.task["id"],action,payload,cost,
                                  self.config["daily_budget_usd"])


def plan(ctx, skill):
    # The CEO activates an operating-plan skill. Config declares the approved DAG.
    for task in ctx.config["workflow"]:
        ctx.store.add_task(ctx.day, task | {"depends_on":task.get("depends_on",[]) + ["kickoff"]})
    return {"mission":ctx.config["mission"], "task_count":len(ctx.config["workflow"]),
            "prior_learning":ctx.prior, "budget_usd":ctx.config["daily_budget_usd"],
            "priority":ctx.prior.get("next_experiment","Validate a new workflow pain point.")}


def market(ctx, skill):
    signals = ctx.fixtures["market_signals"]
    return {"source":"synthetic fixture", "signals":signals,
            "recommendation":ctx.draft(skill, "Test appointment-follow-up automation with local service businesses.", signals)}


def content(ctx, skill):
    reference = skill.reference("brand.md")
    ctx.store.trace(ctx.day,ctx.task["id"],ctx.task["role"],"reference_loaded",{"skill":skill.meta.id,"reference":"brand.md"})
    variants = ["Stop losing time to appointment reminders. Request a demo of a privacy-first workflow."]
    if ctx.prior:
        variants.append("See how an appointment follow-up workflow works in a short exploratory demo.")
    return {"draft":ctx.draft(skill, variants[0], {"brand":reference,"test_variants":variants}),
            "experiment":ctx.prior.get("next_experiment","Establish a baseline"),
            "variants":variants,"channel":"LinkedIn", "status":"internal draft", "kpi":"qualified demo requests"}


def distribution(ctx, skill):
    draft = next(a["body"] for a in ctx.inputs if a["capability"]=="content strategy")
    key = ctx.propose("publish_campaign",draft,20)
    return {"approval_id":key,"status":"approval required","proposed_spend_usd":20}


def qualify(ctx, skill):
    leads = [lead for lead in ctx.fixtures["leads"] if lead["fit"] >= .75]
    return {"source":"synthetic fixture","qualified":leads,
            "summary":ctx.draft(skill, "Prioritize leads with confirmed workflow pain; validate fit before a demo.", leads)}


def outreach(ctx, skill):
    qualified = next(a["body"]["qualified"] for a in ctx.inputs if a["capability"]=="lead qualification")
    text = ctx.draft(skill,"Would a short discovery call about your repetitive workflow be useful?",qualified)
    key = ctx.propose("contact_leads",{"lead_ids":[x["id"] for x in qualified],"draft":text})
    return {"approval_id":key,"status":"approval required","lead_count":len(qualified)}


def delivery(ctx, skill):
    projects=ctx.fixtures["projects"]
    return {"projects":projects,"next_steps":ctx.draft(skill,"Test failover on P-1; confirm acceptance criteria on P-2.",projects),
            "risk":"No production deployments in this simulation."}


def support(ctx, skill):
    tickets=ctx.fixtures["tickets"]
    return {"tickets":tickets,"triage":ctx.draft(skill,"Escalate T-1 to operations; draft export instructions for T-2.",tickets),
            "status":"internal support draft only"}


def finance(ctx, skill):
    baseline=ctx.fixtures["finance"]
    proposals=ctx.store.approvals(ctx.day)
    pending=sum(a["cost"] for a in proposals if a["status"]=="pending")
    executed=sum(a["cost"] for a in proposals if a["status"]=="simulated_executed")
    return {"source":"synthetic fixture","cash_usd":baseline["cash_usd"],
            "recognized_revenue_usd":baseline["recognized_revenue_usd"],
            "operating_cost_usd":baseline["operating_cost_usd"],
            "operating_profit_usd":baseline["recognized_revenue_usd"]-baseline["operating_cost_usd"],
            "pending_spend_usd":pending,"simulated_approved_spend_usd":executed,
            "remaining_budget_usd":ctx.config["daily_budget_usd"]-pending-executed}


def analytics(ctx, skill):
    m = ctx.fixtures["prior_day_metrics"]
    return {"source":"synthetic prior-day fixture; do not treat as today’s results",
            **m, "ctr":m["clicks"]/max(1,m["impressions"]),
            "click_to_lead":m["qualified_leads"]/max(1,m["clicks"]),
            "lead_to_sale":m["sales"]/max(1,m["qualified_leads"])}


def learn(ctx, skill):
    metrics=next(a["body"] for a in ctx.inputs if a["capability"]=="performance analysis")
    result={"hypothesis":"Test a clearer demo CTA rather than increasing spend.",
            "next_experiment":ctx.draft(skill,"Compare two CTA drafts; collect enough evidence before scaling.",metrics),
            "data_source":metrics["source"]}
    ctx.store.save_feedback(ctx.day,result)
    return result


def report(ctx, skill):
    approvals=ctx.store.approvals(ctx.day)
    return {"company":ctx.config["name"],"day":ctx.day,
            "workstreams":{t["id"]:t["status"] for t in ctx.store.tasks(ctx.day) if t["id"]!=ctx.task["id"]},
            "pending_approvals":[a["id"] for a in approvals if a["status"]=="pending"],
            "summary":ctx.draft(skill,"Prepared market, campaign, sales, operations, customer support, finance and analytics work. Founder review required for distribution and outreach."),
            "next_day_learning":next((a["body"] for a in ctx.inputs if a["capability"]=="learning feedback"),{}),
            "disclaimer":"Simulated company; no real-world actions executed."}


# Explicit allowlist shared by all personas; risk cannot be escalated by skill metadata.
ADAPTERS = {
    "plan": (plan,"internal"), "market": (market,"internal"), "content": (content,"internal"),
    "distribution": (distribution,"approval"), "qualify": (qualify,"internal"),
    "outreach": (outreach,"approval"), "delivery": (delivery,"internal"),
    "support": (support,"internal"), "finance": (finance,"internal"),
    "analytics": (analytics,"internal"), "learn": (learn,"internal"), "report": (report,"internal")
}
