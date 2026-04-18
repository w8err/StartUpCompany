import random
from typing import List, Optional

class PoolManager:
    def __init__(self, all_projects: list, all_employees: list, all_grants: list):
        self.all_projects = all_projects
        self.all_employees = all_employees
        self.all_grants = all_grants
        self.project_pool: list = []
        self.hire_pool: list = []
        self.active_grants: list = []
        self.current_trend_domain: str = ""
        self.trend_change_week: int = 8
        self.trend_domains = [
            "AI/ML", "헬스케어", "핀테크", "에듀테크",
            "커머스", "소셜", "보안", "공공", "엔터"
        ]
        self._emp_counter: int = 0

    def refresh(self, current_week: int, company) -> dict:
        log = []
        if current_week % self.trend_change_week == 1:
            old = self.current_trend_domain
            self.current_trend_domain = random.choice(
                [d for d in self.trend_domains if d != old]
            )
            log.append(f"📈 트렌드 변경: {self.current_trend_domain}")
        self.project_pool = self._build_project_pool(current_week, company)
        self.hire_pool = self._build_hire_pool(current_week, company)
        self.active_grants = [
            g for g in self.active_grants
            if g.get("expire_week", 999) >= current_week
        ]
        new_grants = self._spawn_grants(current_week, company)
        self.active_grants += new_grants
        for g in new_grants:
            log.append(f"💼 지원사업 등장: {g['grant_name']}")
        return {"log": log}

    def _build_project_pool(self, week: int, company) -> list:
        unlocked = set(company.research.completed)
        reputation = company.reputation
        eligible = [
            p for p in self.all_projects
            if p.get("available_from_week", 1) <= week
            and reputation >= p.get("req_reputation", 0)
            and all(r in unlocked for r in p.get("req_research", []))
        ]
        if not eligible:
            return []
        weights = []
        for p in eligible:
            w = p.get("weight_in_pool", 10)
            if p.get("domain") == self.current_trend_domain:
                w = int(w * 1.5)
            weights.append(w)
        pool_size = min(6, len(eligible))
        chosen = random.choices(eligible, weights=weights, k=pool_size)
        seen = set()
        result = []
        for p in chosen:
            if p["project_id"] not in seen:
                seen.add(p["project_id"])
                result.append(p)
        return result

    def _build_hire_pool(self, week: int, company) -> list:
        reputation = company.reputation
        pool_size = 4
        if reputation >= 60:
            skill_range = (6, 10)
        elif reputation >= 30:
            skill_range = (4, 8)
        else:
            skill_range = (2, 6)
        templates = self.all_employees if self.all_employees else \
            self._generate_random_employees(pool_size, skill_range, week)
        chosen = random.choices(templates, k=min(pool_size, len(templates)))
        result = []
        for t in chosen:
            self._emp_counter += 1
            emp = dict(t)
            emp["employee_id"] = f"emp_hire_{self._emp_counter:04d}"
            emp["skill"] = max(skill_range[0], min(skill_range[1],
                               emp.get("skill", random.randint(*skill_range))))
            result.append(emp)
        return result

    def _generate_random_employees(self, count: int, skill_range: tuple, week: int) -> list:
        job_types = ["developer", "designer", "marketer", "pm"]
        names = ["이준혁", "김서연", "박민준", "최지우", "정하은",
                 "강도윤", "윤서진", "임채원", "한지원", "오수빈",
                 "신예린", "류태양", "백지훈", "전소미", "황민서"]
        result = []
        for i in range(count):
            result.append({
                "name": random.choice(names),
                "job_type": random.choice(job_types),
                "skill": random.randint(*skill_range),
                "motivation": random.randint(70, 90),
                "collaboration": random.randint(3, 7),
                "salary_per_week": random.choice([250_000, 300_000, 350_000, 400_000]),
            })
        return result

    def _spawn_grants(self, week: int, company) -> list:
        if len(self.active_grants) >= 2:
            return []
        eligible = [
            g for g in self.all_grants
            if g.get("available_from_week", 1) <= week
            and company.reputation >= g.get("req_reputation", 0)
            and g["grant_id"] not in {ag["grant_id"] for ag in self.active_grants}
        ]
        if not eligible:
            return []
        if random.random() < 0.10:
            chosen = dict(random.choice(eligible))
            chosen["expire_week"] = week + random.randint(5, 10)
            return [chosen]
        return []

    def to_dict(self) -> dict:
        return {
            "project_pool": self.project_pool,
            "hire_pool": self.hire_pool,
            "active_grants": self.active_grants,
            "current_trend": self.current_trend_domain,
        }