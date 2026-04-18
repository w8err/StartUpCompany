"""게임 데이터 정의 — 프로젝트 / 직원 템플릿 / 이벤트 / 지원사업"""
from event import EventDefinition, EventChoice


def _build_events(table: list) -> list:
    """dict 테이블 → EventDefinition 리스트 변환."""
    result = []
    for row in table:
        choices = [
            EventChoice(
                choice_id=c["choice_id"],
                label=c["label"],
                cost_action=c.get("cost_action", 0),
                cost_cash=c.get("cost_cash", 0),
                effect=c.get("effect", {}),
            )
            for c in row.get("choices", [])
        ]
        result.append(EventDefinition(
            event_id=row["event_id"],
            name=row["name"],
            description=row.get("description", ""),
            category=row.get("category", "internal"),
            target=row.get("target", "company"),
            trigger=row.get("trigger", "random"),
            base_prob=row.get("base_prob", 0.05),
            prob_modifiers=row.get("prob_modifiers", {}),
            choices=choices,
            ignore_effect=row.get("ignore_effect", {}),
            duration_weeks=row.get("duration_weeks", 1),
            repeatable=row.get("repeatable", True),
            min_week=row.get("min_week", 1),
        ))
    return result

# ── 프로젝트 정의 ──────────────────────────────────────────────────────
ALL_PROJECTS = [
    # ── 초반 (week 1~) ─────────────────────────────────────────────
    {"project_id":"proj_todo",     "name":"할일 관리 앱",       "service_type":"앱",      "domain":"유틸리티","platform":"모바일",    "biz_model":"광고형",  "tech_focus":"프론트엔드","description":"간단한 GTD 앱",               "req_dev_power":30,  "dev_duration_weeks":3, "revenue_base":400_000,   "req_reputation":0,  "weight_in_pool":15,"available_from_week":1,  "req_research":[], "difficulty_stars":1, "viral_chance":0.04, "lifecycle_growth_w":2, "lifecycle_peak_w":5,  "lifecycle_decline_w":10},
    {"project_id":"proj_delivery", "name":"배달앱 MVP",         "service_type":"앱",      "domain":"커머스",  "platform":"모바일",    "biz_model":"구독형",  "tech_focus":"프론트엔드","description":"간단한 배달 중개 앱",          "req_dev_power":40,  "dev_duration_weeks":4, "revenue_base":600_000,   "req_reputation":0,  "weight_in_pool":14,"available_from_week":1,  "req_research":[], "difficulty_stars":2, "viral_chance":0.08, "lifecycle_growth_w":2, "lifecycle_peak_w":7,  "lifecycle_decline_w":13},
    {"project_id":"proj_blog",     "name":"블로그 플랫폼",      "service_type":"웹서비스","domain":"소셜",    "platform":"PC웹",      "biz_model":"광고형",  "tech_focus":"프론트엔드","description":"개인 블로그 호스팅",           "req_dev_power":35,  "dev_duration_weeks":3, "revenue_base":350_000,   "req_reputation":0,  "weight_in_pool":12,"available_from_week":1,  "req_research":[], "difficulty_stars":1, "viral_chance":0.06, "lifecycle_growth_w":2, "lifecycle_peak_w":5,  "lifecycle_decline_w":10},
    {"project_id":"proj_chat",     "name":"팀 메신저 툴",       "service_type":"SaaS",    "domain":"유틸리티","platform":"크로스플랫폼","biz_model":"구독형", "tech_focus":"백엔드",    "description":"소규모 팀용 메신저",           "req_dev_power":50,  "dev_duration_weeks":4, "revenue_base":500_000,   "req_reputation":0,  "weight_in_pool":12,"available_from_week":1,  "req_research":[], "difficulty_stars":2, "viral_chance":0.05, "lifecycle_growth_w":3, "lifecycle_peak_w":8,  "lifecycle_decline_w":14},

    # ── 중반 (week 4~) ─────────────────────────────────────────────
    {"project_id":"proj_edu",      "name":"온라인 교육 플랫폼", "service_type":"웹서비스","domain":"교육",    "platform":"PC웹",      "biz_model":"구독형",  "tech_focus":"백엔드",    "description":"동영상 강의 스트리밍",         "req_dev_power":65,  "dev_duration_weeks":5, "revenue_base":800_000,   "req_reputation":0,  "weight_in_pool":10,"available_from_week":4,  "req_research":[], "difficulty_stars":3, "viral_chance":0.06, "lifecycle_growth_w":3, "lifecycle_peak_w":9,  "lifecycle_decline_w":16},
    {"project_id":"proj_social",   "name":"소셜 커머스 앱",     "service_type":"앱",      "domain":"커머스",  "platform":"모바일",    "biz_model":"구독형",  "tech_focus":"프론트엔드","description":"SNS 연동 쇼핑 앱",            "req_dev_power":70,  "dev_duration_weeks":5, "revenue_base":900_000,   "req_reputation":10, "weight_in_pool":10,"available_from_week":4,  "req_research":[], "difficulty_stars":3, "viral_chance":0.12, "lifecycle_growth_w":3, "lifecycle_peak_w":9,  "lifecycle_decline_w":16},
    {"project_id":"proj_saas_hr",  "name":"HR 관리 SaaS",       "service_type":"SaaS",    "domain":"유틸리티","platform":"B2B기업",   "biz_model":"B2B계약", "tech_focus":"백엔드",    "description":"중소기업 인사관리 솔루션",     "req_dev_power":75,  "dev_duration_weeks":6, "revenue_base":1_000_000, "req_reputation":10, "weight_in_pool":9, "available_from_week":4,  "req_research":[], "difficulty_stars":3, "viral_chance":0.03, "lifecycle_growth_w":4, "lifecycle_peak_w":10, "lifecycle_decline_w":18},
    {"project_id":"proj_health",   "name":"헬스케어 모니터링",  "service_type":"앱",      "domain":"헬스케어","platform":"모바일",    "biz_model":"구독형",  "tech_focus":"AI-ML",     "description":"AI 건강 모니터링 앱",          "req_dev_power":80,  "dev_duration_weeks":7, "revenue_base":1_100_000, "req_reputation":15, "weight_in_pool":8, "available_from_week":5,  "req_research":[], "difficulty_stars":3, "viral_chance":0.07, "lifecycle_growth_w":3, "lifecycle_peak_w":9,  "lifecycle_decline_w":16},

    # ── 후반 (week 8~) ─────────────────────────────────────────────
    {"project_id":"proj_ai_chat",  "name":"AI 고객상담 챗봇",   "service_type":"AI솔루션","domain":"유틸리티","platform":"B2B기업",   "biz_model":"B2B계약", "tech_focus":"AI-ML",     "description":"LLM 기반 고객응대 자동화",     "req_dev_power":110, "dev_duration_weeks":8, "revenue_base":1_500_000, "req_reputation":25, "weight_in_pool":7, "available_from_week":8,  "req_research":[], "difficulty_stars":4, "viral_chance":0.03, "lifecycle_growth_w":4, "lifecycle_peak_w":12, "lifecycle_decline_w":20},
    {"project_id":"proj_fintech",  "name":"핀테크 결제 서비스", "service_type":"앱",      "domain":"금융",    "platform":"모바일",    "biz_model":"구독형",  "tech_focus":"보안",      "description":"간편결제 및 송금 서비스",      "req_dev_power":100, "dev_duration_weeks":8, "revenue_base":1_300_000, "req_reputation":25, "weight_in_pool":7, "available_from_week":8,  "req_research":[], "difficulty_stars":4, "viral_chance":0.05, "lifecycle_growth_w":4, "lifecycle_peak_w":11, "lifecycle_decline_w":19},
    {"project_id":"proj_security", "name":"기업 보안 솔루션",   "service_type":"SaaS",    "domain":"보안",    "platform":"B2B기업",   "biz_model":"B2B계약", "tech_focus":"보안",      "description":"엔터프라이즈 사이버보안 솔루션","req_dev_power":130, "dev_duration_weeks":10,"revenue_base":2_500_000, "req_reputation":40, "weight_in_pool":5, "available_from_week":10, "req_research":[], "difficulty_stars":5, "viral_chance":0.02, "lifecycle_growth_w":4, "lifecycle_peak_w":12, "lifecycle_decline_w":22},
    {"project_id":"proj_game",     "name":"인디 게임 플랫폼",   "service_type":"게임",    "domain":"엔터",    "platform":"크로스플랫폼","biz_model":"일회성", "tech_focus":"프론트엔드","description":"인디 게임 유통 플랫폼",        "req_dev_power":140, "dev_duration_weeks":10,"revenue_base":2_000_000, "req_reputation":40, "weight_in_pool":5, "available_from_week":10, "req_research":[], "difficulty_stars":5, "viral_chance":0.15, "lifecycle_growth_w":3, "lifecycle_peak_w":10, "lifecycle_decline_w":18},
]

