from dataclasses import dataclass, field
from typing import Optional, List
from engine.employee import Employee

MOTIVATION_THRESHOLDS = [
    (80, 1.00),
    (60, 0.85),
    (40, 0.70),
    (0,  0.50),
]

@dataclass
class Team:
    team_id: str
    team_name: str
    formed_week: int = 1
    members: List[str] = field(default_factory=list)          # employee_id 목록
    assigned_project_id: Optional[str] = None

    def get_avg_motivation(self, employees: dict) -> float:
        team_emps = [employees[eid] for eid in self.members if eid in employees]
        if not team_emps:
            return 0.0
        return sum(e.motivation for e in team_emps) / len(team_emps)

    def get_motivation_mult(self, employees: dict) -> float:
        avg = self.get_avg_motivation(employees)
        for threshold, mult in MOTIVATION_THRESHOLDS:
            if avg >= threshold:
                return mult
        return 0.50

    def get_dev_power(self, employees: dict) -> int:
        team_emps = [employees[eid] for eid in self.members if eid in employees]
        if not team_emps:
            return 0
        base_power = sum(e.get_dev_power() for e in team_emps)
        pm_bonus = sum(e.get_pm_bonus() for e in team_emps if e.job_type == "pm")
        power_with_pm = base_power * (1 + pm_bonus)
        mult = self.get_motivation_mult(employees)
        return int(power_with_pm * mult)

    def get_quality_bonus(self, employees: dict) -> float:
        team_emps = [employees[eid] for eid in self.members if eid in employees]
        return sum(e.get_quality_bonus() for e in team_emps)

    def get_revenue_bonus(self, employees: dict) -> float:
        team_emps = [employees[eid] for eid in self.members if eid in employees]
        return sum(e.get_revenue_bonus() for e in team_emps)

    def get_duration_bonus(self, employees: dict) -> float:
        """기획자들의 개발 진행 속도 가산 보너스 합산."""
        team_emps = [employees[eid] for eid in self.members if eid in employees]
        return sum(e.get_duration_bonus() for e in team_emps)

    def get_weekly_salary(self, employees: dict) -> int:
        team_emps = [employees[eid] for eid in self.members if eid in employees]
        return sum(e.salary_per_week for e in team_emps)

    def has_job(self, job_type: str, employees: dict) -> bool:
        team_emps = [employees[eid] for eid in self.members if eid in employees]
        return any(e.job_type == job_type for e in team_emps)

    def count_job(self, job_type: str, employees: dict) -> int:
        team_emps = [employees[eid] for eid in self.members if eid in employees]
        return sum(1 for e in team_emps if e.job_type == job_type)

    def add_member(self, employee_id: str, employees: dict):
        if employee_id not in self.members:
            self.members.append(employee_id)
            if employee_id in employees:
                employees[employee_id].assigned_team_id = self.team_id

    def remove_member(self, employee_id: str, employees: dict):
        if employee_id in self.members:
            self.members.remove(employee_id)
            if employee_id in employees:
                employees[employee_id].assigned_team_id = None

    def to_dict(self, employees: dict = None) -> dict:
        d = {
            "team_id": self.team_id,
            "team_name": self.team_name,
            "formed_week": self.formed_week,
            "members": self.members,
            "assigned_project_id": self.assigned_project_id,
        }
        if employees:
            d["dev_power"] = self.get_dev_power(employees)
            d["avg_motivation"] = round(self.get_avg_motivation(employees), 1)
            d["motivation_mult"] = self.get_motivation_mult(employees)
            d["weekly_salary"] = self.get_weekly_salary(employees)
        return d

    @staticmethod
    def from_dict(d: dict) -> "Team":
        t = Team(team_id=d["team_id"], team_name=d["team_name"])
        t.formed_week = d.get("formed_week", 1)
        t.members = d.get("members", [])
        t.assigned_project_id = d.get("assigned_project_id")
        return t