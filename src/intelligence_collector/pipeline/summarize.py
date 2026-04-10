from __future__ import annotations

from intelligence_collector.models import Item


def summarize_items(items: list[Item]) -> list[Item]:
    summarized: list[Item] = []
    for item in items:
        if item.item_type == "paper":
            summary = _paper_summary_en(item)
            why_it_matters = _paper_impact_en(item)
            summary_ko = _paper_summary_ko(item)
            why_it_matters_ko = _paper_impact_ko(item)
        else:
            summary = _news_summary_en(item)
            why_it_matters = _news_impact_en(item)
            summary_ko = _news_summary_ko(item)
            why_it_matters_ko = _news_impact_ko(item)
        item.summary = summary
        item.summary_ko = summary_ko
        item.why_it_matters = why_it_matters
        item.why_it_matters_ko = why_it_matters_ko
        summarized.append(item)
    return summarized


def _paper_summary_en(item: Item) -> str:
    lead = _first_sentence(item.abstract_or_snippet)
    if lead:
        return (
            f"{lead} This paper centers on '{item.title}' and helps PMs quickly "
            "review the problem setting, study approach, and likely product implication."
        )
    return (
        f"This paper centers on '{item.title}' and helps PMs quickly review the "
        "study question, evidence angle, and possible product implication."
    )


def _paper_impact_en(item: Item) -> str:
    return (
        f"'{item.title}' is a signal to reassess product assumptions, evidence plans, "
        "or workflow priorities."
    )


def _paper_summary_ko(item: Item) -> str:
    return (
        f"이 논문은 '{item.title}'를 중심으로 연구 배경과 접근 방식을 빠르게 파악할 수 있게 해줍니다. "
        "Product Manager 관점에서는 제품 가설, 근거 설계, 임상 워크플로우에 어떤 영향을 줄지 검토하는 데 유용합니다."
    )


def _paper_impact_ko(item: Item) -> str:
    return (
        f"이 논문은 '{item.title}'와 관련해 제품 전략, 근거 계획, 워크플로우 우선순위를 다시 보게 하는 신호입니다."
    )


def _news_summary_en(item: Item) -> str:
    lead = _first_sentence(item.abstract_or_snippet)
    if lead:
        return (
            f"{lead} This update helps PMs spot a concrete market, operational, "
            "or regulatory signal without reading the full article."
        )
    return (
        f"This update on '{item.title}' helps PMs quickly spot a concrete market, "
        "operational, or regulatory signal."
    )


def _news_impact_en(item: Item) -> str:
    return (
        f"'{item.title}' may influence near-term market timing, buyer expectations, "
        "or regulatory direction."
    )


def _news_summary_ko(item: Item) -> str:
    return (
        f"이 기사는 '{item.title}'와 관련된 시장, 운영, 규제 신호를 빠르게 파악하게 해줍니다. "
        "Product Manager가 세부 기사 전체를 읽지 않아도 현재 어떤 변화가 있는지 짧게 판단할 수 있도록 정리한 요약입니다."
    )


def _news_impact_ko(item: Item) -> str:
    return (
        f"이 기사는 '{item.title}'와 연결된 시장 타이밍, 고객 기대, 규제 방향 변화를 점검하게 하는 신호입니다."
    )


def _first_sentence(text: str) -> str:
    cleaned = " ".join(text.split())
    if not cleaned:
        return ""
    for separator in [". ", "! ", "? "]:
        if separator in cleaned:
            head = cleaned.split(separator, 1)[0].strip()
            return f"{head}."
    return cleaned[:220].rstrip(" .,") + ("..." if len(cleaned) > 220 else "")