# ── 직원 템플릿 ────────────────────────────────────────────────────────
ALL_EMPLOYEE_TEMPLATES = [
    {"name":"이준혁", "job_type":"developer", "skill":4, "motivation":80, "collaboration":6, "salary_per_week":280_000},
    {"name":"김서연", "job_type":"developer", "skill":6, "motivation":85, "collaboration":7, "salary_per_week":350_000},
    {"name":"박민준", "job_type":"developer", "skill":5, "motivation":75, "collaboration":5, "salary_per_week":300_000},
    {"name":"류태양", "job_type":"developer", "skill":8, "motivation":70, "collaboration":4, "salary_per_week":450_000},
    {"name":"오수빈", "job_type":"developer", "skill":3, "motivation":82, "collaboration":6, "salary_per_week":220_000},
    {"name":"최지우", "job_type":"designer",  "skill":5, "motivation":80, "collaboration":6, "salary_per_week":300_000},
    {"name":"정하은", "job_type":"designer",  "skill":7, "motivation":88, "collaboration":8, "salary_per_week":380_000},
    {"name":"신예린", "job_type":"designer",  "skill":4, "motivation":75, "collaboration":6, "salary_per_week":260_000},
    {"name":"강도윤", "job_type":"marketer",  "skill":4, "motivation":78, "collaboration":5, "salary_per_week":260_000},
    {"name":"윤서진", "job_type":"marketer",  "skill":6, "motivation":82, "collaboration":7, "salary_per_week":330_000},
    {"name":"백지훈", "job_type":"marketer",  "skill":5, "motivation":80, "collaboration":6, "salary_per_week":290_000},
    {"name":"임채원", "job_type":"pm",        "skill":5, "motivation":85, "collaboration":8, "salary_per_week":320_000},
    {"name":"한지원", "job_type":"pm",        "skill":7, "motivation":90, "collaboration":9, "salary_per_week":400_000},
    {"name":"전소미", "job_type":"pm",        "skill":4, "motivation":80, "collaboration":7, "salary_per_week":270_000},
    {"name":"문지호", "job_type":"planner",   "skill":5, "motivation":82, "collaboration":7, "salary_per_week":300_000},
    {"name":"송아린", "job_type":"planner",   "skill":7, "motivation":88, "collaboration":8, "salary_per_week":380_000},
    {"name":"노재현", "job_type":"planner",   "skill":4, "motivation":76, "collaboration":6, "salary_per_week":250_000},
]

