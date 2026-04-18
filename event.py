import random
from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class EventChoice:
    choice_id: str
    label: str
    cost_action: int = 0
    cost_cash: int = 0
    effect: dict = field(default_factory=dict)

@dataclass
class EventDefinition:
    event_id: str
    name: str
    description: str
    category: str           # tech / market / user / regulation / positive / internal
    target: str             # project_live / company / employee / team
    trigger: str            # random / condition / scheduled
    trigger_condition: Optional[str] = None
    base_prob: float = 0.10
    prob_modifiers: dict = field(default_factory=dict)
    choices: List[EventChoice] = field(default_factory=list)
    ignore_effect: dict = field(default_factory=dict)
    duration_weeks: int = 1
    repeatable: bool = True
    min_week: int = 1

    def to_dict(self) -> dict:
        return self.__dict__.copy()


@dataclass
class ActiveEvent:
    instance_id: str
    event_def_id: str
    event_name: str
    category: str
    description: str
    triggered_week: int
    deadline_week: int
    target_id: Optional[str]
    choices: List[dict]
    ignore_effect: dict
    resolved: bool = False
    chosen_id: Optional[str] = None

    def to_dict(self) -> dict:
        return self.__dict__.copy()


class EventEngine:
    def __init__(self, definitions: List[EventDefinition]):
        self.definitions: dict = {e.event_id: e for e in definitions}
        self.active_events: List[ActiveEvent] = []
        self.history: List[dict] = []
        self._counter: int = 0

    def tick(self, game_state) -> List[ActiveEvent]:
        new_events = []
        company = game_state.company
        week = game_state.current_week

        new_events += self._check_forced_events(company, week)

        for proj in company.projects.values():
            if proj.status == "live":
                evt = self._roll_project_event(proj, company, week)
                if evt:
                    new_events.append(evt)
            elif proj.status == "developing":
                evt = self._roll_dev_project_event(proj, company, week)
                if evt:
                    new_events.append(evt)

        for team in company.teams.values():
            if team.assigned_project_id:
                proj = company.projects.get(team.assigned_project_id)
                if proj and proj.status == "developing":
                    evt = self._roll_team_dev_event(team, company, week)
                    if evt:
                        new_events.append(evt)

        dev_emps = [e for e in company.employees.values()
                    if e.assigned_team_id and not e.on_vacation]
        if dev_emps:
            emp = random.choice(dev_emps)
            evt = self._roll_employee_event(emp, company, week)
            if evt:
                new_events.append(evt)

        # 낡은 서비스 체크 (쇠퇴기 4주 초과한 라이브 프로젝트)
        if "evt_service_aging" in self.definitions:
            for proj in company.projects.values():
                if proj.status == "live":
                    aging_threshold = proj.lifecycle_decline_w + 4
                    if (proj.lifecycle_week_elapsed > aging_threshold
                            and week - proj.last_aging_event_week >= 4):
                        already = any(
                            e.event_def_id == "evt_service_aging"
                            and e.target_id == proj.instance_id
                            for e in self.active_events if not e.resolved
                        )
                        if not already:
                            new_events.append(
                                self._create_active_event(
                                    self.definitions["evt_service_aging"], week, proj.instance_id
                                )
                            )

        company_evt = self._roll_company_event(company, week)
        if company_evt:
            new_events.append(company_evt)

        self.active_events += new_events
        return new_events

    def _check_forced_events(self, company, week) -> list:
        forced = []
        already_active = {e.event_def_id for e in self.active_events if not e.resolved}
        live_projects = [p for p in company.projects.values() if p.status == "live"]
        buggy_proj = next((p for p in live_projects if p.bug_count > 5), None)
        conditions = {
            "evt_cash_crisis":         (company.cash < 5_000_000, None),
            "evt_motivation_collapse": (any(e.motivation < 30 for e in company.employees.values()), None),
            "evt_debt_overdue":        (company.debt > 0 and company.cash < company.debt_weekly_repay, None),
            "evt_bug_cascade":         (buggy_proj is not None, buggy_proj.instance_id if buggy_proj else None),
            "evt_no_revenue":          (len(live_projects) == 0 and week >= 10, None),
        }
        for evt_id, (triggered, target_id) in conditions.items():
            if triggered and evt_id not in already_active and evt_id in self.definitions:
                forced.append(self._create_active_event(self.definitions[evt_id], week, target_id))
        return forced

    def _roll_project_event(self, proj, company, week) -> Optional[ActiveEvent]:
        candidates = [
            d for d in self.definitions.values()
            if d.target == "project_live" and d.trigger == "random" and week >= d.min_week
        ]
        for defn in candidates:
            prob = defn.base_prob
            prob += defn.prob_modifiers.get("bug_count_gt_3", 0) if proj.bug_count > 3 else 0
            prob -= defn.prob_modifiers.get("has_server_room", 0) if company.facility.has_server_room else 0
            prob = max(0.0, min(1.0, prob))
            if random.random() < prob:
                evt = self._create_active_event(defn, week, proj.instance_id)
                # 인수 제안: 동적으로 가격 계산 후 삽입
                if defn.event_id == "evt_acquisition_offer":
                    price = int(proj.accumulated_revenue * 0.5 + proj.current_revenue_week * 30)
                    evt.description = (
                        f"다른 회사에서 '{proj.project_name}'을(를) 인수하겠다는 제안이 왔습니다!\n\n"
                        f"💰 제안 금액: {price:,}원\n"
                        f"(누적 수익 {proj.accumulated_revenue:,}원 × 50% + "
                        f"주간 수익 {proj.current_revenue_week:,}원 × 30주)"
                    )
                    for c in evt.choices:
                        if c["choice_id"] == "choice_sell":
                            c["effect"]["cash"] = price
                return evt
        return None

    def _roll_dev_project_event(self, proj, company, week) -> Optional[ActiveEvent]:
        candidates = [
            d for d in self.definitions.values()
            if d.target == "project_dev" and d.trigger == "random" and week >= d.min_week
        ]
        for defn in candidates:
            if random.random() < defn.base_prob:
                return self._create_active_event(defn, week, proj.instance_id)
        return None

    def _roll_team_dev_event(self, team, company, week) -> Optional[ActiveEvent]:
        candidates = [
            d for d in self.definitions.values()
            if d.target == "team" and d.trigger == "random" and week >= d.min_week
        ]
        for defn in candidates:
            if random.random() < defn.base_prob:
                return self._create_active_event(defn, week, team.team_id)
        return None

    def _roll_employee_event(self, emp, company, week) -> Optional[ActiveEvent]:
        candidates = [
            d for d in self.definitions.values()
            if d.target == "employee" and d.trigger == "random" and week >= d.min_week
        ]
        for defn in candidates:
            if random.random() < defn.base_prob:
                return self._create_active_event(defn, week, emp.employee_id)
        return None

    def _roll_company_event(self, company, week) -> Optional[ActiveEvent]:
        candidates = [
            d for d in self.definitions.values()
            if d.target == "company" and d.trigger == "random" and week >= d.min_week
        ]
        random.shuffle(candidates)
        for defn in candidates:
            if random.random() < defn.base_prob:
                return self._create_active_event(defn, week, None)
        return None

    def _create_active_event(self, defn: EventDefinition, week: int, target_id) -> ActiveEvent:
        self._counter += 1
        return ActiveEvent(
            instance_id=f"evt_{self._counter:04d}",
            event_def_id=defn.event_id,
            event_name=defn.name,
            category=defn.category,
            description=defn.description,
            triggered_week=week,
            deadline_week=week + defn.duration_weeks,
            target_id=target_id,
            choices=[{
                "choice_id": c.choice_id,
                "label": c.label,
                "cost_action": c.cost_action,
                "cost_cash": c.cost_cash,
                "effect": c.effect,
            } for c in defn.choices],
            ignore_effect=defn.ignore_effect,
        )

    def resolve(self, instance_id: str, choice_id: str, game_state) -> dict:
        evt = next((e for e in self.active_events if e.instance_id == instance_id), None)
        if not evt or evt.resolved:
            return {"success": False, "message": "이벤트 없음 또는 이미 처리됨"}
        choice = next((c for c in evt.choices if c["choice_id"] == choice_id), None)
        if not choice:
            return {"success": False, "message": "선택지 없음"}
        if game_state.action_points < choice["cost_action"]:
            return {"success": False, "message": "행동 포인트 부족"}
        if not game_state.company.spend(choice["cost_cash"]):
            return {"success": False, "message": "현금 부족"}
        game_state.action_points -= choice["cost_action"]
        self._apply_effect(choice["effect"], evt.target_id, game_state)
        evt.resolved = True
        evt.chosen_id = choice_id
        self.history.append(evt.to_dict())
        self.active_events.remove(evt)
        return {"success": True, "message": f"이벤트 처리 완료: {evt.event_name}"}

    def apply_ignored(self, current_week: int, game_state):
        expired = [e for e in self.active_events if not e.resolved and current_week > e.deadline_week]
        for evt in expired:
            self._apply_effect(evt.ignore_effect, evt.target_id, game_state)
            evt.resolved = True
            self.history.append({**evt.to_dict(), "ignored": True})
        self.active_events = [e for e in self.active_events if not e.resolved]

    def _apply_effect(self, effect: dict, target_id: Optional[str], game_state):
        company = game_state.company
        if "cash" in effect:
            company.earn(effect["cash"]) if effect["cash"] > 0 else company.spend(abs(effect["cash"]))
        if "reputation" in effect:
            company.change_reputation(effect["reputation"])
        if "company_value" in effect:
            company.company_value = max(0, company.company_value + effect["company_value"])
        if target_id and target_id in company.projects:
            proj = company.projects[target_id]
            if "satisfaction" in effect:
                proj.change_satisfaction(effect["satisfaction"])
            if "bug_count" in effect:
                proj.bug_count = max(0, proj.bug_count + effect["bug_count"])
        if "motivation_all" in effect:
            for emp in company.employees.values():
                emp.change_motivation(effect["motivation_all"])
        if "motivation_team" in effect and target_id:
            team = company.teams.get(target_id)
            if team:
                for eid in team.members:
                    if eid in company.employees:
                        company.employees[eid].change_motivation(effect["motivation_team"])
        # 개발 진행률 변화 (target_id = project instance_id)
        if "progress" in effect and target_id and target_id in company.projects:
            proj = company.projects[target_id]
            proj.progress = max(0.0, min(150.0, proj.progress + effect["progress"]))
        # 직원 휴가 (target_id = employee_id)
        if "vacation" in effect and target_id and target_id in company.employees:
            emp = company.employees[target_id]
            emp.on_vacation = True
            emp.vacation_until_week = game_state.current_week + effect["vacation"]
        # 직원 개인 사기 (target_id = employee_id)
        if "motivation_emp" in effect and target_id and target_id in company.employees:
            company.employees[target_id].change_motivation(effect["motivation_emp"])
        # 팀 이벤트의 진행률 변화 (target_id = team_id → 팀의 프로젝트)
        if "progress_via_team" in effect and target_id and target_id in company.teams:
            team = company.teams[target_id]
            proj = company.projects.get(team.assigned_project_id) if team.assigned_project_id else None
            if proj:
                proj.progress = max(0.0, min(150.0, proj.progress + effect["progress_via_team"]))
        # 직원 아이디어 → 팀의 프로젝트 진행률 (target_id = employee_id)
        if "progress_via_emp" in effect and target_id and target_id in company.employees:
            emp = company.employees[target_id]
            if emp.assigned_team_id:
                team = company.teams.get(emp.assigned_team_id)
                proj = company.projects.get(team.assigned_project_id) if team and team.assigned_project_id else None
                if proj:
                    proj.progress = max(0.0, min(150.0, proj.progress + effect["progress_via_emp"]))
        # 주간 수익 패널티 (운영비 폭등 등)
        if "weekly_penalty" in effect and target_id and target_id in company.projects:
            proj = company.projects[target_id]
            proj.weekly_penalty = effect["weekly_penalty"]
            proj.weekly_penalty_until = game_state.current_week + effect.get("penalty_weeks", 2)
        # revenue_bonus 직접 조정
        if "revenue_bonus_delta" in effect and target_id and target_id in company.projects:
            proj = company.projects[target_id]
            proj.revenue_bonus = max(-0.5, proj.revenue_bonus + effect["revenue_bonus_delta"])
        # 직원 강제 해고
        if "fire_target" in effect and effect["fire_target"] and target_id and target_id in company.employees:
            company.fire_employee(target_id)
        # 모든 라이브 프로젝트 만족도 변경 (경기침체 등)
        if "satisfaction_all_live" in effect:
            for proj in company.projects.values():
                if proj.status == "live":
                    proj.change_satisfaction(effect["satisfaction_all_live"])
        # 직원 스킬 +1
        if "skill_up" in effect and target_id and target_id in company.employees:
            company.employees[target_id].train()
        # 기업가치 % 변경
        if "company_value_pct" in effect:
            company.company_value = int(company.company_value * (1 + effect["company_value_pct"]))
        # 서비스 노후화 패널티 누적
        if "aging_penalty_add" in effect and target_id and target_id in company.projects:
            proj = company.projects[target_id]
            proj.aging_penalty = min(1.0, proj.aging_penalty + effect["aging_penalty_add"])
            proj.last_aging_event_week = game_state.current_week
        # 프로젝트 강제 종료
        if "terminate_project" in effect and target_id and target_id in company.projects:
            proj = company.projects[target_id]
            proj.status = "terminated"
            proj.current_revenue_week = 0

    def get_active(self) -> list:
        return [e.to_dict() for e in self.active_events if not e.resolved]

    def to_dict(self) -> dict:
        return {"active_events": self.get_active(), "history_count": len(self.history)}