import json
import uuid
import random
from engine.company import Company
from engine.team import Team
from engine.employee import Employee
from engine.project import ProjectInstance, ProjectDefinition
from event import EventEngine
from pool import PoolManager
from settlement import SettlementSystem
from data import ALL_PROJECTS, ALL_EMPLOYEE_TEMPLATES, ALL_EVENTS, ALL_GRANTS

ACTION_COSTS = {
    "upgrade_office":    0,
    "split_team":        2,
    "create_team":       1,
    "move_employee":     0,
    "fire_employee":     0,
    "hire_interview":    2,
    "train_employee":    1,
    "team_workshop":     1,
    "start_project":     2,
    "overtime":          1,
    "early_launch":      1,
    "start_research":    2,
    "investor_meeting":  2,
    "partnership":       2,
}


class GameState:
    def __init__(self):
        self.current_week: int = 1
        self.base_action_points: int = 3
        self.action_points: int = 3
        self.next_settlement_week: int = 5
        self.game_phase: str = "early"
        self.game_over: bool = False
        self.game_over_reason: str = ""
        self.game_won: bool = False
        self.company: Company = Company()

        self.pool_manager = PoolManager(ALL_PROJECTS, ALL_EMPLOYEE_TEMPLATES, ALL_GRANTS)
        self.event_engine  = EventEngine(ALL_EVENTS)
        self.settlement_system = SettlementSystem()

        self._init_game()

    def _init_game(self):
        player = Employee(
            employee_id="emp_player",
            name="나",
            job_type="developer",
            skill=5,
            motivation=80,
            collaboration=4,
            salary_per_week=0,
            joined_week=1,
        )
        self.company.hire_employee(player)
        team = Team(team_id="team_001", team_name="A팀", formed_week=1)
        self.company.add_team(team)
        team.add_member("emp_player", self.company.employees)
        self.pool_manager.refresh(self.current_week, self.company)

    # ── 액션 처리 ─────────────────────────────────────────────────────
    def perform_action(self, action_type: str, params: dict) -> dict:
        if self.game_over or self.game_won:
            return {"success": False, "message": "게임이 종료되었습니다."}
        cost = ACTION_COSTS.get(action_type, 0)
        if self.action_points < cost:
            return {"success": False, "message": f"행동 포인트 부족 ({self.action_points}/{cost}점 필요)"}
        result = self._dispatch_action(action_type, params)
        if result.get("success"):
            self.action_points -= cost
        return result

    def _dispatch_action(self, action_type: str, params: dict) -> dict:
        handlers = {
            "hire_interview":  self._action_hire,
            "train_employee":  self._action_train,
            "team_workshop":   self._action_workshop,
            "start_project":   self._action_start_project,
            "overtime":        self._action_overtime,
            "early_launch":    self._action_early_launch,
            "start_research":  self._action_start_research,
            "move_employee":   self._action_move_employee,
            "create_team":     self._action_create_team,
            "fire_employee":   self._action_fire_employee,
            "upgrade_office":  self._action_upgrade_office,
            "link_grant":      self._action_link_grant,
        }
        handler = handlers.get(action_type)
        if handler:
            return handler(params)
        return {"success": False, "message": f"알 수 없는 행동: {action_type}"}

    def _action_hire(self, params: dict) -> dict:
        employee_id = params.get("employee_id")
        candidate = next((e for e in self.pool_manager.hire_pool if e["employee_id"] == employee_id), None)
        if not candidate:
            return {"success": False, "message": "채용풀에 없는 후보입니다"}
        emp = Employee(**{k: v for k, v in candidate.items() if k in Employee.__dataclass_fields__})
        emp.joined_week = self.current_week
        self.company.hire_employee(emp)
        self.pool_manager.hire_pool.remove(candidate)
        return {"success": True, "message": f"{emp.name} 입사 완료! 팀에 배정해 주세요."}

    def _action_train(self, params: dict) -> dict:
        emp_id = params.get("employee_id")
        cost = 500_000
        xp_boost = 50
        if emp_id not in self.company.employees:
            return {"success": False, "message": "직원을 찾을 수 없습니다"}
        emp = self.company.employees[emp_id]
        if emp.on_vacation:
            return {"success": False, "message": f"{emp.name}은(는) 현재 휴가 중입니다"}
        from engine.employee import MAX_SKILL
        if emp.skill >= MAX_SKILL:
            return {"success": False, "message": f"{emp.name}은(는) 이미 최대 레벨입니다"}
        if not self.company.spend(cost):
            return {"success": False, "message": f"현금 부족 (필요: {cost:,}원)"}
        leveled_up = emp.add_experience(xp_boost)
        needed = emp.xp_to_next_level()
        if leveled_up:
            return {"success": True, "message": f"{emp.name} 훈련 완료 — 스킬 Lv{emp.skill}로 레벨업!"}
        return {"success": True, "message": f"{emp.name} 훈련 완료 — XP +{xp_boost} ({emp.experience}/{needed})"}

    def _action_workshop(self, params: dict) -> dict:
        team_id = params.get("team_id")
        cost = 300_000
        if team_id not in self.company.teams:
            return {"success": False, "message": "팀을 찾을 수 없습니다"}
        if not self.company.spend(cost):
            return {"success": False, "message": f"현금 부족 (필요: {cost:,}원)"}
        team = self.company.teams[team_id]
        for eid in team.members:
            if eid in self.company.employees:
                self.company.employees[eid].change_motivation(10)
        return {"success": True, "message": f"{team.team_name} 워크샵 완료! 팀 사기 +10"}

    def _action_start_project(self, params: dict) -> dict:
        project_def_id = params.get("project_def_id")
        team_id = params.get("team_id")
        proj_def = next((p for p in self.pool_manager.project_pool if p["project_id"] == project_def_id), None)
        if not proj_def:
            return {"success": False, "message": "프로젝트 풀에 없는 프로젝트입니다"}
        team = self.company.teams.get(team_id)
        if not team:
            return {"success": False, "message": "팀을 찾을 수 없습니다"}
        if team.assigned_project_id:
            return {"success": False, "message": f"{team.team_name}은 이미 다른 프로젝트를 진행중입니다"}
        dev_power = team.get_dev_power(self.company.employees)
        if dev_power < proj_def["req_dev_power"]:
            return {"success": False, "message": f"개발 파워 부족 (보유 {dev_power} / 필요 {proj_def['req_dev_power']})"}
        inst_id = f"inst_{uuid.uuid4().hex[:6]}"
        inst = ProjectInstance(
            instance_id=inst_id,
            project_def_id=project_def_id,
            project_name=proj_def["name"],
            assigned_team_id=team_id,
            started_week=self.current_week,
            req_dev_power=proj_def["req_dev_power"],
            dev_duration_weeks=proj_def["dev_duration_weeks"],
            base_revenue=proj_def.get("revenue_base", 500_000),
            viral_chance=proj_def.get("viral_chance", 0.05),
            difficulty_stars=proj_def.get("difficulty_stars", 2),
            lifecycle_growth_w=proj_def.get("lifecycle_growth_w", 3),
            lifecycle_peak_w=proj_def.get("lifecycle_peak_w", 8),
            lifecycle_decline_w=proj_def.get("lifecycle_decline_w", 14),
        )
        self.company.projects[inst_id] = inst
        team.assigned_project_id = inst_id
        self.pool_manager.project_pool.remove(proj_def)
        return {"success": True, "message": f"'{proj_def['name']}' 프로젝트 착수! ({proj_def['dev_duration_weeks']}주 예상)", "instance_id": inst_id}

    def _action_overtime(self, params: dict) -> dict:
        team_id = params.get("team_id")
        team = self.company.teams.get(team_id)
        if not team or not team.assigned_project_id:
            return {"success": False, "message": "진행중인 프로젝트가 없는 팀입니다"}
        proj = self.company.projects.get(team.assigned_project_id)
        if not proj or proj.status != "developing":
            return {"success": False, "message": "개발중인 프로젝트가 없습니다"}
        if proj.overtime_applied:
            return {"success": False, "message": "이미 이번 주 야근이 적용됐습니다"}
        proj.overtime_applied = True
        for eid in team.members:
            if eid in self.company.employees:
                self.company.employees[eid].change_motivation(-15)
        return {"success": True, "message": f"{team.team_name} 야근 지시 — 이번 주 개발 파워 ×1.5, 사기 -15"}

    def _action_early_launch(self, params: dict) -> dict:
        inst_id = params.get("instance_id")
        proj = self.company.projects.get(inst_id)
        if not proj or proj.status != "developing":
            return {"success": False, "message": "개발중인 프로젝트가 없습니다"}
        proj.early_launch_flag = True
        self._launch_project(proj)
        return {"success": True, "message": f"'{proj.project_name}' 조기 출시! 수익이 ×0.7 적용됩니다"}

    def _action_start_research(self, params: dict) -> dict:
        research_id = params.get("research_id")
        cost = params.get("cost", 0)
        duration = params.get("duration", 4)
        if not self.company.facility.has_lab:
            return {"success": False, "message": "연구실이 없습니다 (시설 업그레이드 필요)"}
        if self.company.research.ongoing_id:
            return {"success": False, "message": f"이미 '{self.company.research.ongoing_id}' 연구가 진행중입니다"}
        if not self.company.spend(cost):
            return {"success": False, "message": f"현금 부족 (필요: {cost:,}원)"}
        self.company.research.start_research(research_id, self.current_week, duration)
        return {"success": True, "message": f"'{research_id}' 연구 시작 ({duration}주 소요)"}

    def _action_move_employee(self, params: dict) -> dict:
        emp_id = params.get("employee_id")
        to_team_id = params.get("to_team_id")
        emp = self.company.employees.get(emp_id)
        if not emp:
            return {"success": False, "message": "직원을 찾을 수 없습니다"}
        if emp.on_vacation:
            return {"success": False, "message": f"{emp.name}은(는) 현재 휴가 중입니다"}
        if emp.assigned_team_id and emp.assigned_team_id in self.company.teams:
            self.company.teams[emp.assigned_team_id].remove_member(emp_id, self.company.employees)
        if to_team_id and to_team_id in self.company.teams:
            self.company.teams[to_team_id].add_member(emp_id, self.company.employees)
            team_name = self.company.teams[to_team_id].team_name
            return {"success": True, "message": f"{emp.name} → {team_name} 배정 완료"}
        return {"success": True, "message": f"{emp.name} 미배정 상태로 변경"}

    def _action_create_team(self, params: dict) -> dict:
        team_name = params.get("team_name", "새 팀").strip()
        if not team_name:
            return {"success": False, "message": "팀 이름을 입력해 주세요"}
        if len(self.company.teams) >= self.company.facility.max_teams():
            return {"success": False, "message": f"최대 팀 수 초과 — 사무실 레벨 {self.company.facility.office_level} 기준 최대 {self.company.facility.max_teams()}팀"}
        team_id = f"team_{uuid.uuid4().hex[:4]}"
        team = Team(team_id=team_id, team_name=team_name, formed_week=self.current_week)
        self.company.add_team(team)
        return {"success": True, "message": f"'{team_name}' 팀 생성 완료!", "team_id": team_id}

    OFFICE_UPGRADE_COST = {1: 5_000_000, 2: 15_000_000, 3: 40_000_000, 4: 100_000_000}

    def _action_upgrade_office(self, params: dict) -> dict:
        level = self.company.facility.office_level
        if level >= 5:
            return {"success": False, "message": "이미 최고 레벨 사무실입니다"}
        cost = self.OFFICE_UPGRADE_COST[level]
        if not self.company.spend(cost):
            return {"success": False, "message": f"현금 부족 (필요: {cost:,}원)"}
        self.company.facility.office_level += 1
        new = self.company.facility.office_level
        caps = self.company.facility.OFFICE_CAPS[new]
        return {"success": True, "message": f"사무실 Lv{new} 업그레이드 완료! 최대 {caps[0]}팀 / 팀당 {caps[1]}명"}

    def _action_fire_employee(self, params: dict) -> dict:
        emp_id = params.get("employee_id")
        if emp_id == "emp_player":
            return {"success": False, "message": "본인은 해고할 수 없습니다"}
        if emp_id not in self.company.employees:
            return {"success": False, "message": "직원을 찾을 수 없습니다"}
        emp = self.company.employees[emp_id]
        if emp.on_vacation:
            return {"success": False, "message": f"{emp.name}은(는) 현재 휴가 중입니다"}
        name = emp.name
        self.company.fire_employee(emp_id)
        # 해고 시 팀원 사기 소폭 감소
        for e in self.company.employees.values():
            e.change_motivation(-5)
        return {"success": True, "message": f"{name} 해고 완료. 팀원 사기 -5"}

    # ── 주 진행 ───────────────────────────────────────────────────────
    def advance_week(self) -> dict:
        if self.game_over or self.game_won:
            return {"week": self.current_week, "action_points": 0, "log": [], "state": self.to_dict()}

        log = []

        # 1. 개발 진행
        for proj in list(self.company.projects.values()):
            if proj.status == "developing":
                team = self.company.teams.get(proj.assigned_team_id)
                if not team:
                    continue
                dev_power = team.get_dev_power(self.company.employees)
                duration_bonus = team.get_duration_bonus(self.company.employees)
                effective_duration = max(1, int(proj.dev_duration_weeks / (1 + duration_bonus)))
                proj.advance_progress(dev_power, proj.req_dev_power, effective_duration)
                if proj.can_launch():
                    self._launch_project(proj)
                    log.append(f"🚀 '{proj.project_name}' 출시 완료! (품질: {proj.get_launch_quality()})")
                proj.overtime_applied = False

        # 2. 라이브 프로젝트 수익
        for proj in self.company.projects.values():
            if proj.status == "live":
                proj.lifecycle_week_elapsed += 1
                proj.update_lifecycle_stage(
                    peak_w=proj.lifecycle_peak_w,
                    decline_w=proj.lifecycle_decline_w,
                )
                revenue, share = proj.calc_weekly_revenue(
                    base_revenue=int(proj.base_revenue * proj.launch_mult),
                    growth_w=proj.lifecycle_growth_w,
                    peak_w=proj.lifecycle_peak_w,
                    decline_w=proj.lifecycle_decline_w,
                    decay_rate=0.08,
                    quality_bonus=proj.quality_bonus,
                    revenue_bonus=proj.revenue_bonus,
                )
                proj.current_revenue_week = revenue
                proj.accumulated_revenue  += revenue
                proj.revenue_share_paid   += share

                # 주간 패널티 (운영비 폭등 등)
                if proj.weekly_penalty > 0 and self.current_week <= proj.weekly_penalty_until:
                    self.company.spend(proj.weekly_penalty)
                    proj.current_revenue_week -= proj.weekly_penalty
                    log.append(f"💸 '{proj.project_name}' 운영비 폭등 — {proj.weekly_penalty:,}원 추가 지출")
                elif proj.weekly_penalty > 0:
                    proj.weekly_penalty = 0

                # aging 100% → 자동 종료
                if proj.aging_penalty >= 1.0:
                    proj.status = "terminated"
                    proj.current_revenue_week = 0
                    log.append(f"💀 '{proj.project_name}' 수익 완전 소멸 — 서비스 자동 종료")
                    continue

                # 바이럴 체크
                if (proj.viral_chance > 0
                        and self.current_week >= proj.viral_cooldown_week
                        and random.random() < proj.viral_chance):
                    mult = random.uniform(2.0, 3.0)
                    bonus = int(revenue * (mult - 1))
                    proj.current_revenue_week += bonus
                    proj.accumulated_revenue  += bonus
                    proj.change_satisfaction(15)
                    proj.viral_cooldown_week = self.current_week + 4
                    log.append(f"🔥 '{proj.project_name}' 바이럴! 이번 주 수익 {mult:.1f}배")

        # 3. 직원 경험치 + 휴가 만료 체크
        for emp in self.company.employees.values():
            if not emp.on_vacation and emp.assigned_team_id:
                team = self.company.teams.get(emp.assigned_team_id)
                if team:
                    proj = self.company.projects.get(team.assigned_project_id) if team.assigned_project_id else None
                    if proj and proj.status == "developing":
                        xp = 15
                    elif proj and proj.status == "live":
                        xp = 8
                    else:
                        xp = 3
                else:
                    xp = 3
                leveled_up = emp.add_experience(xp)
                if leveled_up:
                    log.append(f"⬆️ '{emp.name}' 스킬 Lv{emp.skill}로 레벨업!")
            if emp.on_vacation and self.current_week >= emp.vacation_until_week:
                emp.on_vacation = False
                log.append(f"🏖️ '{emp.name}' 휴가 복귀")

        # 4. 연구 완료 체크
        done = self.company.research.check_completion(self.current_week)
        if done:
            log.append(f"🔬 연구 완료: {done}")

        # 5. 지원사업 기한 체크
        for grant in list(self.company.grants.values()):
            if grant.status == "pending" and self.current_week > grant.expire_week:
                grant.status = "failed"
                self.company.spend(grant.grant_amount)
                self.company.change_reputation(-10)
                log.append(f"❌ '{grant.grant_name}' 기한 초과 — 지원금 {grant.grant_amount:,}원 반납, 평판 -10")

        new_events = self.event_engine.tick(self)
        self.event_engine.apply_ignored(self.current_week, self)
        for evt in new_events:
            log.append(f"❗ 이벤트 발생: {evt.event_name}")

        # 7. 5주 정산
        settle_result = None
        if self.current_week >= self.next_settlement_week:
            report = self.settlement_system.settle(self)
            self.next_settlement_week += 5
            settle_result = report.to_dict()
            net = report.net
            sign = "+" if net >= 0 else ""
            log.append(f"💰 정산 완료 — 수익 {report.total_revenue:,}원 / 지출 {report.total_expense:,}원 / 순이익 {sign}{net:,}원")
            if report.status == "bankrupt":
                self.game_over = True
                self.game_over_reason = "파산"
                log.append("💀 파산 — 게임 오버")
            elif report.status == "bankruptcy_risk":
                log.append("⚠️ 위험 — 현금이 주간 지출의 2배 미만입니다!")

        # 7. 풀 갱신
        self.current_week += 1
        pool_log = self.pool_manager.refresh(self.current_week, self.company)
        log.extend(pool_log.get("log", []))

        # 8. AP 갱신
        bonus_ap = 0
        if self.company.research.is_completed("research_hr"):       bonus_ap += 1
        if self.company.research.is_completed("research_strategy"): bonus_ap += 1
        self.action_points = self.base_action_points + bonus_ap

        # 9. 게임 페이즈 & 승리 체크
        self._update_game_phase()

        return {
            "week": self.current_week,
            "action_points": self.action_points,
            "log": log,
            "new_events": [e.to_dict() for e in new_events],
            "settle_result": settle_result,
            "state": self.to_dict(),
        }

    def _launch_project(self, proj: ProjectInstance):
        proj.status = "live"
        proj.launched_week = self.current_week

        # 출시 품질 멀티플라이어
        quality = proj.get_launch_quality()
        proj.launch_mult = {"perfect": 1.5, "early": 0.7}.get(quality, 1.0)

        # 팀 보너스 저장 (출시 시점 팀 구성 기준)
        team = self.company.teams.get(proj.assigned_team_id)
        if team:
            proj.quality_bonus  = team.get_quality_bonus(self.company.employees)
            proj.revenue_bonus  = team.get_revenue_bonus(self.company.employees)
            self.company.teams[proj.assigned_team_id].assigned_project_id = None

        rep_delta = {"perfect": 3, "normal": 1, "early": -2}[quality] * proj.difficulty_stars
        self.company.change_reputation(rep_delta)

    def _update_game_phase(self):
        v = self.company.company_value
        t = self.company.ipo_target_value
        if v >= t:
            self.game_won = True
            self.game_phase = "ipo"
        elif v >= t * 0.5:
            self.game_phase = "endgame"
        elif v >= t * 0.2:
            self.game_phase = "late"
        elif v >= t * 0.05:
            self.game_phase = "mid"
        else:
            self.game_phase = "early"

    def _action_link_grant(self, params: dict) -> dict:
        grant_id  = params.get("grant_id")
        proj_id   = params.get("project_id")
        grant = self.company.grants.get(grant_id)
        if not grant or grant.status != "pending":
            return {"success": False, "message": "연동 가능한 지원사업이 없습니다"}
        proj = self.company.projects.get(proj_id)
        if not proj or proj.status != "developing":
            return {"success": False, "message": "개발중인 프로젝트를 선택해야 합니다"}
        # 조건 체크 (AI 펀드는 AI-ML 프로젝트만)
        axes = grant.axes_fixed
        if axes:
            pass  # 추후 프로젝트 정의와 비교 가능
        grant.status = "active"
        grant.linked_project_instance_id = proj_id
        proj.grant_instance_id  = grant_id
        proj.revenue_share_rate = grant.revenue_share_rate
        proj.revenue_share_cap  = grant.revenue_share_cap
        return {"success": True, "message": f"'{proj.project_name}'에 '{grant.grant_name}' 연동 완료! 수익의 {int(grant.revenue_share_rate*100)}%가 상환됩니다"}

    # ── 이벤트 처리 ───────────────────────────────────────────────────
    def resolve_event(self, instance_id: str, choice_id: str) -> dict:
        # 해결 전에 이벤트 정보 저장 (start_grant 처리용)
        evt = next((e for e in self.event_engine.active_events if e.instance_id == instance_id), None)
        result = self.event_engine.resolve(instance_id, choice_id, self)
        if result.get("success") and evt:
            choice = next((c for c in evt.choices if c["choice_id"] == choice_id), None)
            if choice and "start_grant" in choice.get("effect", {}):
                self._activate_grant(choice["effect"]["start_grant"])
        return result

    def _activate_grant(self, grant_id: str):
        from data import ALL_GRANTS
        from engine.project import GrantInstance
        grant_def = next((g for g in ALL_GRANTS if g["grant_id"] == grant_id), None)
        if not grant_def or grant_id in self.company.grants:
            return
        inst = GrantInstance(
            grant_id=grant_id,
            grant_name=grant_def["grant_name"],
            grant_agency=grant_def["grant_agency"],
            axes_fixed=grant_def["axes_fixed"],
            grant_amount=grant_def["grant_amount"],
            grant_repay=grant_def["grant_repay"],
            checkpoints=grant_def["checkpoints"],
            checkpoint_scores=grant_def.get("checkpoint_scores", []),
            revenue_share_rate=grant_def["revenue_share_rate"],
            revenue_share_cap=grant_def["revenue_share_cap"],
            req_min_team_size=grant_def["req_min_team_size"],
            req_reputation=grant_def["req_reputation"],
            exclusive_team=grant_def["exclusive_team"],
            expire_week=self.current_week + 3,
            status="pending",
        )
        self.company.grants[grant_id] = inst

    # ── 직렬화 ────────────────────────────────────────────────────────
    def to_dict(self) -> dict:
        return {
            "current_week":          self.current_week,
            "action_points":         self.action_points,
            "next_settlement_week":  self.next_settlement_week,
            "game_phase":            self.game_phase,
            "game_over":             self.game_over,
            "game_over_reason":      self.game_over_reason,
            "game_won":              self.game_won,
            "company":               self.company.to_dict(),
        }

    def save(self, path: str = "saves/game_state.json"):
        import os
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, ensure_ascii=False, indent=2)