# ── 이벤트 정의 (테이블 형식) ─────────────────────────────────────────
_EVENT_TABLE = [
    # ── 강제 이벤트 (조건부 자동 트리거) ──────────────────────────────
    {
        "event_id": "evt_cash_crisis",
        "name": "💸 현금 위기",
        "description": "회사 현금이 500만원 아래로 떨어졌습니다. 빠른 조치가 필요합니다.",
        "category": "internal", "target": "company", "trigger": "condition",
        "base_prob": 1.0, "duration_weeks": 2, "min_week": 1,
        "choices": [
            {"choice_id": "choice_cut_costs",  "label": "긴급 비용 절감 (직원 사기 -10)",  "effect": {"motivation_all": -10}},
            {"choice_id": "choice_small_loan", "label": "소액 대출 (500만 입금)",           "effect": {"cash": 5_000_000}},
        ],
        "ignore_effect": {"reputation": -5},
    },
    {
        "event_id": "evt_motivation_collapse",
        "name": "😩 사기 붕괴 위기",
        "description": "사기가 극도로 낮은 직원이 있습니다. 이직 위험이 있습니다.",
        "category": "internal", "target": "company", "trigger": "condition",
        "base_prob": 1.0, "duration_weeks": 1, "min_week": 1,
        "choices": [
            {"choice_id": "choice_team_dinner", "label": "회식 개최 (사기+20, 20만)",    "cost_cash": 200_000,   "effect": {"motivation_all": 20}},
            {"choice_id": "choice_bonus",        "label": "특별 보너스 (사기+30, 100만)", "cost_cash": 1_000_000, "effect": {"motivation_all": 30}},
        ],
        "ignore_effect": {"motivation_all": -15},
    },
    {
        "event_id": "evt_bug_cascade",
        "name": "☠️ 버그 연쇄 폭발",
        "description": "버그가 너무 많이 쌓여 서비스 전반에서 연쇄 장애가 발생하고 있습니다.\n즉각적인 대응이 없으면 사용자 이탈이 걷잡을 수 없이 커집니다.",
        "category": "tech", "target": "company", "trigger": "condition",
        "base_prob": 1.0, "duration_weeks": 1, "min_week": 5,
        "choices": [
            {"choice_id": "choice_emergency_patch", "label": "긴급 전사 패치 (AP 2, 버그 절반 감소)", "cost_action": 2,       "effect": {"motivation_all": -10}},
            {"choice_id": "choice_hotfix_pay",       "label": "외주 긴급투입 (300만, 버그 -3)",         "cost_cash": 3_000_000, "effect": {"satisfaction": -10}},
        ],
        "ignore_effect": {"satisfaction": -30, "reputation": -10},
    },
    {
        "event_id": "evt_no_revenue",
        "name": "📉 무수익 위기 경보",
        "description": "라이브 서비스가 없어 수익이 전혀 없는 상태가 10주를 넘겼습니다.\n투자자와 직원 모두 불안해하고 있습니다.",
        "category": "internal", "target": "company", "trigger": "condition",
        "base_prob": 1.0, "duration_weeks": 1, "min_week": 10,
        "choices": [
            {"choice_id": "choice_reassure",    "label": "전체 사기 진작 (회식, 20만)", "cost_cash": 200_000, "effect": {"motivation_all": 15}},
            {"choice_id": "choice_push_harder", "label": "더 열심히 하자 (사기 -5)",    "effect": {"motivation_all": -5}},
        ],
        "ignore_effect": {"reputation": -10, "motivation_all": -15},
    },

    # ── 지원사업 공고 이벤트 ────────────────────────────────────────
    {
        "event_id": "evt_grant_gov",
        "name": "📋 정부 창업 지원금 공고",
        "description": "중소벤처기업부에서 창업 지원금 공고가 떴습니다.\n지원금 1,000만원 즉시 지급 — 단, 3주 내 프로젝트를 착수해야 하며 미이행 시 전액 반납 + 평판 -10.",
        "category": "positive", "target": "company", "trigger": "random",
        "base_prob": 0.05, "duration_weeks": 2, "min_week": 1,
        "choices": [
            {"choice_id": "choice_apply", "label": "신청 (현금 +1,000만원, 3주 내 프로젝트 착수)", "effect": {"cash": 10_000_000, "start_grant": "grant_gov_startup"}},
            {"choice_id": "choice_skip",  "label": "패스", "effect": {}},
        ],
        "ignore_effect": {},
    },
    {
        "event_id": "evt_grant_ai",
        "name": "🤖 AI 혁신 펀드 공고",
        "description": "한국AI진흥원에서 AI 혁신 펀드 공고가 떴습니다.\n지원금 3,000만원 즉시 지급 — 단, 3주 내 AI/ML 프로젝트 착수 필요. 수익의 10%를 상환합니다.",
        "category": "positive", "target": "company", "trigger": "random",
        "base_prob": 0.03, "duration_weeks": 2, "min_week": 4,
        "choices": [
            {"choice_id": "choice_apply", "label": "신청 (현금 +3,000만원, AI/ML 프로젝트 착수 필요)", "effect": {"cash": 30_000_000, "start_grant": "grant_ai_fund"}},
            {"choice_id": "choice_skip",  "label": "패스", "effect": {}},
        ],
        "ignore_effect": {},
    },

    # ── 회사 이벤트 (random) ──────────────────────────────────────
    {
        "event_id": "evt_investor_interest",
        "name": "💼 투자자 관심",
        "description": "VC에서 연락이 왔습니다. 투자 미팅 기회가 생겼습니다.",
        "category": "positive", "target": "company", "trigger": "random",
        "base_prob": 0.04, "duration_weeks": 1, "min_week": 5,
        "choices": [
            {"choice_id": "choice_accept",  "label": "미팅 수락 (AP 1, 현금+500만, 평판+10)", "cost_action": 1, "effect": {"reputation": 10, "cash": 5_000_000}},
            {"choice_id": "choice_decline", "label": "정중히 거절", "effect": {}},
        ],
        "ignore_effect": {},
    },
    {
        "event_id": "evt_key_leaving",
        "name": "🚪 핵심 인재 이직 위협",
        "description": "핵심 직원이 경쟁사 오퍼를 받았습니다.",
        "category": "internal", "target": "company", "trigger": "random",
        "base_prob": 0.05, "duration_weeks": 1, "min_week": 4,
        "choices": [
            {"choice_id": "choice_raise",   "label": "처우 개선 (사기+25, 50만)", "cost_cash": 500_000, "effect": {"motivation_all": 25}},
            {"choice_id": "choice_let_go",  "label": "보내주기", "effect": {}},
        ],
        "ignore_effect": {"motivation_all": -25},
    },
    {
        "event_id": "evt_award",
        "name": "🏆 스타트업 어워드 수상",
        "description": "업계 스타트업 어워드 후보에 올랐습니다!",
        "category": "positive", "target": "company", "trigger": "random",
        "base_prob": 0.03, "duration_weeks": 1, "min_week": 8,
        "choices": [
            {"choice_id": "choice_attend", "label": "시상식 참석 (AP 1, 평판+20)", "cost_action": 1, "effect": {"reputation": 20}},
            {"choice_id": "choice_skip",   "label": "불참", "effect": {"reputation": 5}},
        ],
        "ignore_effect": {},
    },
    {
        "event_id": "evt_tax_investigation",
        "name": "☠️ 세무조사",
        "description": "국세청에서 법인 세무조사를 통보했습니다.\n자료를 충실히 제출하지 않으면 추징금이 막대합니다.",
        "category": "regulation", "target": "company", "trigger": "random",
        "base_prob": 0.03, "duration_weeks": 2, "min_week": 6,
        "choices": [
            {"choice_id": "choice_fight_tax",     "label": "버티기 (현금 -800만)",         "cost_cash": 8_000_000, "effect": {"reputation": -10}},
            {"choice_id": "choice_cooperate_tax", "label": "적극 협조 (AP 2, 현금 -200만)", "cost_action": 2, "cost_cash": 2_000_000, "effect": {}},
        ],
        "ignore_effect": {"cash": -12_000_000, "reputation": -15},
    },
    {
        "event_id": "evt_legal_dispute",
        "name": "⚖️ 법적 분쟁 발생",
        "description": "전 직원 또는 파트너사와 법적 분쟁이 발생했습니다.\n합의하지 않으면 소송이 장기화됩니다.",
        "category": "regulation", "target": "company", "trigger": "random",
        "base_prob": 0.04, "duration_weeks": 2, "min_week": 4,
        "choices": [
            {"choice_id": "choice_court",  "label": "소송 강행 (현금 -500만, 평판 -10)", "cost_cash": 5_000_000, "effect": {"reputation": -10}},
            {"choice_id": "choice_settle", "label": "합의 (AP 2, 현금 -200만)",           "cost_action": 2, "cost_cash": 2_000_000, "effect": {}},
        ],
        "ignore_effect": {"cash": -8_000_000, "reputation": -20},
    },
    {
        "event_id": "evt_bad_press",
        "name": "📰 언론 악성 기사",
        "description": "주요 언론에 회사를 음해하는 기사가 실렸습니다.\n평판과 직원 사기 모두 타격을 입습니다.",
        "category": "market", "target": "company", "trigger": "random",
        "base_prob": 0.04, "duration_weeks": 1, "min_week": 4,
        "choices": [
            {"choice_id": "choice_pr_response", "label": "PR 반박 (AP 1, 평판 -10)",  "cost_action": 1, "effect": {"reputation": -10, "motivation_all": -5}},
            {"choice_id": "choice_no_comment",  "label": "침묵 (평판 -20, 사기 -10)", "effect": {"reputation": -20, "motivation_all": -10}},
        ],
        "ignore_effect": {"reputation": -25, "motivation_all": -15},
    },
    {
        "event_id": "evt_industry_recognition",
        "name": "🏆 업계 혁신 기업 선정",
        "description": "업계 단체에서 혁신 기업으로 선정했습니다!\n평판과 직원 사기가 크게 오릅니다.",
        "category": "positive", "target": "company", "trigger": "random",
        "base_prob": 0.03, "duration_weeks": 1, "min_week": 8,
        "choices": [
            {"choice_id": "choice_accept_award", "label": "수락 (평판 +15, 사기 +10)", "effect": {"reputation": 15, "motivation_all": 10}},
        ],
        "ignore_effect": {},
    },
    {
        "event_id": "evt_economic_downturn",
        "name": "📉 경기 침체",
        "description": "전반적인 경기 침체로 IT 서비스 소비가 위축되고 있습니다.\n모든 라이브 서비스의 사용자 만족도가 감소합니다.",
        "category": "market", "target": "company", "trigger": "random",
        "base_prob": 0.03, "duration_weeks": 2, "min_week": 5,
        "choices": [
            {"choice_id": "choice_weather_storm", "label": "버티기 (전체 만족도 -15)",   "effect": {"satisfaction_all_live": -15, "reputation": -5}},
            {"choice_id": "choice_discount",       "label": "할인 행사 (100만, -5)",       "cost_cash": 1_000_000, "effect": {"satisfaction_all_live": -5}},
        ],
        "ignore_effect": {"satisfaction_all_live": -20, "reputation": -10},
    },
    {
        "event_id": "evt_vc_due_diligence",
        "name": "💼 VC 투자 실사 제안",
        "description": "대형 벤처캐피탈에서 투자 실사를 진행하겠다고 연락이 왔습니다.\n성공하면 기업가치가 크게 오릅니다.",
        "category": "positive", "target": "company", "trigger": "random",
        "base_prob": 0.04, "duration_weeks": 1, "min_week": 8,
        "choices": [
            {"choice_id": "choice_accept_vc", "label": "수락 (AP 1, 기업가치 +20%)", "cost_action": 1, "effect": {"company_value_pct": 0.2, "reputation": 10}},
            {"choice_id": "choice_reject_vc", "label": "거절 (현상 유지)", "effect": {}},
        ],
        "ignore_effect": {},
    },

    # ── 라이브 프로젝트 이벤트 ───────────────────────────────────────
    {
        "event_id": "evt_server_down",
        "name": "🔴 서버 장애",
        "description": "운영 서비스에 갑작스러운 서버 다운이 발생했습니다. 사용자 불만이 폭발합니다.",
        "category": "tech", "target": "project_live", "trigger": "random",
        "base_prob": 0.08, "duration_weeks": 1, "min_week": 3,
        "prob_modifiers": {"bug_count_gt_3": 0.05, "has_server_room": -0.04},
        "choices": [
            {"choice_id": "choice_fix_now",   "label": "즉시 대응 (AP 1)",      "cost_action": 1,       "effect": {"satisfaction": 5, "bug_count": -1}},
            {"choice_id": "choice_outsource", "label": "외주 긴급투입 (100만)", "cost_cash": 1_000_000, "effect": {"satisfaction": 2, "bug_count": -2}},
        ],
        "ignore_effect": {"satisfaction": -20, "bug_count": 3},
    },
    {
        "event_id": "evt_viral",
        "name": "🔥 바이럴 급상승",
        "description": "서비스가 SNS에서 화제입니다! 이 기회를 활용할 수 있습니다.",
        "category": "positive", "target": "project_live", "trigger": "random",
        "base_prob": 0.05, "duration_weeks": 1, "min_week": 4,
        "choices": [
            {"choice_id": "choice_push_mkt", "label": "마케팅 강화 (50만, 평판+10)", "cost_cash": 500_000, "effect": {"satisfaction": 10, "reputation": 10}},
            {"choice_id": "choice_ride",     "label": "자연 활용 (평판+5)", "effect": {"reputation": 5}},
        ],
        "ignore_effect": {},
    },
    {
        "event_id": "evt_bad_review",
        "name": "💢 악성 리뷰 테러",
        "description": "경쟁사로 의심되는 세력이 대규모 악성 리뷰를 남기고 있습니다.",
        "category": "user", "target": "project_live", "trigger": "random",
        "base_prob": 0.06, "duration_weeks": 2, "min_week": 5,
        "choices": [
            {"choice_id": "choice_legal",   "label": "법적 대응 (200만)",  "cost_cash": 2_000_000, "effect": {"satisfaction": 5}},
            {"choice_id": "choice_respond", "label": "공식 대응 (AP 1)",   "cost_action": 1,       "effect": {"satisfaction": 3}},
        ],
        "ignore_effect": {"satisfaction": -15},
    },
    {
        "event_id": "evt_bug_report",
        "name": "🐛 심각한 버그 신고",
        "description": "사용자가 치명적인 버그를 신고했습니다. 대응이 필요합니다.",
        "category": "tech", "target": "project_live", "trigger": "random",
        "base_prob": 0.07, "duration_weeks": 1, "min_week": 2,
        "choices": [
            {"choice_id": "choice_hotfix", "label": "긴급 패치 (AP 1)",      "cost_action": 1, "effect": {"bug_count": -2, "satisfaction": 3}},
            {"choice_id": "choice_patch",  "label": "다음 업데이트에 포함", "effect": {"bug_count": -1}},
        ],
        "ignore_effect": {"satisfaction": -10, "bug_count": 2},
    },
    {
        "event_id": "evt_competitor",
        "name": "⚔️ 경쟁자 등장",
        "description": "대기업이 유사 서비스를 출시했습니다. 차별화 전략이 필요합니다.",
        "category": "market", "target": "project_live", "trigger": "random",
        "base_prob": 0.05, "duration_weeks": 2, "min_week": 6,
        "choices": [
            {"choice_id": "choice_differentiate", "label": "기능 고도화 (AP 1)", "cost_action": 1, "effect": {"satisfaction": 5}},
            {"choice_id": "choice_price_cut",     "label": "가격 경쟁 전략",     "effect": {"satisfaction": 2}},
        ],
        "ignore_effect": {"satisfaction": -10},
    },
    {
        "event_id": "evt_data_breach",
        "name": "☠️ 개인정보 유출 사고",
        "description": "사용자 개인정보가 외부로 유출되었습니다!\n즉각 공지하고 사과해야 하며, 상당한 피해 보상이 불가피합니다.",
        "category": "regulation", "target": "project_live", "trigger": "random",
        "base_prob": 0.04, "duration_weeks": 1, "min_week": 5,
        "choices": [
            {"choice_id": "choice_public_apology", "label": "공개 사과 + 보상 (500만, 평판 -20, 만족도 -30)", "cost_cash": 5_000_000, "effect": {"reputation": -20, "satisfaction": -30}},
        ],
        "ignore_effect": {"reputation": -35, "satisfaction": -40, "bug_count": 3},
    },
    {
        "event_id": "evt_regulation_probe",
        "name": "☠️ 규제기관 서비스 조사",
        "description": "정부 규제기관에서 서비스 운영에 대한 공식 조사를 시작했습니다.\n방치하면 과징금이 훨씬 커집니다.",
        "category": "regulation", "target": "project_live", "trigger": "random",
        "base_prob": 0.03, "duration_weeks": 2, "min_week": 6,
        "choices": [
            {"choice_id": "choice_fight",     "label": "법적 다툼 (현금 -1000만)",   "cost_cash": 10_000_000, "effect": {"reputation": -5}},
            {"choice_id": "choice_cooperate", "label": "적극 협조 (AP 2, 현금 -300만)", "cost_action": 2, "cost_cash": 3_000_000, "effect": {"reputation": 5}},
        ],
        "ignore_effect": {"cash": -15_000_000, "reputation": -20},
    },
    {
        "event_id": "evt_massive_churn",
        "name": "⚠️ 대규모 사용자 이탈",
        "description": "대규모 사용자 이탈이 발생하고 있습니다. 만족도가 급격히 하락합니다.",
        "category": "user", "target": "project_live", "trigger": "random",
        "base_prob": 0.05, "duration_weeks": 1, "min_week": 5,
        "choices": [
            {"choice_id": "choice_do_nothing", "label": "지켜보기 (만족도 -40)",           "effect": {"satisfaction": -40}},
            {"choice_id": "choice_ui_revamp",  "label": "긴급 UX 개선 (200만, 만족도 -20)", "cost_cash": 2_000_000, "effect": {"satisfaction": -20}},
        ],
        "ignore_effect": {"satisfaction": -50},
    },
    {
        "event_id": "evt_hacking_attempt",
        "name": "🔓 악의적 해킹 시도",
        "description": "서비스에 대규모 해킹 시도가 감지되었습니다.\n서버룸이 있으면 피해를 최소화할 수 있습니다.",
        "category": "tech", "target": "project_live", "trigger": "random",
        "base_prob": 0.05, "duration_weeks": 1, "min_week": 4,
        "prob_modifiers": {"has_server_room": -0.03},
        "choices": [
            {"choice_id": "choice_defend_pay",   "label": "보안업체 긴급 투입 (300만)", "cost_cash": 3_000_000, "effect": {"satisfaction": -5}},
            {"choice_id": "choice_defend_cheap", "label": "자체 대응 (AP 1, 만족도 -10)", "cost_action": 1,       "effect": {"satisfaction": -10}},
        ],
        "ignore_effect": {"satisfaction": -25, "bug_count": 3},
    },
    {
        "event_id": "evt_media_feature",
        "name": "📰 미디어 특집 보도",
        "description": "유명 언론사에서 서비스를 특집으로 보도했습니다!\n평판과 사용자 만족도가 크게 오릅니다.",
        "category": "positive", "target": "project_live", "trigger": "random",
        "base_prob": 0.04, "duration_weeks": 1, "min_week": 4,
        "choices": [
            {"choice_id": "choice_ride_wave", "label": "흐름 활용 (평판 +10, 만족도 +20)", "effect": {"reputation": 10, "satisfaction": 20}},
        ],
        "ignore_effect": {},
    },
    {
        "event_id": "evt_partnership_offer",
        "name": "🤝 대기업 파트너십 제안",
        "description": "대기업에서 서비스 파트너십을 제안했습니다.\n수익 구조가 크게 개선될 수 있습니다.",
        "category": "positive", "target": "project_live", "trigger": "random",
        "base_prob": 0.04, "duration_weeks": 1, "min_week": 6,
        "choices": [
            {"choice_id": "choice_accept_partner", "label": "수락 (수익 +20%)", "effect": {"revenue_bonus_delta": 0.2}},
            {"choice_id": "choice_reject_partner",  "label": "거절", "effect": {}},
        ],
        "ignore_effect": {},
    },
    {
        "event_id": "evt_operation_cost_spike",
        "name": "⚠️ 서버·운영 비용 폭등",
        "description": "클라우드 요금 인상 및 트래픽 급증으로 운영 비용이 폭등했습니다.\n2주간 수익보다 더 많은 비용이 나갈 수 있습니다.",
        "category": "tech", "target": "project_live", "trigger": "random",
        "base_prob": 0.06, "duration_weeks": 1, "min_week": 4,
        "choices": [
            {"choice_id": "choice_absorb_cost", "label": "감내 (2주간 주간 -200만)",         "effect": {"weekly_penalty": 2_000_000, "penalty_weeks": 2}},
            {"choice_id": "choice_optimize",    "label": "긴급 최적화 (AP 1, 1주간 -100만)", "cost_action": 1, "effect": {"weekly_penalty": 1_000_000, "penalty_weeks": 1}},
        ],
        "ignore_effect": {"weekly_penalty": 2_500_000, "penalty_weeks": 3},
    },
    {
        "event_id": "evt_review_campaign",
        "name": "💢 조직적 악성 리뷰 캠페인",
        "description": "경쟁사로 의심되는 세력이 조직적으로 악성 리뷰를 퍼뜨리고 있습니다.\n만족도가 심각하게 떨어지고 있습니다.",
        "category": "user", "target": "project_live", "trigger": "random",
        "base_prob": 0.05, "duration_weeks": 2, "min_week": 5,
        "choices": [
            {"choice_id": "choice_legal_review",  "label": "법적 대응 (300만, 만족도 -15)", "cost_cash": 3_000_000, "effect": {"satisfaction": -15}},
            {"choice_id": "choice_ignore_review", "label": "무시 (만족도 -30)",              "effect": {"satisfaction": -30}},
        ],
        "ignore_effect": {"satisfaction": -35, "reputation": -10},
    },
    {
        "event_id": "evt_user_community",
        "name": "🌐 자생적 사용자 커뮤니티 형성",
        "description": "사용자들이 자발적으로 커뮤니티를 만들고 서비스를 홍보하고 있습니다!\n만족도와 수익이 자연스럽게 오릅니다.",
        "category": "positive", "target": "project_live", "trigger": "random",
        "base_prob": 0.05, "duration_weeks": 1, "min_week": 5,
        "choices": [
            {"choice_id": "choice_support_community", "label": "공식 지원 (만족도 +15, 수익 +5%)", "effect": {"satisfaction": 15, "revenue_bonus_delta": 0.05}},
        ],
        "ignore_effect": {},
    },
    {
        "event_id": "evt_service_aging",
        "name": "📦 낡은 서비스",
        "description": "점점 인기가 떨어지고 있습니다.\n이제는 서비스를 종료해야 할 때일지도 모릅니다.",
        "category": "market", "target": "project_live", "trigger": "condition",
        "base_prob": 1.0, "duration_weeks": 2, "min_week": 5,
        "choices": [
            {"choice_id": "choice_keep_going", "label": "지속적인 개발 (수익 -20% 누적)", "effect": {"aging_penalty_add": 0.20}},
            {"choice_id": "choice_terminate",  "label": "서비스 종료",                      "effect": {"terminate_project": True}},
        ],
        "ignore_effect": {"aging_penalty_add": 0.20},
    },
    {
        "event_id": "evt_acquisition_offer",
        "name": "💼 기회의 창 — 인수 제안",
        "description": "다른 회사에서 이 서비스를 인수하고 싶어합니다!",
        "category": "positive", "target": "project_live", "trigger": "random",
        "base_prob": 0.04, "duration_weeks": 1, "min_week": 8,
        "choices": [
            {"choice_id": "choice_sell", "label": "프로젝트 인수 (현금 입금, 서비스 종료)", "effect": {"cash": 0, "terminate_project": True, "reputation": 5}},
            {"choice_id": "choice_keep", "label": "지속 개발", "effect": {}},
        ],
        "ignore_effect": {},
    },

    # ── 개발 중 프로젝트 이벤트 ──────────────────────────────────────
    {
        "event_id": "evt_dev_requirement",
        "name": "📋 요구사항 변경",
        "description": "클라이언트(또는 내부 기획)에서 요구사항이 변경되었습니다.\n일부 개발 작업을 다시 해야 할 수도 있습니다.",
        "category": "internal", "target": "project_dev", "trigger": "random",
        "base_prob": 0.08, "duration_weeks": 1, "min_week": 2,
        "choices": [
            {"choice_id": "choice_accept",    "label": "수용 (진행률 -15%)",        "effect": {"progress": -15}},
            {"choice_id": "choice_negotiate", "label": "협상으로 축소 (AP 1, -5%)", "cost_action": 1, "effect": {"progress": -5}},
        ],
        "ignore_effect": {"progress": -20},
    },
    {
        "event_id": "evt_dev_breakthrough",
        "name": "💡 기술 돌파구",
        "description": "개발팀이 핵심 기술 문제를 예상보다 빠르게 해결했습니다!\n개발 진행률이 크게 상승합니다.",
        "category": "positive", "target": "project_dev", "trigger": "random",
        "base_prob": 0.06, "duration_weeks": 1, "min_week": 2,
        "choices": [
            {"choice_id": "choice_apply", "label": "적용 (진행률 +20%)", "effect": {"progress": 20}},
        ],
        "ignore_effect": {},
    },
    {
        "event_id": "evt_dev_tech_debt",
        "name": "🔧 기술 부채 발견",
        "description": "코드베이스에서 심각한 기술 부채가 발견되었습니다.\n그냥 넘어가면 버그로 이어질 수 있습니다.",
        "category": "tech", "target": "project_dev", "trigger": "random",
        "base_prob": 0.07, "duration_weeks": 1, "min_week": 2,
        "choices": [
            {"choice_id": "choice_ignore",   "label": "그냥 진행 (버그 +2)",               "effect": {"bug_count": 2}},
            {"choice_id": "choice_refactor", "label": "리팩토링 (진행률 -10%, 버그 없음)", "effect": {"progress": -10}},
        ],
        "ignore_effect": {"bug_count": 3},
    },
    {
        "event_id": "evt_dev_scope_creep",
        "name": "📈 스코프 크리프",
        "description": "팀원 또는 외부에서 추가 기능 요청이 계속 들어오고 있습니다.\n통제하지 않으면 개발이 크게 늘어납니다.",
        "category": "internal", "target": "project_dev", "trigger": "random",
        "base_prob": 0.07, "duration_weeks": 1, "min_week": 3,
        "choices": [
            {"choice_id": "choice_reject",       "label": "단호히 거절 (팀 사기 -10)", "effect": {"motivation_all": -10}},
            {"choice_id": "choice_accept_scope", "label": "수용 (진행률 -20%)",         "effect": {"progress": -20}},
        ],
        "ignore_effect": {"progress": -25},
    },
    {
        "event_id": "evt_dev_api_shutdown",
        "name": "☠️ 핵심 외부 API 서비스 종료",
        "description": "사용 중이던 외부 API가 갑작스럽게 서비스를 종료했습니다.\n핵심 기능을 처음부터 다시 구현해야 할 수도 있습니다.",
        "category": "tech", "target": "project_dev", "trigger": "random",
        "base_prob": 0.05, "duration_weeks": 1, "min_week": 2,
        "choices": [
            {"choice_id": "choice_rebuild",  "label": "자체 구현 (진행률 -35%)",            "effect": {"progress": -35}},
            {"choice_id": "choice_alt_api",  "label": "대체 API 도입 (150만, 진행률 -15%)", "cost_cash": 1_500_000, "effect": {"progress": -15}},
        ],
        "ignore_effect": {"progress": -45},
    },
    {
        "event_id": "evt_dev_security_flaw",
        "name": "☠️ 심각한 보안 취약점 발견",
        "description": "코드에서 치명적인 보안 취약점이 발견되었습니다.\n이대로 출시하면 큰 사고가 날 수 있습니다.",
        "category": "tech", "target": "project_dev", "trigger": "random",
        "base_prob": 0.05, "duration_weeks": 1, "min_week": 2,
        "choices": [
            {"choice_id": "choice_ignore_sec",  "label": "일단 무시 (버그 +5)",                        "effect": {"bug_count": 5}},
            {"choice_id": "choice_secure_code", "label": "전면 보안 재설계 (진행률 -40%, 버그 해소)", "effect": {"progress": -40}},
        ],
        "ignore_effect": {"bug_count": 6, "progress": -20},
    },
    {
        "event_id": "evt_dev_env_crash",
        "name": "💥 개발 환경 전체 크래시",
        "description": "서버 또는 로컬 개발 환경이 전부 망가졌습니다.\n복구에 시간이 걸립니다.",
        "category": "tech", "target": "project_dev", "trigger": "random",
        "base_prob": 0.06, "duration_weeks": 1, "min_week": 1,
        "choices": [
            {"choice_id": "choice_diy_recover", "label": "자체 복구 (진행률 -20%)",         "effect": {"progress": -20}},
            {"choice_id": "choice_pay_recover", "label": "전문업체 긴급복구 (100만, -10%)", "cost_cash": 1_000_000, "effect": {"progress": -10}},
        ],
        "ignore_effect": {"progress": -30},
    },
    {
        "event_id": "evt_dev_competitor_first",
        "name": "⚔️ 경쟁사 유사 서비스 먼저 출시",
        "description": "우리가 개발 중인 서비스와 거의 동일한 제품을 경쟁사가 먼저 출시했습니다.\n차별화 전략 없이는 출시해도 수익이 크게 줄어들 수 있습니다.",
        "category": "market", "target": "project_dev", "trigger": "random",
        "base_prob": 0.06, "duration_weeks": 1, "min_week": 3,
        "choices": [
            {"choice_id": "choice_rush_out",      "label": "그냥 출시 (출시 후 수익 -20%)", "effect": {"revenue_bonus_delta": -0.2}},
            {"choice_id": "choice_differentiate", "label": "차별화 강화 (AP 1, 수익 -10%)", "cost_action": 1, "effect": {"revenue_bonus_delta": -0.1}},
        ],
        "ignore_effect": {"revenue_bonus_delta": -0.25},
    },
    {
        "event_id": "evt_dev_license_issue",
        "name": "⚖️ 오픈소스 라이선스 분쟁",
        "description": "사용 중인 오픈소스 라이브러리에서 라이선스 위반 문제가 제기되었습니다.\n해결하지 않으면 법적 분쟁으로 이어질 수 있습니다.",
        "category": "regulation", "target": "project_dev", "trigger": "random",
        "base_prob": 0.05, "duration_weeks": 1, "min_week": 2,
        "choices": [
            {"choice_id": "choice_pay_license",  "label": "라이선스 구매 (200만)",      "cost_cash": 2_000_000, "effect": {}},
            {"choice_id": "choice_replace_code", "label": "코드 직접 교체 (진행률 -15%)", "effect": {"progress": -15}},
        ],
        "ignore_effect": {"progress": -20, "reputation": -10},
    },
    {
        "event_id": "evt_dev_feature_impossible",
        "name": "☠️ 핵심 기능 구현 불가 판정",
        "description": "현재 기술 스택으로는 핵심 기능을 구현하기가 불가능하다는 결론이 났습니다.\n방향을 바꾸거나 대폭 축소해야 합니다.",
        "category": "tech", "target": "project_dev", "trigger": "random",
        "base_prob": 0.04, "duration_weeks": 1, "min_week": 2,
        "choices": [
            {"choice_id": "choice_overhaul", "label": "기술 스택 전면 교체 (진행률 -30%)", "effect": {"progress": -30}},
            {"choice_id": "choice_descope",  "label": "기능 범위 축소 (진행률 -15%)",       "effect": {"progress": -15, "revenue_bonus_delta": -0.1}},
        ],
        "ignore_effect": {"progress": -40},
    },
    {
        "event_id": "evt_dev_consultant",
        "name": "🎓 외부 전문가 자문 기회",
        "description": "업계 전문가가 프로젝트 자문을 제안했습니다.\nAP를 소모하지만 개발에 큰 도움이 됩니다.",
        "category": "positive", "target": "project_dev", "trigger": "random",
        "base_prob": 0.06, "duration_weeks": 1, "min_week": 2,
        "choices": [
            {"choice_id": "choice_hire_consult", "label": "자문 수락 (AP 1, 진행률 +15%)", "cost_action": 1, "effect": {"progress": 15}},
            {"choice_id": "choice_skip_consult", "label": "거절", "effect": {}},
        ],
        "ignore_effect": {},
    },
    {
        "event_id": "evt_dev_prototype_success",
        "name": "🎉 프로토타입 시연 대성공",
        "description": "초기 프로토타입 시연에서 긍정적인 반응을 얻었습니다!\n팀 사기와 평판이 오릅니다.",
        "category": "positive", "target": "project_dev", "trigger": "random",
        "base_prob": 0.07, "duration_weeks": 1, "min_week": 2,
        "choices": [
            {"choice_id": "choice_celebrate_proto", "label": "팀과 함께 자축 (팀 사기 +15, 평판 +5)", "effect": {"motivation_team": 15, "reputation": 5}},
        ],
        "ignore_effect": {},
    },

    # ── 팀 이벤트 ──────────────────────────────────────────────────────
    {
        "event_id": "evt_team_conflict",
        "name": "⚔️ 팀 내 갈등",
        "description": "팀원 간 의견 충돌이 심해지고 있습니다.\n방치하면 팀 전체의 사기가 크게 떨어집니다.",
        "category": "internal", "target": "team", "trigger": "random",
        "base_prob": 0.08, "duration_weeks": 1, "min_week": 2,
        "choices": [
            {"choice_id": "choice_mediate",         "label": "중재 (AP 1, 사기 -5)", "cost_action": 1, "effect": {"motivation_team": -5}},
            {"choice_id": "choice_ignore_conflict", "label": "방관 (사기 -20)",       "effect": {"motivation_team": -20}},
        ],
        "ignore_effect": {"motivation_team": -25},
    },
    {
        "event_id": "evt_team_spark",
        "name": "✨ 팀 시너지 폭발",
        "description": "팀원들이 최상의 호흡을 맞추며 작업하고 있습니다!\n팀 전체 사기가 크게 올라갑니다.",
        "category": "positive", "target": "team", "trigger": "random",
        "base_prob": 0.07, "duration_weeks": 1, "min_week": 2,
        "choices": [
            {"choice_id": "choice_celebrate", "label": "함께 즐기기 (사기 +15)", "effect": {"motivation_team": 15}},
        ],
        "ignore_effect": {},
    },
    {
        "event_id": "evt_team_dissolution_risk",
        "name": "⚠️ 팀 해체 위기",
        "description": "팀원들 사이의 갈등이 극에 달해 팀 해체 이야기까지 나오고 있습니다.\n빠른 개입이 필요합니다.",
        "category": "internal", "target": "team", "trigger": "random",
        "base_prob": 0.05, "duration_weeks": 1, "min_week": 4,
        "choices": [
            {"choice_id": "choice_team_bonus",   "label": "팀 전원 보너스 (200만, 사기 +10)", "cost_cash": 2_000_000, "effect": {"motivation_team": 10}},
            {"choice_id": "choice_let_dissolve", "label": "방치 (팀 사기 -25)",               "effect": {"motivation_team": -25}},
        ],
        "ignore_effect": {"motivation_team": -35},
    },
    {
        "event_id": "evt_team_sync_fail",
        "name": "🔀 팀 싱크 완전 붕괴",
        "description": "팀원들이 서로 다른 방향으로 일하고 있어 시너지가 전혀 없습니다.\n진행률이 떨어지고 팀 사기도 악화됩니다.",
        "category": "internal", "target": "team", "trigger": "random",
        "base_prob": 0.06, "duration_weeks": 1, "min_week": 3,
        "choices": [
            {"choice_id": "choice_team_mtg",    "label": "긴급 팀 미팅 (AP 1, 진행률 -10%)", "cost_action": 1, "effect": {"progress_via_team": -10, "motivation_team": -5}},
            {"choice_id": "choice_ignore_sync", "label": "무시 (진행률 -20%, 사기 -15)",      "effect": {"progress_via_team": -20, "motivation_team": -15}},
        ],
        "ignore_effect": {"progress_via_team": -25, "motivation_team": -20},
    },
    {
        "event_id": "evt_team_crunch",
        "name": "💪 팀 자발적 크런치",
        "description": "팀원들이 자발적으로 늦게까지 남아 열정적으로 개발하고 있습니다!\n진행률이 크게 오르지만 장기적으로 사기가 떨어질 수 있습니다.",
        "category": "positive", "target": "team", "trigger": "random",
        "base_prob": 0.07, "duration_weeks": 1, "min_week": 2,
        "choices": [
            {"choice_id": "choice_allow_crunch", "label": "응원 (진행률 +20%, 사기 -10)", "effect": {"progress_via_team": 20, "motivation_team": -10}},
            {"choice_id": "choice_stop_crunch",  "label": "제지 (진행률 +5%, 사기 0)",    "effect": {"progress_via_team": 5}},
        ],
        "ignore_effect": {},
    },

    # ── 직원 이벤트 ────────────────────────────────────────────────────
    {
        "event_id": "evt_emp_vacation",
        "name": "🏖️ 직원 휴가 신청",
        "description": "직원이 개인 사정으로 1주 휴가를 신청했습니다.\n허용하면 이번 주 해당 직원의 개발 파워가 0이 됩니다.",
        "category": "internal", "target": "employee", "trigger": "random",
        "base_prob": 0.07, "duration_weeks": 1, "min_week": 2,
        "choices": [
            {"choice_id": "choice_allow_vacation", "label": "허용 (1주 휴가)",  "effect": {"vacation": 1}},
            {"choice_id": "choice_deny_vacation",  "label": "거부 (사기 -15)", "effect": {"motivation_emp": -15}},
        ],
        "ignore_effect": {"vacation": 1},
    },
    {
        "event_id": "evt_emp_scout",
        "name": "🎯 경쟁사 스카우트 제안",
        "description": "경쟁사에서 해당 직원에게 스카우트 제안을 했습니다.\n설득하지 않으면 심각한 이탈 위기입니다.",
        "category": "market", "target": "employee", "trigger": "random",
        "base_prob": 0.06, "duration_weeks": 1, "min_week": 3,
        "choices": [
            {"choice_id": "choice_retain",  "label": "설득 (100만원 보너스, 사기 +10)", "cost_cash": 1_000_000, "effect": {"motivation_emp": 10}},
            {"choice_id": "choice_let_go", "label": "방치 (사기 -25)",                  "effect": {"motivation_emp": -25}},
        ],
        "ignore_effect": {"motivation_emp": -30},
    },
    {
        "event_id": "evt_emp_idea",
        "name": "🌟 직원 아이디어 제안",
        "description": "직원이 프로젝트에 좋은 아이디어를 제안했습니다!\n채택하면 개발 진행률과 사기가 모두 오릅니다.",
        "category": "positive", "target": "employee", "trigger": "random",
        "base_prob": 0.08, "duration_weeks": 1, "min_week": 2,
        "choices": [
            {"choice_id": "choice_adopt",       "label": "채택 (진행률 +10%, 사기 +10)", "effect": {"progress_via_emp": 10, "motivation_emp": 10}},
            {"choice_id": "choice_ignore_idea", "label": "무시 (사기 -5)",                "effect": {"motivation_emp": -5}},
        ],
        "ignore_effect": {"motivation_emp": -5},
    },
    {
        "event_id": "evt_emp_sick_leave",
        "name": "🤒 직원 병가",
        "description": "직원이 갑작스러운 질병으로 2주간 병가를 신청했습니다.\n법적으로 거부하기 어렵습니다.",
        "category": "internal", "target": "employee", "trigger": "random",
        "base_prob": 0.05, "duration_weeks": 1, "min_week": 3,
        "choices": [
            {"choice_id": "choice_allow_sick", "label": "병가 허용 (2주 휴가)", "effect": {"vacation": 2}},
            {"choice_id": "choice_force_work", "label": "강제 출근 (사기 -30)", "effect": {"motivation_emp": -30}},
        ],
        "ignore_effect": {"vacation": 2},
    },
    {
        "event_id": "evt_emp_resignation",
        "name": "☠️ 직원 이직 통보",
        "description": "직원이 이직을 통보했습니다. 설득하지 않으면 다음 주에 퇴사합니다.\n핵심 인력이라면 프로젝트에 큰 타격이 생깁니다.",
        "category": "internal", "target": "employee", "trigger": "random",
        "base_prob": 0.05, "duration_weeks": 1, "min_week": 4,
        "choices": [
            {"choice_id": "choice_persuade",    "label": "설득 (200만 보너스, 사기 +15)", "cost_cash": 2_000_000, "effect": {"motivation_emp": 15}},
            {"choice_id": "choice_accept_quit", "label": "보내주기 (사기 -35)",            "effect": {"motivation_emp": -35, "fire_target": True}},
        ],
        "ignore_effect": {"motivation_emp": -40, "fire_target": True},
    },
    {
        "event_id": "evt_emp_skill_up",
        "name": "⭐ 직원 자발적 성장",
        "description": "직원이 퇴근 후 개인 공부로 실력이 크게 늘었습니다!\n스킬이 1 무료로 상승합니다.",
        "category": "positive", "target": "employee", "trigger": "random",
        "base_prob": 0.07, "duration_weeks": 1, "min_week": 2,
        "choices": [
            {"choice_id": "choice_celebrate_skill", "label": "칭찬 (스킬 +1, 사기 +5)", "effect": {"skill_up": True, "motivation_emp": 5}},
        ],
        "ignore_effect": {},
    },
    {
        "event_id": "evt_emp_burnout",
        "name": "⚠️ 직원 번아웃",
        "description": "직원이 극심한 번아웃 상태입니다. 사기가 바닥이고 업무 효율이 0에 가깝습니다.\n즉시 쉬게 하지 않으면 돌이킬 수 없을 수도 있습니다.",
        "category": "internal", "target": "employee", "trigger": "random",
        "base_prob": 0.06, "duration_weeks": 1, "min_week": 4,
        "choices": [
            {"choice_id": "choice_rest",         "label": "충분한 휴식 (1주 휴가, 사기 -25)", "effect": {"vacation": 1, "motivation_emp": -25}},
            {"choice_id": "choice_push_burnout", "label": "무리하게 복귀 (사기 -45)",          "effect": {"motivation_emp": -45}},
        ],
        "ignore_effect": {"motivation_emp": -50, "vacation": 1},
    },
    {
        "event_id": "evt_emp_misconduct",
        "name": "⚠️ 직원 부정행위 발각",
        "description": "직원이 근무 시간 중 부정행위를 저질렀습니다.\n합의 처리하거나 해고할 수 있지만, 어느 쪽이든 팀에 영향을 줍니다.",
        "category": "internal", "target": "employee", "trigger": "random",
        "base_prob": 0.04, "duration_weeks": 1, "min_week": 4,
        "choices": [
            {"choice_id": "choice_settle_misconduct", "label": "합의 처리 (200만)",       "cost_cash": 2_000_000, "effect": {"motivation_all": -5}},
            {"choice_id": "choice_fire_misconduct",   "label": "즉시 해고 (팀 사기 -10)", "effect": {"motivation_all": -10, "fire_target": True}},
        ],
        "ignore_effect": {"motivation_all": -15, "cash": -3_000_000},
    },
]

