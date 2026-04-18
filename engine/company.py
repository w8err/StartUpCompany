from dataclasses import dataclass, field
from typing import Dict, List, Optional
from engine.employee import Employee
from engine.team import Team
from engine.project import ProjectInstance, GrantInstance

REPUTATION_GRADES = [
    (80, "업계리더"),
    (60, "유명"),
    (40, "성장"),
    (20, "신생"),
    (0,  "무명"),
]

@dataclass
class Facility:
    office_level: int = 1
    has_lab: bool = False
    has_cafeteria: bool = False
    has_lounge: bool = False
    has_sleep_room: bool = False
    has_fitness: bool = False
    has_server_room: bool = False
    has_datacenter: bool = False
    has_training_room: bool = False
    has_library: bool = False
    has_meeting_room: bool = False
    has_showroom: bool = False
    has_security_system: bool = False

    OFFICE_CAPS = {1: (1,4), 2: (2,5), 3: (3,6), 4: (4,8), 5: (5,10)}

    def max_teams(self) -> int:
        return self.OFFICE_CAPS[self.office_level][0]

    def max_team_members(self) -> int:
        return self.OFFICE_CAPS[self.office_level][1]

    def weekly_maintenance_cost(self) -> int:
        cost = 0
        if self.has_cafeteria:    cost += 500_000
        if self.has_fitness:      cost += 1_000_000
        if self.has_server_room:  cost += 1_500_000
        if self.has_datacenter:   cost += 5_000_000
        if self.has_showroom:     cost += 500_000
        return cost

    def to_dict(self) -> dict:
        return self.__dict__.copy()


@dataclass
class Research:
    completed: List[str] = field(default_factory=list)
    ongoing_id: Optional[str] = None
    ongoing_start_week: Optional[int] = None
    ongoing_end_week: Optional[int] = None

    def is_completed(self, research_id: str) -> bool:
        return research_id in self.completed

    def start_research(self, research_id: str, start_week: int, duration: int):
        self.ongoing_id = research_id
        self.ongoing_start_week = start_week
        self.ongoing_end_week = start_week + duration

    def check_completion(self, current_week: int) -> Optional[str]:
        if self.ongoing_id and current_week >= self.ongoing_end_week:
            done = self.ongoing_id
            self.completed.append(done)
            self.ongoing_id = None
            self.ongoing_start_week = None
            self.ongoing_end_week = None
            return done
        return None

    def to_dict(self) -> dict:
        return self.__dict__.copy()


@dataclass
class Company:
    company_name: str = "My Startup"
    slogan: str = ""
    founded_week: int = 1

    cash: int = 30_000_000
    company_value: int = 50_000_000
    total_revenue: int = 0
    total_expense: int = 0
    debt: int = 0
    debt_weekly_repay: int = 0
    ipo_target_value: int = 5_000_000_000

    reputation: int = 10

    facility: Facility = field(default_factory=Facility)
    research: Research = field(default_factory=Research)

    teams: Dict[str, Team] = field(default_factory=dict)
    employees: Dict[str, Employee] = field(default_factory=dict)
    projects: Dict[str, ProjectInstance] = field(default_factory=dict)
    grants: Dict[str, GrantInstance] = field(default_factory=dict)
    portfolio: List[str] = field(default_factory=list)

    def get_reputation_grade(self) -> str:
        for threshold, grade in REPUTATION_GRADES:
            if self.reputation >= threshold:
                return grade
        return "무명"

    def change_reputation(self, amount: int):
        self.reputation = max(0, min(100, self.reputation + amount))

    def spend(self, amount: int) -> bool:
        if self.cash >= amount:
            self.cash -= amount
            self.total_expense += amount
            return True
        return False

    def earn(self, amount: int):
        self.cash += amount
        self.total_revenue += amount
        self.company_value = self._calc_company_value()

    def _calc_company_value(self) -> int:
        live_revenue = sum(
            p.current_revenue_week * 52
            for p in self.projects.values()
            if p.status == "live"
        )
        return self.cash + int(live_revenue * 5)

    def add_team(self, team: Team) -> bool:
        if len(self.teams) >= self.facility.max_teams():
            return False
        self.teams[team.team_id] = team
        return True

    def remove_team(self, team_id: str):
        if team_id in self.teams:
            team = self.teams[team_id]
            for eid in list(team.members):
                team.remove_member(eid, self.employees)
            del self.teams[team_id]

    def hire_employee(self, employee: Employee) -> bool:
        self.employees[employee.employee_id] = employee
        return True

    def fire_employee(self, employee_id: str):
        if employee_id in self.employees:
            emp = self.employees[employee_id]
            if emp.assigned_team_id and emp.assigned_team_id in self.teams:
                self.teams[emp.assigned_team_id].remove_member(employee_id, self.employees)
            del self.employees[employee_id]

    def get_weekly_expense(self) -> int:
        salary = sum(e.salary_per_week for e in self.employees.values())
        maintenance = self.facility.weekly_maintenance_cost()
        debt_repay = self.debt_weekly_repay
        return salary + maintenance + debt_repay

    def to_dict(self) -> dict:
        return {
            "company_name": self.company_name,
            "slogan": self.slogan,
            "founded_week": self.founded_week,
            "cash": self.cash,
            "company_value": self.company_value,
            "total_revenue": self.total_revenue,
            "total_expense": self.total_expense,
            "debt": self.debt,
            "ipo_target_value": self.ipo_target_value,
            "reputation": self.reputation,
            "reputation_grade": self.get_reputation_grade(),
            "facility": self.facility.to_dict(),
            "research": self.research.to_dict(),
            "teams": {k: v.to_dict(self.employees) for k, v in self.teams.items()},
            "employees": {k: v.to_dict() for k, v in self.employees.items()},
            "projects": {k: v.to_dict() for k, v in self.projects.items()},
            "grants": {k: v.to_dict() for k, v in self.grants.items()},
            "portfolio": self.portfolio,
            "weekly_expense": self.get_weekly_expense(),
        }