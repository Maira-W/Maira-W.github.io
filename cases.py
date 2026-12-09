"""The second layer of the portfolio: what each case-study page shows, the Q&A, the interactive chart and the skills matrix.

Text that describes a project comes from its README: either lifted word for word by build.py (the sections named below) or written
here with "proof" (exact README text that must occur, checked on every build). Interface wording (chart instructions) is not a claim
about results, so it carries no proof.
"""

# For each project: which README sections feed the page. "intro" and "note" name the first words of the README paragraphs to use.
CASES = {
    "financial-inclusion": {
        "intro": ["Only 27% of Pakistani adults have a financial account"],
        "note": None,
        "sections": {"found": "What the data show", "shows": "What this project shows", "how": "How it works", "limits": "Limitations",
                     "reproduce": "Reproduce it"},
        "figures": ["06_map_branch_density.png", "01_cross_country_account_vs_income.png", "03_who_is_left_out.png", "09_rural_urban_gap.png",
                    "14_planner_outcomes.png"],
        "powerbi": ["01_overview.png", "03_where.png", "05_gaps.png", "06_planner.png"],
        "faq": [
            {"q": "Why combine four sources instead of using one survey?",
             "a": "The Findex survey cannot be broken down to districts, so it answers who is left out across the country. The district "
                  "picture comes from the State Bank's branch registers and the 2023 census, and those results are about branches, not "
                  "about account ownership.",
             "proof": ["The Findex survey cannot be broken down to districts.", "District results are about branches, not about account ownership.",
                       "the 2023 census"]},
            {"q": "Does the model tell you where to build branches?",
             "a": "No. The access model is a peer comparison: it says which districts have fewer branches than similar districts, not how many "
                  "a district needs. It flags 15 districts as short, but chance alone would flag about 12, so it is a review list.",
             "proof": ["The access model is a peer comparison. It says which districts have fewer branches than similar districts, not how many "
                       "a district needs.", "chance alone would flag about 12, so read it as a review list"]},
        ],
        "chart": {"kind": "scatter", "title": "Account ownership against income, 138 economies",
                  "how_to": "Each dot is an economy. Pick a country or a region to compare it with what its income predicts.",
                  "files": ["cross_country.csv"]},
    },
    "remittance-corridors": {
        "intro": ["Overseas Pakistanis sent home"],
        "note": None,
        "sections": {"found": "What the data show", "do": "What to do with it", "how": "How it works", "limits": "Limitations",
                     "reproduce": "Reproduce it"},
        "figures": ["01_corridor_shares.png", "02_region_mix.png", "04_monthly_total.png", "06_eid_by_corridor.png"],
        "powerbi": [],
        "faq": [
            {"q": "How sure are you that money arrives early before Eid?",
             "a": "Only moderately. In the 21 days before Eid, remittances run about +10.6% above trend (95% range -1.3% to +23.9%), and 12% of "
                  "made-up Eid calendars find a lift as large, so I call it borderline. The corridor results are exploratory (10 were tested).",
             "proof": ["(95% range -1.3% to +23.9%)", "That is borderline: 12% of made-up Eid calendars find a lift as large.",
                       "the corridor results are exploratory (10 were tested)"]},
            {"q": "What do these figures leave out?",
             "a": "Informal flows are not counted, only remittances through formal channels recorded by the central bank. The figures are in US "
                  "dollars, so exchange-rate effects are not modelled. And the monthly country data end in April 2024, so the Eid result rests "
                  "on 46 months and about nine Eids.",
             "proof": ["Informal flows are not counted.", "US dollars only; exchange-rate effects are not modelled.",
                       "Monthly country data end in April 2024, so the Eid result rests on 46 months and about nine Eids."]},
        ],
        "chart": {"kind": "bars", "title": "The corridors, FY26",
                  "how_to": "Switch the measure to see which corridors are big, which are growing and which added the most dollars.",
                  "files": ["corridor_summary.csv"]},
    },
    "psx-sectors": {
        "intro": ["Over the five years from 27 October 2021"],
        "note": None,
        "sections": {"found": "What the data show", "do": "What to take from it", "how": "How it works", "limits": "Limitations",
                     "reproduce": "Reproduce it"},
        "figures": ["02_sharpe_ranking.png", "01_risk_vs_return.png", "03_growth_of_100.png", "10_alpha_and_beta.png", "11_out_of_sample.png"],
        "powerbi": ["01_overview.png", "06_alpha.png", "07_moves.png", "08_oos.png"],
        "faq": [
            {"q": "Does Fertilizer's record mean it will keep winning?",
             "a": "No. Fertilizer finishes first in only 54% of the resampled histories, no sector's alpha holds up once all 22 are tested "
                  "together, and five years is short: one cycle of the policy rate rising and falling. Past performance does not predict "
                  "future returns.",
             "proof": ["Fertilizer finishes first in only 54% of the resampled histories", "No sector's alpha holds up once all 22 are tested together.",
                       "Five years is short:", "Past performance does not predict future returns."]},
            {"q": "Why are some sectors not ranked?",
             "a": "Sectors with fewer than 4 qualifying companies are not ranked: Leather and tanneries, Modarabas, Apparel, Textile weaving, "
                  "Tobacco and Cable and electrical goods.",
             "proof": ["Sectors with fewer than 4 qualifying companies are not ranked",
                       "(Leather and tanneries, Modarabas, Apparel, Textile weaving, Tobacco and Cable and electrical goods)"]},
        ],
        "chart": {"kind": "sectors", "title": "How sure is the ranking?",
                  "how_to": "Each row is a sector's Sharpe ratio with its 95% range. Choose a sector to see how often resampling put it in each rank.",
                  "files": ["sector_summary.csv", "sector_rank_distribution.csv"]},
    },
    "credit-scorecard": {
        "intro": ["**Who will miss next month's card payment", "A points scorecard of the kind banks use"],
        "note": "> **Read this first.**",
        "sections": {"found": "The answer", "how": "What was done", "limits": "What this cannot tell you", "reproduce": "Run it"},
        "figures": ["10_profit_curve.png", "01_default_by_status.png", "08_scorecard_points.png", "11_policy_rate_scenarios.png",
                    "19_stress_and_pricing.png"],
        "powerbi": [],
        "faq": [
            {"q": "Why use Taiwanese data in a project about Pakistan?",
             "a": "I found no public borrower-level credit data for Pakistan. What is Pakistani is the cost of money (the State Bank's policy rate) "
                  "and the card pricing. A Pakistani lender would refit the scorecard on its own accounts; what carries over is the method and "
                  "the link between the policy rate and the cut-off.",
             "proof": ["I found no public borrower-level credit data for Pakistan",
                       "A Pakistani lender would refit the scorecard on its own accounts; what carries over is the method and the link between "
                       "the policy rate and the cut-off."]},
            {"q": "Why a scorecard when gradient boosting ranks better?",
             "a": "Gradient boosting ranks better by 0.023 AUC, a difference larger than the noise of a 6,000-account test. But the scorecard "
                  "keeps 92% of the boosting model's lead over a coin toss, and unlike it can be read line by line.",
             "proof": ["Gradient boosting ranks better by 0.023 AUC", "a difference that is larger than the noise of a 6,000-account test",
                       "The scorecard keeps 92% of the gradient-boosting model's lead over a coin toss, and unlike it can be read line by line."]},
        ],
        "chart": {"kind": "credit", "title": "Where should a lender draw the line?",
                  "how_to": "The first view shows profit per account as more accounts are approved. The second shows what each policy-rate date does "
                            "to the cut-off.",
                  "files": ["profit_curve.csv", "cutoffs.csv", "scenarios.csv"]},
    },
    "wallet-funnel": {
        "intro": ["**Where sign-ups to a Pakistani mobile wallet drop out"],
        "note": "> **The users are simulated; the anchors are real.**",
        "sections": {"found": "What the analysis found", "do": "What to do", "how": "What is real and what is simulated", "limits": "Limits",
                     "reproduce": "Run it"},
        "how_title": "What is real and what is simulated",
        "figures": ["01_funnel.png", "03_gender_gap.png", "09_experiment1.png", "16_sequential.png", "21_sindh_launch.png", "13_truth_recovery.png"],
        "powerbi": [],
        "faq": [
            {"q": "Why simulate the app instead of using real data?",
             "a": "No wallet provider publishes data on its users. And because every effect in the simulation was planted, the analysis could be "
                  "marked against the truth: its 95% intervals covered 64 of the 69 planted values.",
             "proof": ["No wallet provider publishes data on its users",
                       "Its 95% intervals covered 64 of the 69 planted values (93%), close to the 95% that chance allows."]},
            {"q": "Can the findings be applied to a real wallet?",
             "a": "Not as numbers. They show what the analysis does with data that behave the way the simulation says; a real app would differ "
                  "in every effect size, and probably in which effects exist.",
             "proof": ["a real app would differ in every effect size, and probably in which effects exist."]},
        ],
        "chart": {"kind": "funnel", "title": "Where do sign-ups drop out?",
                  "how_to": "Compare everyone, women and men at each step of the funnel, then look at what the simpler CNIC check changed.",
                  "files": ["funnel_overall.csv", "gender_gap.csv", "exp1_metrics.csv"]},
    },
}

