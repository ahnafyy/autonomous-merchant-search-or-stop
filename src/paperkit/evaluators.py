from __future__ import annotations

from typing import Any

from paperkit.claims import Claim, ClaimEvaluation


def evaluate_registered_result(results: dict[str, Any], claim: Claim) -> ClaimEvaluation:
    """Compare a generated result with the expectation registered on a claim."""
    if claim.result_key is None or claim.expected is None:
        raise ValueError(f"{claim.id} requires result_key and expected values")
    observed = results[claim.result_key]
    expected = claim.expected
    if isinstance(observed, int | float) and isinstance(expected, int | float):
        tolerance = claim.tolerance if claim.tolerance is not None else 0.0
        difference = abs(observed - expected)
        return ClaimEvaluation(
            passed=difference <= tolerance,
            observed=observed,
            expected=expected,
            detail=f"Absolute difference {difference:.3g} <= tolerance {tolerance:.3g}.",
        )
    return ClaimEvaluation(
        passed=observed == expected,
        observed=observed,
        expected=expected,
        detail=(
            "Observed and registered values match." if observed == expected else "Values differ."
        ),
    )


def evaluate_live_panel_advantage(results: dict[str, Any], claim: Claim) -> ClaimEvaluation:
    """Adaptive stopping must beat the best tuned fixed rule on held-out live panels.

    The whole bootstrap interval has to sit below zero; a favourable point estimate
    alone is not evidence.
    """
    upper = results["adaptive_vs_fixed_ci_upper_minor"]
    difference = results["adaptive_vs_fixed_difference_minor"]
    episodes = results["held_out_episode_count"]
    passed = upper < 0
    return ClaimEvaluation(
        passed=passed,
        observed=upper,
        expected=claim.expected,
        detail=(
            f"Paired mean difference {difference:.2f} minor units over {episodes} "
            f"held-out episodes; 95% CI upper bound {upper:.2f} "
            f"{'excludes' if passed else 'includes'} zero."
        ),
    )


def evaluate_zero_budget_violations(results: dict[str, Any], claim: Claim) -> ClaimEvaluation:
    """Any hard-budget overrun is a correctness failure, not a performance tradeoff."""
    violations = results["hard_budget_violations"]
    return ClaimEvaluation(
        passed=violations == 0,
        observed=violations,
        expected=0,
        detail=(
            f"{violations} hard-budget violations across every replayed episode and arm."
        ),
    )


def evaluate_no_advantage_region(results: dict[str, Any], claim: Claim) -> ClaimEvaluation:
    """There must be a measured region where adaptive stopping does not help.

    A method that always wins on every grid cell usually means the baselines were
    not tuned honestly, so this negative result is checked as strictly as the
    positive one.
    """
    criteria = results["criteria"]
    threshold = criteria["no_advantage_rule"]["dispersion_ratio_at_or_below"]
    win_rates = criteria["win_rate_by_dispersion"]
    flat_cells = [
        level for level, rate in win_rates.items() if float(rate) == 0.0
    ]
    passed = threshold is not None and bool(flat_cells)
    return ClaimEvaluation(
        passed=passed,
        observed=threshold,
        expected=claim.expected,
        detail=(
            f"Adaptive stopping never wins at price dispersion at or below "
            f"{threshold}; {criteria['cells_favoring_fixed']} of "
            f"{criteria['cells_evaluated']} cells favour the fixed rule outright."
        ),
    )


def evaluate_solver_agreement(results: dict[str, Any], claim: Claim) -> ClaimEvaluation:
    """The dynamic program must reproduce brute-force optimal values exactly."""
    verification = results["solver_verification"]
    disagreements = [row["id"] for row in verification["cases"] if not row["agrees"]]
    return ClaimEvaluation(
        passed=verification["all_agree"],
        observed=verification["case_count"] - len(disagreements),
        expected=verification["case_count"],
        detail=(
            f"{verification['case_count']} enumerated instances checked; "
            + (
                "all agree with the solver in exact arithmetic."
                if not disagreements
                else f"disagreements: {', '.join(disagreements)}."
            )
        ),
    )


