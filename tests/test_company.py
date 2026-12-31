import json
from pathlib import Path
import tempfile
import unittest

from company_os.catalog import SkillCatalog
from company_os.planner import DemoPlanner
from company_os.runtime import Company
from company_os.store import Store

ROOT=Path(__file__).resolve().parents[1]


class CompanyTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store=Store(Path(self.tmp.name)/"test.sqlite")
        self.addCleanup(self.store.db.close)
        self.config=json.loads((ROOT/"config/company.json").read_text())
        fixtures=json.loads((ROOT/"config/fixtures.json").read_text())
        self.catalog=SkillCatalog(ROOT/"skills")
        self.company=Company(self.config,fixtures,self.catalog,self.store,DemoPlanner())

    def test_progressive_discovery(self):
        candidates=self.catalog.discover(["research"],["market research"])
        self.assertEqual([m.id for m in candidates],["market-research","market-research-lite"])
        self.assertEqual(self.catalog.loaded,[])
        result=self.company.run_day("2027-01-01")
        self.assertTrue(all(t["status"]=="done" for t in result["tasks"]))
        self.assertEqual(len(result["tasks"]),9)
        self.assertNotIn("market-research-lite",self.catalog.loaded)
        self.assertEqual(len(set(type(x) for x in self.company.agents.values())),1)
        trace=self.store.traces("2027-01-01")
        self.assertTrue(any(t["event"]=="reference_loaded" for t in trace))
        for t in trace:
            if t["event"]=="skill_discovery":
                self.assertFalse(t["detail"]["full_instructions_loaded"])
        self.assertEqual(result["actual_external_actions"],0)

    def test_persona_scopes_and_preconditions(self):
        with self.assertRaises(PermissionError):
            self.catalog.activate("distribution-proposal",["research"])
        self.assertEqual(self.catalog.discover(["marketing"],["distribution proposal"]),[])
        self.assertEqual(len(self.catalog.discover(["marketing"],["distribution proposal"],["content strategy"])),1)

    def test_approvals_and_idempotency(self):
        result=self.company.run_day("2027-01-01")
        approvals=result["approvals"]
        self.assertEqual(len(approvals),2)
        self.assertTrue(all(a["status"]=="pending" for a in approvals))
        first=approvals[0]["id"]
        self.assertEqual(self.store.decide(first,True),"simulated_executed")
        with self.assertRaises(ValueError): self.store.decide(first,True)
        again=self.company.run_day("2027-01-01")
        self.assertEqual(len(again["approvals"]),2)
        self.assertEqual(again["approvals"][0]["status"],"simulated_executed")
        self.assertEqual(again["actual_external_actions"],0)

    def test_budget_and_feedback(self):
        self.company.run_day("2027-01-01")
        with self.assertRaises(ValueError):
            self.store.propose("2027-01-01","x","test",{},30,40)
        second=self.company.run_day("2027-01-02")
        kickoff=self.store.artifacts("2027-01-02","kickoff")[0]["body"]
        self.assertTrue(kickoff["prior_learning"])
        self.assertTrue(all(t["status"]=="done" for t in second["tasks"]))

    def test_model_cannot_select_arbitrary_skill(self):
        class BadPlanner(DemoPlanner):
            def choose(self,*args): return "distribution-proposal"
        self.company.planner=BadPlanner()
        for agent in self.company.agents.values(): agent.planner=self.company.planner
        result=self.company.run_day("2027-01-01")
        self.assertEqual(result["tasks"][0]["status"],"error")
        self.assertEqual(result["actual_external_actions"],0)
        self.assertFalse(result["approvals"])

    def test_loop_bound(self):
        self.config["max_steps_per_task"]=1
        result=self.company.run_day("2027-01-01")
        statuses={t["id"]:t["status"] for t in result["tasks"]}
        self.assertEqual(statuses["campaign"],"error")
        self.assertEqual(statuses["digest"],"blocked")
        self.assertEqual(result["actual_external_actions"],0)

if __name__=="__main__":
    unittest.main()
