AXES = {
    "service_type": ["앱", "웹서비스", "SaaS", "AI솔루션", "게임", "인프라", "IoT", "AR-VR", "블록체인"],
    "domain":       ["헬스케어", "교육", "금융", "커머스", "엔터", "공공", "보안", "제조", "소셜", "유틸리티"],
    "platform":     ["모바일", "PC웹", "B2B기업", "임베디드", "콘솔", "크로스플랫폼"],
    "biz_model":    ["광고형", "구독형", "일회성", "B2B계약", "오픈소스전환"],
    "tech_focus":   ["프론트엔드", "백엔드", "AI-ML", "보안", "클라우드", "임베디드"],
}

CONSTRAINT_RULES = {
    "service_type": {
        "게임":   {"platform": ["B2B기업","임베디드"], "domain": ["공공","보안","제조"],
                   "biz_model": ["B2B계약","오픈소스전환"], "tech_focus": ["보안","클라우드"]},
        "IoT":    {"platform": ["모바일","콘솔"], "biz_model": ["광고형"], "tech_focus": ["프론트엔드"]},
        "AR-VR":  {"platform": ["B2B기업","임베디드"], "biz_model": ["B2B계약","오픈소스전환"],
                   "tech_focus": ["보안","임베디드"]},
        "블록체인":{"platform": ["임베디드","콘솔"], "domain": ["제조"],
                   "tech_focus": ["프론트엔드","임베디드"]},
        "인프라":  {"platform": ["모바일","콘솔"], "domain": ["엔터","소셜"], "biz_model": ["광고형"]},
        "SaaS":   {"platform": ["콘솔","임베디드"], "biz_model": ["광고형"]},
        "AI솔루션":{"platform": ["콘솔"], "biz_model": ["광고형"]},
    },
    "platform": {
        "모바일":  {"domain": ["제조"], "tech_focus": ["임베디드"]},
        "임베디드":{"service_type": ["앱","웹서비스","SaaS","게임","AR-VR"],
                   "domain": ["교육","소셜","엔터"], "biz_model": ["광고형","구독형"]},
        "콘솔":   {"service_type": ["웹서비스","SaaS","IoT","인프라","블록체인"],
                   "domain": ["공공","제조","보안"], "biz_model": ["B2B계약","오픈소스전환"]},
        "B2B기업":{"service_type": ["게임","AR-VR"], "domain": ["엔터","소셜"], "biz_model": ["광고형"]},
    },
    "biz_model": {
        "광고형":     {"platform": ["B2B기업","임베디드"], "service_type": ["IoT","인프라","블록체인"]},
        "B2B계약":    {"service_type": ["게임","AR-VR"], "domain": ["소셜","엔터"],
                      "platform": ["모바일","콘솔"]},
        "오픈소스전환":{"service_type": ["게임","AR-VR"]},
    },
    "domain": {
        "제조": {"platform": ["모바일","PC웹","콘솔"], "biz_model": ["광고형","구독형"],
                 "tech_focus": ["프론트엔드"]},
        "공공": {"service_type": ["게임","AR-VR","블록체인"], "biz_model": ["광고형"], "platform": ["콘솔"]},
    },
}

def get_blocked(current_selections: dict) -> dict:
    blocked = {axis: set() for axis in AXES}
    for axis, value in current_selections.items():
        if axis not in CONSTRAINT_RULES:
            continue
        if value not in CONSTRAINT_RULES[axis]:
            continue
        for target_axis, blocked_values in CONSTRAINT_RULES[axis][value].items():
            if target_axis in blocked:
                blocked[target_axis].update(blocked_values)
    return {axis: list(vals) for axis, vals in blocked.items()}

def get_available(current_selections: dict) -> dict:
    blocked = get_blocked(current_selections)
    result = {}
    for axis, options in AXES.items():
        if axis in current_selections:
            result[axis] = [current_selections[axis]]
        else:
            result[axis] = [o for o in options if o not in blocked.get(axis, [])]
    return result

def is_valid_combination(selections: dict) -> tuple:
    if len(selections) != 5:
        return False, f"5축이 모두 선택되어야 합니다. (현재 {len(selections)}개)"
    blocked = get_blocked(selections)
    for axis, value in selections.items():
        if value in blocked.get(axis, []):
            return False, f"'{value}'은(는) 다른 선택과 충돌합니다. (축: {axis})"
    return True, ""