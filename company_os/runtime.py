from dataclasses import dataclass
from .adapters import ADAPTERS, ToolContext


@dataclass
class Agent:
    """The only agent implementation. Persona + allowed scopes are data, not subclasses."""
    persona: dict
    catalog: object
    store: object
    planner: object
    config: dict
    fixtures: dict

    def run(self, day, task):
        def trace(event, detail):
            self.store.trace(day,task["id"],task["role"],event,detail)
        ctx = ToolContext(self.store,day,task,self.persona,self.config,self.fixtures,self.planner)
        self.store.task_status(day,task["id"],"running")
        try:
            trace("agent_started",{"persona":self.persona["name"],"title":self.persona["title"]})
            for _ in range(self.config["max_steps_per_task"]):
                completed = {a["capability"] for a in self.store.artifacts(day,task["id"])}
                remaining = [need for need in task["needs"] if need not in completed]
                if not remaining:
                    break
                metas = self.catalog.discover(self.persona["scopes"],remaining,completed)
                summaries = [m.summary() for m in metas]
                trace("skill_discovery",{"remaining":remaining,"metadata":summaries,"full_instructions_loaded":False})
                if not metas:
                    raise ValueError(f"no permitted skill for {remaining}")
                choice = self.planner.choose(self.persona,task["goal"],summaries,
                                             {"artifacts":ctx.inputs,"prior_feedback":ctx.prior})
                allowed = {m.id:m for m in metas}
                if choice not in allowed:
                    raise PermissionError("planner selected an undiscoverable or unauthorized skill")
                meta = allowed[choice]
                if meta.adapter not in ADAPTERS:
                    raise ValueError("unregistered adapter")
                handler, required_risk = ADAPTERS[meta.adapter]
                if required_risk != meta.risk:
                    raise PermissionError("skill risk does not match adapter policy")
                skill = self.catalog.activate(choice,self.persona["scopes"])
                trace("skill_activated",{"skill":choice,"instruction_chars":len(skill.instructions),"risk":meta.risk})
                result = handler(ctx,skill)
                self.store.artifact(day,task["id"],meta.capability,result)
                trace("skill_completed",{"skill":choice,"capability":meta.capability})
            remaining = set(task["needs"])-{a["capability"] for a in self.store.artifacts(day,task["id"])}
            if remaining:
                raise RuntimeError(f"step limit reached, missing {sorted(remaining)}")
            self.store.task_status(day,task["id"],"done")
            trace("agent_completed",{})
        except Exception as exc:
            self.store.task_status(day,task["id"],"error",f"{type(exc).__name__}: {exc}")
            trace("agent_error",{"type":type(exc).__name__})


class Company:
    def __init__(self,config,fixtures,catalog,store,planner):
        self.config,self.fixtures,self.catalog,self.store,self.planner=config,fixtures,catalog,store,planner
        self.agents={key:Agent(persona,catalog,store,planner,config,fixtures) for key,persona in config["roles"].items()}

    def run_day(self, day):
        self.store.add_task(day,{"id":"kickoff","role":"ceo","goal":"Set company operating priorities and delegate today's work", "needs":["operating plan"]})
        # A bounded scheduler operates a dependency graph. Each role uses Agent.run.
        for _ in range(len(self.config["workflow"])+2):
            tasks=self.store.tasks(day)
            done={t["id"] for t in tasks if t["status"]=="done"}
            ready=[t for t in tasks if t["status"] in ("pending","running") and set(t["deps"])<=done]
            if not ready:
                break
            for task in ready:
                self.agents[task["role"]].run(day,task)
        # Fail closed rather than report success after an upstream failure.
        tasks=self.store.tasks(day)
        for t in tasks:
            if t["status"]=="pending":
                self.store.task_status(day,t["id"],"blocked","Dependency unfinished or cyclic")
        return self.summary(day)

    def summary(self,day):
        artifacts=self.store.artifacts(day)
        digest=next((a["body"] for a in artifacts if a["capability"]=="executive reporting"),None)
        approvals=self.store.approvals(day)
        return {"company":self.config["name"],"date":day,
                "simulation":True,"tasks":[{"id":t["id"],"role":t["role"],"status":t["status"],"error":t["error"]} for t in self.store.tasks(day)],
                "digest":digest,"approvals":approvals,
                "trace_events":len(self.store.traces(day)),
                "actual_external_actions":0}
