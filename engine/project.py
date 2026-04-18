from dataclasses import dataclass, field
from typing import Optional, List

LIFECYCLE_STAGES = ["growth", "peak", "decline", "ended"]

@dataclass
class ProjectDefinition:
    """카탈로그에 존재하는 프로젝트 정의 (불변)"""
    project_id: str
    name: str
    service_type: str
    domain: str
    platform: str
    biz_model: str
    tech_focus: str
    description: str = ""
    flavor_text: str = ""
    req_dev_power: int = 80
    req_research: List[str] = field(default_factory=list)
    req_job_developer: int = 1
    req_job_designer: int = 0
    req_job_marketer: int = 0
    req_job_pm: int = 0
    req_reputation: int = 0
    req_cash: int = 0
    dev_duration_weeks: int = 4
    revenue_base: int = 800_000
    revenue_variance: str = "stable"
    revenue_random_range: List[float] = field(default_factory=lambda: [0.5, 2.5])
    launch_perfect_mult: float = 1.5
    launch_early_mult: float = 0.7
    lifecycle_weeks: int = 20
    lifecycle_growth_w: int = 3
    lifecycle_peak_w: int = 8
    lifecycle_decline_w: int = 14
    lifecycle_extend: bool = True
    update_extend_weeks: int = 4
    revenue_decay_rate: float = 0.08
    bonus_designer_rate: float = 0.03
    bonus_marketer_rate: float = 0.04
    risk_level: str = "normal"
    regulation_risk: bool = False
    viral_chance: float = 0.05
    difficulty_stars: int = 2
    reputation_add: int = 5
    reputation_fail_sub: int = -10
    company_value_add: int = 500_000
    weight_in_pool: int = 10
    available_from_week: int = 1

    def to_dict(self) -> dict:
        return self.__dict__.copy()


@dataclass
class ProjectInstance:
    """플레이어가 착수한 프로젝트 인스턴스 (개발중 / 서비스중)"""
    instance_id: str
    project_def_id: str
    project_name: str
    assigned_team_id: Optional[str] = None
    started_week: int = 1
    status: str = "developing"      # developing / live / terminated
    req_dev_power: int = 80
    dev_duration_weeks: int = 4
    base_revenue: int = 500_000
    launch_mult: float = 1.0
    quality_bonus: float = 0.0
    revenue_bonus: float = 0.0

    progress: float = 0.0
    bug_count: int = 0
    overtime_applied: bool = False
    early_launch_flag: bool = False
    grant_instance_id: Optional[str] = None

    viral_chance: float = 0.05
    viral_cooldown_week: int = 0
    difficulty_stars: int = 2
    lifecycle_growth_w: int = 3
    lifecycle_peak_w: int = 8
    lifecycle_decline_w: int = 14
    weekly_penalty: int = 0
    weekly_penalty_until: int = 0
    aging_penalty: float = 0.0
    last_aging_event_week: int = 0

    launched_week: Optional[int] = None
    lifecycle_stage: str = "growth"
    lifecycle_week_elapsed: int = 0
    current_revenue_week: int = 0
    accumulated_revenue: int = 0
    user_satisfaction: int = 85
    update_count: int = 0
    last_update_week: Optional[int] = None
    lifecycle_extended_total: int = 0
    revenue_share_rate: float = 0.0
    revenue_share_paid: int = 0
    revenue_share_cap: int = 0

    def advance_progress(self, dev_power: int, req_dev_power: int, duration: int):
        progress_per_week = 100.0 / duration
        power_ratio = dev_power / req_dev_power
        gain = progress_per_week * power_ratio
        if self.overtime_applied:
            gain *= 1.5
        self.progress = min(150.0, self.progress + gain)

    def can_launch(self) -> bool:
        return self.progress >= 100.0 or self.early_launch_flag

    def get_launch_quality(self) -> str:
        if self.early_launch_flag:
            return "early"
        elif self.progress >= 120.0:
            return "perfect"
        else:
            return "normal"

    def calc_weekly_revenue(self, base_revenue: int, growth_w: int,
                             peak_w: int, decline_w: int,
                             decay_rate: float, quality_bonus: float,
                             revenue_bonus: float):
        w = self.lifecycle_week_elapsed
        satisfaction_mult = 0.5 + (self.user_satisfaction / 100) * 0.5
        bug_penalty = max(0.0, 1.0 - self.bug_count * 0.05)

        if w < growth_w:
            curve_mult = 0.3 + (w / growth_w) * 0.7
        elif w < peak_w:
            curve_mult = 1.0
        elif w < decline_w:
            curve_mult = 1.0 - ((w - peak_w) / (decline_w - peak_w)) * 0.3
        else:
            weeks_in_decline = w - decline_w
            curve_mult = max(0.1, 0.7 * ((1 - decay_rate) ** weeks_in_decline))

        revenue = int(base_revenue * curve_mult * satisfaction_mult * bug_penalty)
        revenue = int(revenue * (1 + quality_bonus + revenue_bonus))

        share = int(revenue * self.revenue_share_rate)
        if self.revenue_share_cap > 0 and self.revenue_share_paid >= self.revenue_share_cap:
            share = 0

        aged_revenue = int(revenue * (1.0 - self.aging_penalty))
        return max(0, aged_revenue - share), share

    def update_lifecycle_stage(self, peak_w: int, decline_w: int):
        w = self.lifecycle_week_elapsed
        if w < peak_w:
            self.lifecycle_stage = "growth"
        elif w < decline_w:
            self.lifecycle_stage = "peak"
        else:
            self.lifecycle_stage = "decline"

    def change_satisfaction(self, amount: int):
        self.user_satisfaction = max(0, min(100, self.user_satisfaction + amount))

    def to_dict(self) -> dict:
        return self.__dict__.copy()

    @staticmethod
    def from_dict(d: dict) -> "ProjectInstance":
        inst = ProjectInstance(
            instance_id=d["instance_id"],
            project_def_id=d["project_def_id"],
            project_name=d["project_name"],
        )
        for k, v in d.items():
            if hasattr(inst, k):
                setattr(inst, k, v)
        return inst


@dataclass
class GrantInstance:
    """지원사업 인스턴스"""
    grant_id: str
    grant_name: str
    grant_agency: str
    axes_fixed: dict
    grant_amount: int
    grant_repay: int
    checkpoints: List[int] = field(default_factory=list)
    checkpoint_scores: List[float] = field(default_factory=list)
    revenue_share_rate: float = 0.20
    revenue_share_cap: int = 0
    req_min_team_size: int = 3
    req_reputation: int = 20
    exclusive_team: bool = True
    expire_week: int = 999
    linked_project_instance_id: Optional[str] = None
    status: str = "available"
    checkpoints_passed: int = 0

    def get_next_checkpoint(self, started_week: int, current_week: int) -> Optional[dict]:
        idx = self.checkpoints_passed
        if idx >= len(self.checkpoints):
            return None
        target_week = started_week + self.checkpoints[idx]
        if current_week >= target_week:
            return {
                "index": idx,
                "required_progress": self.checkpoint_scores[idx],
                "week": target_week,
            }
        return None

    def to_dict(self) -> dict:
        return self.__dict__.copy()