# The skills matrix: each row names a skill; each cell is the README keyword (matched ignoring case) that shows the project uses it.
MATRIX = [
    {"skill": "Interactive dashboards", "cells": {"financial-inclusion": "dashboard", "remittance-corridors": "dashboard", "psx-sectors": "dashboard",
                                                    "credit-scorecard": "dashboard", "wallet-funnel": "dashboard"}},
    {"skill": "Power BI and DAX", "cells": {"financial-inclusion": "73 DAX measures", "psx-sectors": "85 DAX measures"}},
    {"skill": "Confidence intervals and resampling",
     "cells": {"financial-inclusion": "bootstrap", "remittance-corridors": "95% range", "psx-sectors": "resampl", "credit-scorecard": "bootstrap",
               "wallet-funnel": "95% CI"}},
    {"skill": "Regression and logistic models",
     "cells": {"financial-inclusion": "regression with robust errors", "credit-scorecard": "logistic regression", "wallet-funnel": "Regression adjustment"}},
    {"skill": "A/B tests, CUPED and sequential tests", "cells": {"wallet-funnel": "CUPED"}},
    {"skill": "Difference-in-differences and placebo tests",
     "cells": {"remittance-corridors": "placebo", "wallet-funnel": "difference-in-differences"}},
    {"skill": "Multiple-testing correction",
     "cells": {"psx-sectors": "a correction for looking at 22 sectors at once", "wallet-funnel": "Holm"}},
    {"skill": "Credit scoring, calibration and fairness", "cells": {"credit-scorecard": "fairness"}},
    {"skill": "Stress tests and scenarios", "cells": {"credit-scorecard": "stress test"}},
    {"skill": "Risk and return measures", "cells": {"psx-sectors": "Sharpe"}},
    {"skill": "Seasonality and time series", "cells": {"remittance-corridors": "season"}},
    {"skill": "Maps and census data", "cells": {"financial-inclusion": "census"}},
    {"skill": "Survival and retention analysis", "cells": {"wallet-funnel": "Kaplan"}},
    {"skill": "Simulation with planted truths", "cells": {"wallet-funnel": "planted"}},
    {"skill": "One-command, tested rebuilds",
     "cells": {"financial-inclusion": "python -m", "remittance-corridors": "python -m", "psx-sectors": "python -m", "credit-scorecard": "python -m",
               "wallet-funnel": "python -m"}},
]