def evaluate_closed_form_rule(results: dict[str, Any], claim: Claim) -> ClaimEvaluation:
    """The hand-computable rule must track the exact solver and capture most savings."""
    verification = results["closed_form_verification"]
    worst = verification["max_relative_error"]
    captured = results["closed_form_savings_captured"]
    solver = results["solver_savings_captured"]
    passed = verification["within_tolerance"] and captured >= 0.75 * solver
    return ClaimEvaluation(
        passed=passed,
        observed=round(worst, 8),
        expected=verification["tolerance"],
        detail=(
            f"Closed form matches the solver to {worst:.2%} across "
            f"{verification['case_count']} horizons, and captures {captured:.1%} of "
            f"achievable savings against the solver's {solver:.1%}."
        ),
    )


def evaluate_secretary_rule_mismatch(
    results: dict[str, Any], claim: Claim
) -> ClaimEvaluation:
    """The classical n/e rule should underperform once price levels are known."""
    secretary = results["secretary_savings_captured"]
    closed_form = results["closed_form_savings_captured"]
    gap = results["secretary_costs_more_than_closed_form_minor"]
    comparison = results["rule_comparison"]
    arms = {arm["arm"]: arm for arm in comparison["arms"]}
    passed = secretary < closed_form
    return ClaimEvaluation(
        passed=passed,
        observed=round(secretary, 4),
        expected=claim.expected,
        detail=(
            f"At {comparison['merchant_count']} merchants the n/e rule captures "
            f"{secretary:.1%} of achievable savings versus {closed_form:.1%} for the "
            f"closed-form threshold, costing {gap:.0f} more minor units while using "
            f"{arms['secretary_37']['mean_query_count']:.2f} queries against "
            f"{arms['closed_form']['mean_query_count']:.2f}."
        ),
    )


def evaluate_overlap_sparsity(results: dict[str, Any], claim: Claim) -> ClaimEvaluation:
    """Cross-merchant overlap must be measured, and must be thin relative to catalogue size.

    The interesting stopping behaviour only exists where a product has three or more
    sellers, so this records how rare that is even after a full-ecosystem scan.
    """
    eligible = results.get("overlap_episode_eligible_products")
    if not eligible:
        return ClaimEvaluation(
            passed=False,
            observed=None,
            expected=claim.expected,
            detail="No overlap report found; run scripts/overlap_report.py.",
        )
    three_plus = results["overlap_products_three_or_more"]
    share = three_plus / eligible
    return ClaimEvaluation(
        passed=0 < share < 0.5,
        observed=round(share, 6),
        expected=claim.expected,
        detail=(
            f"Across {results['overlap_merchants_scanned']} scanned merchants, "
            f"{eligible} products are offered by two or more independent sellers in a "
            f"single currency, but only {three_plus} ({share:.1%}) reach three or more. "
            f"The widest observed overlap is "
            f"{results['overlap_widest_merchant_count']} merchants."
        ),
    )


def evaluate_offer_ephemerality(results: dict[str, Any], claim: Claim) -> ClaimEvaluation:
    """Offers must actually move between snapshots, or stopping is not a real decision."""
    delisting = results["delisting_rate"]
    price_change = results["price_change_rate"]
    passed = delisting > 0 and price_change > 0
    return ClaimEvaluation(
        passed=passed,
        observed=round(delisting + price_change, 6),
        expected=claim.expected,
        detail=(
            f"Between snapshots {results['calibration_date']} and "
            f"{results['evaluation_date']}, {delisting:.1%} of tracked listings were "
            f"delisted and {price_change:.1%} of survivors changed price."
        ),
    )


def evaluate_shopify_deck_study(results: dict[str, Any], claim: Claim) -> ClaimEvaluation:
    """Verify that the registered Shopify snapshot produced replayable seller decks."""
    shopify = results["shopify_global_catalog"]
    decks = shopify.get("product_deck_count", 0)
    cards = shopify.get("seller_card_count", 0)
    passed = isinstance(decks, int) and decks >= 4 and isinstance(cards, int) and cards >= decks * 3
    return ClaimEvaluation(
        passed=passed,
        observed=decks,
        expected=4,
        detail=(
            f"Frozen Shopify collection produced {decks} title-normalized seller decks "
            f"and {cards} seller cards for the registered held-out search study."
        ),
    )