ALL_EVENTS = _build_events(_EVENT_TABLE)

# ── 지원사업 정의 ──────────────────────────────────────────────────────
ALL_GRANTS = [
    {
        "grant_id":"grant_gov_startup",
        "grant_name":"정부 창업 지원금",
        "grant_agency":"중소벤처기업부",
        "axes_fixed":{},
        "grant_amount":10_000_000,
        "grant_repay":0,
        "checkpoints":[4, 8],
        "checkpoint_scores":[30.0, 70.0],
        "revenue_share_rate":0.0,
        "revenue_share_cap":0,
        "req_min_team_size":2,
        "req_reputation":0,
        "exclusive_team":False,
        "available_from_week":1,
    },
    {
        "grant_id":"grant_ai_fund",
        "grant_name":"AI 혁신 펀드",
        "grant_agency":"한국AI진흥원",
        "axes_fixed":{"tech_focus":"AI-ML"},
        "grant_amount":30_000_000,
        "grant_repay":0,
        "checkpoints":[6, 12],
        "checkpoint_scores":[40.0, 80.0],
        "revenue_share_rate":0.10,
        "revenue_share_cap":50_000_000,
        "req_min_team_size":3,
        "req_reputation":15,
        "exclusive_team":True,
        "available_from_week":4,
    },
]
