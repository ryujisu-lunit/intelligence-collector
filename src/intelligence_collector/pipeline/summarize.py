from __future__ import annotations

from intelligence_collector.models import Item


def summarize_items(items: list[Item]) -> list[Item]:
    summarized: list[Item] = []
    for item in items:
        if item.item_type == "paper":
            summary = (
                f"Background: {item.abstract_or_snippet} "
                f"What was done: The study explores '{item.title}'. "
                "Key finding: Early signals suggest practical relevance for teams "
                "tracking clinical workflow and product positioning."
            )
            why_it_matters = (
                "This paper may affect product strategy, evidence planning, or "
                "clinical workflow assumptions."
            )
            summary_ko = (
                f"배경: {item.abstract_or_snippet} "
                f"무엇을 했나: 이 연구는 '{item.title}'를 다룹니다. "
                "핵심 포인트: 제품 전략, 근거 설계, 임상 워크플로우 관점에서 검토할 가치가 있습니다."
            )
            why_it_matters_ko = (
                "이 논문은 제품 전략, 근거 설계, 임상 워크플로우 가정에 영향을 줄 수 있습니다."
            )
        else:
            summary = (
                f"{item.abstract_or_snippet} "
                "The coverage highlights a concrete market or regulatory signal. "
                "It is most useful as a quick situational update for PM review."
            )
            why_it_matters = (
                "This news item points to a near-term signal relevant to market "
                "timing, buyer expectations, or regulatory direction."
            )
            summary_ko = (
                f"{item.abstract_or_snippet} "
                "이 기사는 시장, 규제, 운영 측면에서 확인할 만한 신호를 보여줍니다. "
                "PM이 빠르게 상황을 파악할 때 유용한 요약입니다."
            )
            why_it_matters_ko = (
                "이 기사는 시장 타이밍, 고객 기대, 규제 방향과 연결되는 단기 신호를 보여줍니다."
            )
        item.summary = summary
        item.summary_ko = summary_ko
        item.why_it_matters = why_it_matters
        item.why_it_matters_ko = why_it_matters_ko
        summarized.append(item)
    return summarized