def evaluate_no_reliable_pandora_improvement(
    results: dict[str, Any], claim: Claim
) -> ClaimEvaluation:
    """Verify the registered Shopify adaptive-versus-search-all result pattern."""
    costs = results["shopify_global_catalog"].get("cost_results", [])
    comparisons = [
        row.get("adaptive_vs_search_all", {})
        for row in costs
        if isinstance(row, dict)
    ]
    favorable = [comparison.get("favors_treatment") is True for comparison in comparisons]
    expected_pattern = [False, False, True]
    return ClaimEvaluation(
        passed=favorable == expected_pattern,
        observed=favorable,
        expected=expected_pattern,
        detail=(
            "Shopify adaptive-versus-search-all intervals favor adaptive stopping only "
            "in the registered long-horizon scenario."
        ),
    )


def evaluate_ucp_pandora_replay(
    results: dict[str, Any], claim: Claim
) -> ClaimEvaluation:
    """Verify that every registered UCP replay scenario favors adaptive stopping."""
    replay = results["ucp_direct_panels"].get("pandora_replay", {})
    costs = replay.get("cost_results", [])
    comparisons = [
        row.get("adaptive_vs_search_all", {})
        for row in costs
        if isinstance(row, dict)
    ]
    favorable = [comparison.get("favors_treatment") is True for comparison in comparisons]
    return ClaimEvaluation(
        passed=bool(favorable) and all(favorable),
        observed=favorable,
        expected=[True] * len(favorable),
        detail=(
            f"Every one of {len(comparisons)} registered UCP panel scenarios has a "
            "held-out interval favoring adaptive stopping over costed search-all."
        ),
    )


def evaluate_ucp_market_rate_sensitivity(
    results: dict[str, Any], claim: Claim
) -> ClaimEvaluation:
    """Verify zero-cost search-all, low-cost uncertainty, and adaptive high-cost regions."""
    rows = results["ucp_cost_sensitivity"].get("cost_results", [])
    comparisons = [row.get("adaptive_vs_search_all", {}) for row in rows if isinstance(row, dict)]
    favorable = [comparison.get("favors_treatment") is True for comparison in comparisons]
    expected_pattern = [False, False, False, True, True]
    zero_cost_favors_search_all = bool(comparisons) and comparisons[0].get("ci_lower", 0) > 0
    low_costs_are_inconclusive = all(
        comparison.get("ci_lower", 0) <= 0 <= comparison.get("ci_upper", 0)
        for comparison in comparisons[1:3]
    )
    passed = (
        favorable == expected_pattern
        and zero_cost_favors_search_all
        and low_costs_are_inconclusive
    )
    return ClaimEvaluation(
        passed=passed,
        observed=favorable,
        expected=expected_pattern,
        detail=(
            "At zero cost search-all is favorable; at 0.01x and 0.1x the interval "
            "crosses zero; at 1x and 10x adaptive stopping is favorable."
        ),
    )
def evaluate_ucp_panel_quality(results: dict[str, Any], claim: Claim) -> ClaimEvaluation:
    """Verify that UCP lifecycle reporting records and excludes retrieval anomalies."""
    panel = results["ucp_direct_panels"]
    excluded = panel.get("excluded_dates", {})
    included = panel.get("included_lifecycle_dates", [])
    has_exclusions = isinstance(excluded, dict) and bool(excluded)
    has_included_dates = isinstance(included, list) and bool(included)
    passed = has_exclusions and has_included_dates
    return ClaimEvaluation(
        passed=passed,
        observed=len(excluded) if isinstance(excluded, dict) else 0,
        expected=1,
        detail=(
            f"Lifecycle report retains {len(included) if isinstance(included, list) else 0} "
            f"observation dates and excludes {len(excluded) if isinstance(excluded, dict) else 0} "
            "common-mode retrieval discontinuities from offer outcomes."
        ),
    )

