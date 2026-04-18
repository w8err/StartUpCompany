from dataclasses import dataclass, field
from typing import List

@dataclass
class SettlementReport:
    week: int
    period_weeks: int = 5
    revenue_by_project: dict = field(default_factory=dict)
    total_revenue: int = 0
    salary_total: int = 0
    maintenance_total: int = 0
    debt_repay_total: int = 0
    total_expense: int = 0
    net: int = 0
    cash_before: int = 0
    cash_after: int = 0
    company_value_after: int = 0
    status: str = "ok"      # ok / warning / bankruptcy_risk / bankrupt

    def to_dict(self) -> dict:
        return self.__dict__.copy()


class SettlementSystem:
    SETTLEMENT_INTERVAL = 5

    def __init__(self):
        self.history: List[SettlementReport] = []

    def settle(self, game_state) -> SettlementReport:
        company = game_state.company
        week = game_state.current_week
        report = SettlementReport(week=week, period_weeks=self.SETTLEMENT_INTERVAL)
        report.cash_before = company.cash

        for inst_id, proj in company.projects.items():
            if proj.status == "live":
                weekly = proj.current_revenue_week
                total = weekly * self.SETTLEMENT_INTERVAL
                report.revenue_by_project[inst_id] = {
                    "name": proj.project_name,
                    "weekly": weekly,
                    "total": total,
                    "lifecycle_stage": proj.lifecycle_stage,
                }
                report.total_revenue += total
        company.earn(report.total_revenue)

        report.salary_total = sum(
            e.salary_per_week for e in company.employees.values()
        ) * self.SETTLEMENT_INTERVAL
        report.maintenance_total = (
            company.facility.weekly_maintenance_cost() * self.SETTLEMENT_INTERVAL
        )
        report.debt_repay_total = company.debt_weekly_repay * self.SETTLEMENT_INTERVAL
        if report.debt_repay_total > 0:
            company.debt = max(0, company.debt - report.debt_repay_total)

        report.total_expense = (
            report.salary_total + report.maintenance_total + report.debt_repay_total
        )
        company.spend(report.total_expense)

        report.net = report.total_revenue - report.total_expense
        report.cash_after = company.cash
        report.company_value_after = company.company_value
        report.status = self._judge_status(company)

        if report.status == "bankrupt":
            self._handle_bankruptcy(company)

        self.history.append(report)
        return report

    def _judge_status(self, company) -> str:
        cash = company.cash
        weekly_expense = company.get_weekly_expense()
        if cash < 0:
            return "bankrupt"
        elif cash < weekly_expense * 2:
            return "bankruptcy_risk"
        elif cash < weekly_expense * 5:
            return "warning"
        return "ok"

    def _handle_bankruptcy(self, company):
        to_fire = [eid for eid in company.employees if eid != "emp_player"]
        for eid in to_fire:
            company.fire_employee(eid)
        for proj in company.projects.values():
            proj.status = "terminated"
        company.debt += abs(company.cash)
        company.cash = 0
        company.change_reputation(-30)

    def get_last_report(self) -> dict:
        return self.history[-1].to_dict() if self.history else {}

    def to_dict(self) -> dict:
        return {"history": [r.to_dict() for r in self.history[-5:]]}