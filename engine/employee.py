from dataclasses import dataclass, field
from typing import Optional

MAX_SKILL = 10

# 직종별 개발 파워 계수
DEV_POWER_RATE = {
    "developer": 10,
    "designer":   3,
    "marketer":   2,
    "pm":         4,
    "planner":    5,
}

# 직종별 특수 보너스 계수
PM_BONUS_RATE        = 0.03   # PM: 팀 전체 개발 파워 ×(1 + skill * rate)
QUALITY_BONUS_RATE   = 0.02   # 디자이너: 프로젝트 품질 보너스 (덧셈)
REVENUE_BONUS_RATE   = 0.03   # 마케터: 주간 수익 보너스 (덧셈)
DURATION_BONUS_RATE  = 0.025  # 기획자: 개발 기간 단축 보너스 (덧셈, 진행속도 가속)


@dataclass
class Employee:
    employee_id: str
    name: str
    job_type: str           # developer / designer / marketer / pm / planner
    skill: int              # 1 ~ 10
    motivation: int         # 0 ~ 100
    collaboration: int      # 1 ~ 10
    salary_per_week: int
    joined_week: int = 1
    assigned_team_id: Optional[str] = None
    experience: int = 0
    on_vacation: bool = False
    vacation_until_week: int = 0

    # ------------------------------------------------------------------
    # 스탯 조작
    # ------------------------------------------------------------------

    def xp_to_next_level(self) -> int:
        """다음 레벨업에 필요한 XP. 레벨이 높을수록 조금씩 많아짐."""
        return 80 + (self.skill - 1) * 25

    def change_motivation(self, amount: int):
        self.motivation = max(0, min(100, self.motivation + amount))

    def add_experience(self, amount: int) -> bool:
        """경험치 추가. 레벨업하면 True 반환."""
        if self.skill >= MAX_SKILL:
            return False
        self.experience += amount
        required = self.xp_to_next_level()
        if self.experience >= required:
            self.skill += 1
            self.experience -= required
            return True
        return False

    # ------------------------------------------------------------------
    # 기여 파워 계산
    # ------------------------------------------------------------------

    def get_dev_power(self) -> int:
        """개인 원시 개발 파워 (직종 × 스킬). 휴가 중이면 0."""
        if self.on_vacation:
            return 0
        rate = DEV_POWER_RATE.get(self.job_type, 2)
        return self.skill * rate

    def get_pm_bonus(self) -> float:
        """PM이 팀 전체 개발 파워에 주는 곱 보너스 (0.0 ~ 0.3)."""
        if self.job_type != "pm":
            return 0.0
        return self.skill * PM_BONUS_RATE

    def get_quality_bonus(self) -> float:
        """디자이너가 출시 품질에 주는 가산 보너스."""
        if self.job_type != "designer":
            return 0.0
        return self.skill * QUALITY_BONUS_RATE

    def get_revenue_bonus(self) -> float:
        """마케터가 주간 수익에 주는 가산 보너스."""
        if self.job_type != "marketer":
            return 0.0
        return self.skill * REVENUE_BONUS_RATE

    def get_duration_bonus(self) -> float:
        """기획자가 개발 진행 속도에 주는 가산 보너스."""
        if self.job_type != "planner":
            return 0.0
        return self.skill * DURATION_BONUS_RATE

    # ------------------------------------------------------------------
    # 직렬화
    # ------------------------------------------------------------------

    def to_dict(self) -> dict:
        return {
            "employee_id":    self.employee_id,
            "name":           self.name,
            "job_type":       self.job_type,
            "skill":          self.skill,
            "motivation":     self.motivation,
            "collaboration":  self.collaboration,
            "salary_per_week": self.salary_per_week,
            "joined_week":    self.joined_week,
            "assigned_team_id": self.assigned_team_id,
            "experience":     self.experience,
            "xp_to_next":     self.xp_to_next_level() if self.skill < MAX_SKILL else 0,
            "dev_power":           self.get_dev_power(),
            "pm_bonus":            self.get_pm_bonus(),
            "quality_bonus":       self.get_quality_bonus(),
            "revenue_bonus":       self.get_revenue_bonus(),
            "duration_bonus":      self.get_duration_bonus(),
            "on_vacation":         self.on_vacation,
            "vacation_until_week": self.vacation_until_week,
        }

    @staticmethod
    def from_dict(d: dict) -> "Employee":
        fields = Employee.__dataclass_fields__
        return Employee(**{k: v for k, v in d.items() if k in fields})