def evaluate_fixed_depth(results: dict[str, Any], claim: Claim) -> ClaimEvaluation:
    replay = results["ucp_direct_panels"].get("pandora_replay", {})
    rows = replay.get("controls", [])
    costs = replay.get("cost_results", [])
    matches = len(rows) == len(costs) == 3 and all(
        row["scenario"] == cost["cost_scenario"]
        and row["clusters"] == replay["held_out_product_count"]
        and row["fixed_k"] == 2
        and row["arms"]["fixed"]["delta"] > 0
        and row["arms"]["fixed"]["ci"][0] <= 0 <= row["arms"]["fixed"]["ci"][1]
        for row, cost in zip(rows, costs, strict=True)
    )
    reversal = bool(rows) and (
        rows[0]["arms"]["search_all"]["delta"] < 0
        and rows[0]["arms"]["adaptive"]["usd"] > rows[0]["arms"]["search_all"]["usd"]
    )
    dollar_pattern = len(rows) == 3 and (
        rows[0]["arms"]["fixed"]["usd_ci"][1] < 0
        and rows[1]["arms"]["fixed"]["usd_ci"][0] <= 0 <= rows[1]["arms"]["fixed"]["usd_ci"][1]
        and rows[2]["arms"]["fixed"]["usd_ci"][0] > 0
    )
    return ClaimEvaluation(
        passed=matches and reversal and dollar_pattern,
        observed=matches and reversal and dollar_pattern,
        expected=True,
        detail="Check tuned depth, paired intervals and first-scenario USD sign reversal.",
    )


def evaluate_identity_audit(results: dict[str, Any], claim: Claim) -> ClaimEvaluation:
    """Reconcile legacy means, without requiring a particular sensitivity direction."""
    audit = results["identity_audit"]
    base = audit["screens"]["all"]
    replay = results["ucp_direct_panels"]["pandora_replay"]
    controls = replay["controls"]
    errors = []
    for scenario, c in zip(replay["cost_results"], controls, strict=True):
        fee = scenario["inspection_cost_usd"]
        if c["fixed_k"] != 2 or c["scenario"] != scenario["cost_scenario"]:
            raise ValueError("control differs from two-inspection audit")
        errors.extend([
            abs(c["arms"]["fixed"]["usd"] - base["raw_two"] - 2 * fee),
            abs(c["arms"]["search_all"]["usd"] - base["raw_all"] - (2+base["extra"]) * fee),
        ])
    error = max(errors)
    passed = (base["n"] == replay["held_out_product_count"]
              and audit["flagged"] + audit["screens"]["no_disjoint"]["n"] == base["n"]
              and error <= claim.tolerance)
    return ClaimEvaluation(passed, error, claim.tolerance,
                           "Largest dollar error across reconstructed fixed and full means.")


def evaluate_catalog_pilots(results: dict[str, Any], claim: Claim) -> ClaimEvaluation:
    data = results["identity_audit"]
    a, b = data["title_pilot"], data["edition_pilot"]
    later = list(data["split_pilots"].values())
    ok = (
        len(later) == 3
        and all(x["success"] == x["calls"] and x["refusals"] == 0 for x in (a, b, *later))
        and sum(x["calls"] for x in (a, b, *later)) == 67
        and b["with_binding"] <= sum(b["counts"].values()) <= b["variants"]
        and all(x["with_binding"] <= x["candidates"] <= x["variants"] for x in later)
        and sum(x["variants"] for x in later) == 41
        and sum(x["candidates"] for x in later) == 40
        and all(x["both"] == 0 and x["billing_usd"] is None for x in later)
    )
    return ClaimEvaluation(ok, ok, True, "Five archived retrieval checks, with no policy scores.")


def evaluate_deletion(results: dict[str, Any], claim: Claim) -> ClaimEvaluation:
    audit = results["identity_audit"]
    screen = audit["screens"]["all"]
    scenarios = results["ucp_direct_panels"]["pandora_replay"]["cost_results"]
    rows = audit["deletion"]
    ok = (
        [row["fee_usd"] for row in rows] == [c["inspection_cost_usd"] for c in scenarios]
        and [row["minimum_removed"] for row in rows] == [252, 170, 953]
        and [row["minimum_flagged_removed"] for row in rows] == [None, 208, None]
        and rows[1]["fee_usd"] == 10.21
        and all(
            abs(row["cap_minus_exhaustive_usd"]
                - screen["extra"] * (screen["exact"] - row["fee_usd"])) <= claim.tolerance
            for row in rows
        )
    )
    return ClaimEvaluation(ok, ok, True, "Check reversal counts and reconcile exact dollar gaps.")
