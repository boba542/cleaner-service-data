from __future__ import annotations

from dataclasses import dataclass


@dataclass
class WebsiteSignals:
    has_website: bool = True
    broken_website: bool = False
    no_clear_cta: bool = False
    outdated_layout: bool = False
    poor_mobile: bool = False
    missing_trust_elements: bool = False
    weak_service_structure: bool = False
    poor_contact_flow: bool = False
    very_slow_or_empty: bool = False
    generic_template: bool = False
    no_ssl_or_branding: bool = False


def score_website(signals: WebsiteSignals) -> tuple[int, str, str]:
    if not signals.has_website:
        return 10, "no website", "No website found; highest priority for outreach."
    if signals.broken_website:
        return 9, "weak", "Website appears broken/unreachable."

    weakness_count = sum(
        [
            signals.no_clear_cta,
            signals.outdated_layout,
            signals.poor_mobile,
            signals.missing_trust_elements,
            signals.weak_service_structure,
            signals.poor_contact_flow,
            signals.very_slow_or_empty,
            signals.generic_template,
            signals.no_ssl_or_branding,
        ]
    )

    if weakness_count >= 6:
        return 8, "basic", "Basic/outdated website with major conversion issues."
    if weakness_count >= 3:
        return 7, "weak", "Weak website quality and structure for lead generation."
    if weakness_count >= 1:
        return 4, "decent", "Some website gaps detected but generally usable."
    return 1, "strong", "Strong modern website; low outreach priority."
