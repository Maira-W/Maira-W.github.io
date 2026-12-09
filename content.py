"""Everything the portfolio says, as data. build.py turns it into the page.

Every statement about a project's results carries "proof": exact text that must occur in that project's own README (a copy is kept
in sources/). The build and the tests stop if a proof is missing, so the page cannot drift from the projects.
Inline markup in texts: `code` and **bold** only.
"""

SITE = {
    "name": "Maira Waheed",                       # from the user's public GitHub profile README: confirm before publishing
    "role": "Data analyst",
    "org": "Business Data Analytics graduate, fintech major",
    "about_tools": "I work in Python (pandas, statsmodels, scikit-learn), Power BI with DAX and interactive dashboards, and I keep every "
                   "project in Git with automated tests.",
    "card_tools": ["Python", "pandas", "statsmodels", "scikit-learn", "Power BI", "DAX", "Plotly", "Jupyter", "Git", "pytest"],   # each must be among the skills below
    "lead": "Five projects built from public data. Each has a live dashboard to explore, a memo to read and code anyone can rerun.",
    "trust": "Every result quoted on this site is checked against the project's own README by an automated build.",
    "title": "Maira Waheed: data analyst portfolio",
    "description": "Data analyst portfolio: five open projects on Pakistan's finance (financial inclusion, remittances, the stock market, "
                   "credit risk, a mobile wallet), each with a live dashboard, a memo and tested code.",
    "tagline": "I turn public data on Pakistan's finance into clear answers, and I say how sure I am.",
    "intro": "Business Data Analytics graduate (fintech major), looking for a first data analyst role in Pakistan. Five projects, each built "
             "from public data, rebuilt with one command, tested, and honest about what it cannot tell you.",
    "url": "https://maira-w.github.io/",
    "github": "https://github.com/Maira-W",
    "email": "mairawaheed251@gmail.com",           # from the user's public GitHub profile README: confirm before publishing
    "linkedin": None,
    "open_to": "Open to data analyst roles in Pakistan.",
    "updated": "December 2026",
}

# What the five projects add up to; each fact is checked against the READMEs (same-named proofs).
FACTS = [
    {"number": "5", "label": "projects, each with a live dashboard",
     "proof": [("pakistan-financial-inclusion", "maira-w.github.io/pakistan-financial-inclusion"),
               ("pakistan-remittance-corridors", "maira-w.github.io/pakistan-remittance-corridors"),
               ("psx-sector-risk-return", "maira-w.github.io/psx-sector-risk-return"),
               ("credit-risk-scorecard", "maira-w.github.io/credit-risk-scorecard"),
               ("mobile-wallet-funnel", "maira-w.github.io/mobile-wallet-funnel")]},
    {"number": "2", "label": "Power BI reports, with 73 and 85 DAX measures",
     "proof": [("pakistan-financial-inclusion", "73 DAX measures"), ("psx-sector-risk-return", "85 DAX measures")]},
    {"number": "5/5", "label": "with automated tests running on GitHub",
     "proof": [(r, "actions/workflows/ci.yml/badge.svg") for r in
               ("pakistan-financial-inclusion", "pakistan-remittance-corridors", "psx-sector-risk-return", "credit-risk-scorecard",
                "mobile-wallet-funnel")]},
    {"number": "MIT", "label": "licensed and open to read, run and check",
     "proof": [(r, "licence: MIT") for r in ("pakistan-financial-inclusion", "pakistan-remittance-corridors", "psx-sector-risk-return",
                                              "credit-risk-scorecard")] + [("mobile-wallet-funnel", "licence: MIT")]},
]

PROJECTS = [
    {
        "id": "financial-inclusion",
        "repo": "pakistan-financial-inclusion",
        "topic": "Financial inclusion",
        "title": "Financial inclusion in Pakistan",
        "subtitle": "Where the gaps are, and who is left out",
        "pitch": "Four public sources combined down to 120 districts to show where Pakistan's account gap is and who is left out, then "
                 "tested against where new bank branches would actually help.",
        "pitch_proof": ["combining four public sources down to 120 districts"],
        "findings": [
            {"text": "Only 27% of Pakistani adults have a financial account, 25 points fewer than the country's income would predict.",
             "proof": ["Only 27% of Pakistani adults have a financial account, 25 points fewer than the country's income would predict."]},
            {"text": "Between 2021 and 2024 men's account ownership rose from 28% to 42%, but women's fell from 13.5% to 11.9% and the "
                     "poorest 40% fell from 18% to 14%.",
             "proof": ["men's account ownership rose from 28% to 42%, but women's fell from 13.5% to 11.9% and the poorest 40% fell "
                       "from 18% to 14%"]},
            {"text": "Bank branches grew 19% between 2020 and 2024, but the half of districts that started with the fewest per person "
                     "got 15% of the 2,766 net new branches.",
             "proof": ["Bank branches grew 19% between 2020 and 2024", "got 15% of the 2,766 net new branches"]},
        ],
        "limit": {"text": "The model flags 15 districts as short of branches, but chance alone would flag about 12, so it is a review list, "
                          "not a verdict.",
                  "proof": ["flags 15 districts as short", "chance alone would flag about 12, so read it as a review list"]},
        "how": [
            {"text": "Joined the World Bank's Global Findex survey, State Bank branch registers and wallet statistics, and the 2023 "
                     "census to 120 districts.",
             "proof": ["combining four public sources down to 120 districts", "the 2023 census"]},
            {"text": "Modelled how many branches a district of that size, urbanisation and development should have, and compared that "
                     "with what exists.",
             "proof": ["A model of how many branches a district of that size, urbanisation and development should have"]},
            {"text": "Compared two rules for placing 1,000 new access points: placing them by that gap would raise inequality (Gini 0.30 "
                     "to 0.32), while evening out people per branch removes all 41 low-density districts and cuts it to 0.25.",
             "proof": ["(Gini 0.30 to 0.32)", "removes all 41 low-density districts and cuts it to 0.25"]},
        ],
        "made": [
            {"text": "Interactive dashboard with a district map and a branch-placement planner (seven tabs).",
             "proof": ["seven tabs, a district map and a branch-placement planner"]},
            {"text": "Nine-page Power BI report with 73 DAX measures.", "proof": ["nine-page Power BI report", "73 DAX measures"]},
            {"text": "Policy memo, executed notebook, method note and data dictionary.",
             "proof": ["Recommendation memo", "Analysis notebook", "data dictionary"]},
        ],
        "libs": ["pandas", "statsmodels", "scikit-learn", "plotly", "shapely"],
        "topics": ["Power BI + DAX", "District-level data", "Policy memo"],
        "accent": "#6aaaf2",
        "kpis": [
            {"value": "27%", "label": "of Pakistani adults have a financial account",
             "proof": ["Only 27% of Pakistani adults have a financial account"]},
            {"value": "6th lowest", "label": "of 138 economies for account ownership",
             "proof": ["Pakistan ranks 6th lowest of 138 economies for account ownership"]},
            {"value": "30% vs 95%", "label": "of women and of men own a mobile phone, the widest gap of 138 economies",
             "proof": ["Only 30% of women own a mobile phone against 95% of men: the largest gap among 138 economies"]},
        ],
        "shot": {"alt": "The first tab of the interactive dashboard, headed \"The short version\": six headline figures and six numbered "
                        "findings on who is left out of Pakistan's formal finance.",
                 "caption": "The interactive dashboard, first tab"},
        "tools": [
            {"key": "python", "proof": []},
            {"key": "powerbi", "proof": ["73 DAX measures"]},
            {"key": "dashboard", "proof": ["seven tabs, a district map and a branch-placement planner"]},
            {"key": "notebook", "proof": ["Analysis notebook"]},
            {"key": "tests", "proof": ["actions/workflows/ci.yml/badge.svg"]},
            {"key": "memo", "proof": ["Recommendation memo"]},
        ],
        "memo": True,
    },
    {
        "id": "remittance-corridors",
        "repo": "pakistan-remittance-corridors",
        "topic": "Remittances",
        "title": "Pakistan remittance corridors",
        "subtitle": "Where the money comes from, and when it arrives",
        "pitch": "Which countries should a bank, fintech or exchange house serve first, and when should it be ready for the busiest "
                 "weeks? Answered from the State Bank's own figures, with a plain statement of how sure the answer is.",
        "pitch_proof": ["which countries should it serve first, and when should it be ready for the busiest weeks?", "says how sure it is"],
        "findings": [
            {"text": "Overseas Pakistanis sent home $41.6 billion in the year to June 2026, and four corridors carry 69% of it: "
                     "Saudi Arabia, UAE, UK and USA.",
             "proof": ["$41.6 billion", "in the year to June 2026", "Four corridors carry 69% of it:", "Saudi Arabia, UAE, UK and USA"]},
            {"text": "The Gulf states sent 65% in FY20 and 53% in FY23, and 54% in FY26: their share has been steady since FY23.",
             "proof": ["The Gulf states sent 65% in FY20 and 53% in FY23", "and 54% in FY26: the share has been steady since FY23"]},
            {"text": "In the 21 days before Eid, remittances run about +10.6% above trend (95% range -1.3% to +23.9%). That is "
                     "borderline: 12% of made-up Eid calendars find a lift as large.",
             "proof": ["remittances run about **+10.6%** above trend (95% range -1.3% to +23.9%)",
                       "That is borderline: 12% of made-up Eid calendars find a lift as large."]},
        ],
        "limit": {"text": "The Eid lift is clear for the UK, USA and Oman but not for the two largest corridors, so I report it as a "
                          "pattern to check, not a rule.",
                  "proof": ["The lift is clearest in the UK, USA and Oman.", "the two largest corridors do not show a clear lift"]},
        "how": [
            {"text": "Built the corridor picture from the State Bank of Pakistan's Monthly Statistical Bulletin and monthly country data.",
             "proof": ["State Bank of Pakistan, Monthly Statistical Bulletin"]},
            {"text": "Measured the pre-Eid lift against trend, then tested it against made-up Eid calendars (a placebo test) to see "
                     "how easily chance produces a lift that size.",
             "proof": ["12% of made-up Eid calendars find a lift as large"]},
        ],
        "made": [
            {"text": "Interactive dashboard (five tabs: the big picture, corridors, when money arrives, where to focus, method).",
             "proof": ["five tabs: the big picture, corridors, when money arrives, where to focus, method"]},
            {"text": "Recommendation memo, method and data-source notes.", "proof": ["Recommendation memo", "data sources"]},
            {"text": "Result tables as plain CSV, ready for Power BI or Excel.", "proof": ["Data for Power BI or Excel", "plain CSV files"]},
        ],
        "libs": ["pandas", "statsmodels", "plotly"],
        "topics": ["Seasonality", "Placebo test", "Time series"],
        "accent": "#4fd68a",
        "kpis": [
            {"value": "$41.6 bn", "label": "sent home by overseas Pakistanis in the year to June 2026",
             "proof": ["$41.6 billion", "in the year to June 2026"]},
            {"value": "69%", "label": "of it carried by four corridors: Saudi Arabia, UAE, UK and USA",
             "proof": ["Four corridors carry 69% of it:", "Saudi Arabia, UAE, UK and USA"]},
            {"value": "+10.6%", "label": "above trend before Eid, but 12% of made-up Eid calendars find a lift as large",
             "proof": ["In the 21 days before Eid, remittances run about **+10.6%** above trend",
                       "That is borderline: 12% of made-up Eid calendars find a lift as large."]},
        ],
        "shot": {"alt": "The first tab of the interactive dashboard, \"The big picture\": four headline figures, a short summary, a bar "
                        "chart of FY26 remittances by sending country and a stacked chart of the share by region over the years.",
                 "caption": "The interactive dashboard, first tab"},
        "tools": [
            {"key": "python", "proof": []},
            {"key": "dashboard", "proof": ["five tabs: the big picture, corridors, when money arrives, where to focus, method"]},
            {"key": "tests", "proof": ["actions/workflows/ci.yml/badge.svg"]},
            {"key": "memo", "proof": ["Recommendation memo"]},
        ],
        "memo": True,
    },
    {
        "id": "psx-sectors",
        "repo": "psx-sector-risk-return",
        "topic": "Stock market",
        "title": "PSX sector risk and return",
        "subtitle": "Which sectors paid best for the risk",
        "pitch": "Over five years, which sectors of the Pakistan Stock Exchange gave investors the best return for the risk they "
                 "carried, and how sure can we be? A second layer asks whether the leaders earned their record by skill or by luck.",
        "pitch_proof": ["which sectors of the Pakistan Stock Exchange gave investors the best return for the risk they carried?",
                        "says how sure the ranking is", "A second layer asks whether the leaders earned their record by skill or by luck"],
        "findings": [
            {"text": "By return per unit of risk (the Sharpe ratio) the leaders were Fertilizer (1.25), Commercial banks (1.02) and "
                     "Power generation and distribution (0.87); the whole market scored 0.40.",
             "proof": ["the leaders were Fertilizer (1.25), Commercial banks (1.02) and Power generation and distribution (0.87)",
                       "The market's Sharpe ratio was 0.40"]},
            {"text": "The top of the ranking is not secure: Fertilizer finishes first in only 54% of the resampled histories. Read the "
                     "top group as a shortlist, not a winner.",
             "proof": ["Fertilizer finishes first in only 54% of the resampled histories",
                       "Read the top group as a shortlist, not a winner."]},
            {"text": "No sector's alpha holds up once all 22 are tested together: Fertilizer's +28% a year has p = 0.006 on its own, "
                     "0.087 once all 22 sectors are allowed for.",
             "proof": ["No sector's alpha holds up once all 22 are tested together.",
                       "+28% a year (p = 0.006 on its own, 0.087 once all 22 sectors are allowed for)"]},
        ],
        "limit": {"text": "It is analysis of the past, not investment advice, and the ranking moves with the dates used.",
                  "proof": ["It is analysis of the past, not investment advice.", "The ranking moves a fair amount with the dates used."]},
        "how": [
            {"text": "Built an index for each of 22 sectors from the 209 companies that trade regularly, and checked the prices with "
                     "fixed, listed cleaning rules.",
             "proof": ["209 companies that trade regularly", "every correction is listed"]},
            {"text": "Repeated the whole ranking 8 other ways to see whether the choice of method changes the answer.",
             "proof": ["The ranking was repeated 8 ways that change the method"]},
            {"text": "Tested beta and alpha with a correction for looking at 22 sectors at once.",
             "proof": ["a correction for looking at 22 sectors at once"]},
        ],
        "made": [
            {"text": "Interactive dashboard (eight tabs) with a portfolio builder.",
             "proof": ["eight tabs", "portfolios with a builder"]},
            {"text": "Ten-page Power BI report with 85 DAX measures.", "proof": ["10 pages and 85 DAX measures"]},
            {"text": "Step-by-step notebook and recommendation memo.", "proof": ["a step-by-step walk-through with its outputs", "Memo"]},
        ],
        "libs": ["pandas", "numpy", "matplotlib", "yfinance"],
        "topics": ["Sharpe ratio", "Bootstrap resampling", "Multiple-testing correction", "Power BI + DAX"],
        "accent": "#f0b44c",
        "kpis": [
            {"value": "1.25", "label": "Sharpe ratio of the top sector, Fertilizer (the market: 0.40)",
             "proof": ["the leaders were Fertilizer (1.25)", "The market's Sharpe ratio was 0.40"]},
            {"value": "54%", "label": "of resampled histories in which Fertilizer finishes first",
             "proof": ["Fertilizer finishes first in only 54% of the resampled histories"]},
            {"value": "0.087", "label": "p-value of Fertilizer's alpha once all 22 sectors are allowed for",
             "proof": ["0.087 once all 22 sectors are allowed for"]},
        ],
        "shot": {"alt": "The first tab of the interactive dashboard, \"The answer\": four headline figures, a short summary, a risk-and-return "
                        "chart of the sectors and each sector's Sharpe ratio with its 95% range.",
                 "caption": "The interactive dashboard, first tab"},
        "tools": [
            {"key": "python", "proof": []},
            {"key": "powerbi", "proof": ["85 DAX measures"]},
            {"key": "dashboard", "proof": ["eight tabs"]},
            {"key": "notebook", "proof": ["notebooks/sector_risk_return.ipynb"]},
            {"key": "tests", "proof": ["actions/workflows/ci.yml/badge.svg"]},
            {"key": "memo", "proof": ["Memo"]},
        ],
        "memo": True,
    },
    {
        "id": "credit-scorecard",
        "repo": "credit-risk-scorecard",
        "topic": "Credit risk",
        "title": "Credit card default scorecard",
        "subtitle": "Who will miss next month's payment, and where should a lender draw the line?",
        "pitch": "A points scorecard of the kind banks use, built on 30,000 credit card accounts, tested against a gradient-boosting "
                 "model, checked for calibration and fairness, and priced with Pakistan's policy rate.",
        "pitch_proof": ["A points scorecard of the kind banks use, built on 30,000 credit card accounts, tested against a "
                        "gradient-boosting model, checked for calibration and fairness, and priced with Pakistan's policy rate"],
        "findings": [
            {"text": "On 6,000 hold-out accounts the scorecard has an AUC of 0.768 (95% range 0.752 to 0.783), against 0.792 for "
                     "gradient boosting, and unlike it can be read line by line.",
             "proof": ["On 6,000 hold-out accounts the scorecard has an AUC of **0.768** (95% range 0.752 to 0.783)",
                       "gradient boosting gets 0.792", "unlike it can be read line by line"]},
            {"text": "With money at the 12% policy rate, an account is worth approving only while its probability of default is under "
                     "13.4% (a score of 535 or more). At the 22% peak of June 2023 the line falls to 7.7%.",
             "proof": ["its probability of default is under **13.4%**, which is a score of **535** or more",
                       "policy rate, 12% on 27 October 2026", "at the 22% peak of 27 June 2023 it is 7.7%"]},
            {"text": "Sex, age, education and marital status are not inputs, yet 3 of 11 groups are approved at under four-fifths of "
                     "the best-treated group's rate. I flag it rather than hide it.",
             "proof": ["Sex, age, education and marital status are not inputs.",
                       "3 of 11 groups are approved at under four-fifths of the best-treated group's rate"]},
        ],
        "limit": {"text": "The cardholders are 30,000 accounts of one bank in Taiwan in 2005, not Pakistani borrowers: I found no public "
                          "borrower-level credit data for Pakistan. What is Pakistani is the cost of money and the card pricing.",
                  "proof": ["The cardholders are 30,000 accounts of one bank in Taiwan in 2005, not Pakistani borrowers",
                            "I found no public borrower-level credit data for Pakistan"]},
        "how": [
            {"text": "Compared a transparent scorecard with gradient boosting on the same 6,000 hold-out accounts.",
             "proof": ["On 6,000 hold-out accounts"]},
            {"text": "Estimated the loss on a missed payment from the file's own roll rates instead of guessing it.",
             "proof": ["The loss on a missed payment is estimated from the data, not guessed."]},
            {"text": "Stress-tested the cut-off against higher defaults and policy-rate scenarios.",
             "proof": ["Stress tests and pricing."]},
        ],
        "made": [
            {"text": "Interactive dashboard that opens offline in any browser.", "proof": ["no server needed"]},
            {"text": "Recommendation memo, method note and a model card.", "proof": ["Recommendation memo", "Model card"]},
            {"text": "Walkthrough notebook.", "proof": ["Walkthrough notebook"]},
        ],
        "libs": ["scikit-learn", "statsmodels", "lightgbm", "pandas"],
        "topics": ["Credit scoring", "Calibration", "Fairness audit"],
        "accent": "#f2805a",
        "kpis": [
            {"value": "0.768", "label": "AUC on 6,000 hold-out accounts (gradient boosting gets 0.792)",
             "proof": ["On 6,000 hold-out accounts the scorecard has an AUC of **0.768**", "gradient boosting gets 0.792"]},
            {"value": "13.4%", "label": "the highest default risk worth approving at the 12% policy rate",
             "proof": ["its probability of default is under **13.4%**, which is a score of **535** or more",
                       "policy rate, 12% on 27 October 2026"]},
            {"value": "7.7%", "label": "the same line at the 22% policy-rate peak of June 2023",
             "proof": ["at the 22% peak of 27 June 2023 it is 7.7%"]},
        ],
        "shot": {"alt": "The first tab of the interactive dashboard, \"The answer\": five headline figures, the answer under stated "
                        "assumptions, profit per account by approval rule and a table of risk bands.",
                 "caption": "The interactive dashboard, first tab"},
        "tools": [
            {"key": "python", "proof": []},
            {"key": "dashboard", "proof": ["no server needed"]},
            {"key": "notebook", "proof": ["Walkthrough notebook"]},
            {"key": "tests", "proof": ["actions/workflows/ci.yml/badge.svg"]},
            {"key": "memo", "proof": ["Recommendation memo"]},
        ],
        "memo": True,
    },
    {
        "id": "wallet-funnel",
        "repo": "mobile-wallet-funnel",
        "topic": "Product analytics",
        "title": "Mobile-wallet funnel",
        "subtitle": "Where sign-ups drop out, and what two experiments found",
        "pitch": "A simulated wallet app, calibrated to State Bank of Pakistan and World Bank figures, analysed the way a product team "
                 "would, with planted truths that show the analysis gets the right answers.",
        "pitch_proof": ["a simulated app, calibrated to State Bank of Pakistan and World Bank figures, analysed the way a product team "
                        "would, with planted truths that show the analysis gets the right answers"],
        "findings": [
            {"text": "Of 64,546 installs, 37.9% made a first transaction within 30 days. The biggest loss is at the CNIC identity "
                     "check: 15,386 people, 24% of all installs.",
             "proof": ["Of 64,546 installs up to 1 December, 37.9% made a first transaction within 30 days.",
                       "The biggest loss is at the CNIC check: 15,386 people, 24% of all installs"]},
            {"text": "A simpler CNIC check raised first transactions by +3.1 percentage points (95% CI +1.5 to +4.6). The fraud guardrail "
                     "was not settled, so the advice is to ship it with a fraud watch.",
             "proof": ["+3.1 percentage points (95% CI +1.5 to +4.6; p < 0.001)", "The fraud guardrail was not settled",
                       "Ship the simpler CNIC check, with a fraud watch."]},
            {"text": "Because every effect was planted, the analysis could be marked: its 95% intervals covered 64 of the 69 planted "
                     "values (93%), close to the 95% that chance allows.",
             "proof": ["Its 95% intervals covered 64 of the 69 planted values (93%), close to the 95% that chance allows."]},
        ],
        "limit": {"text": "The users are simulated; the anchors are real. No wallet provider publishes data on its users, so the app's "
                          "behaviour is planted and only a few settings are tuned to real figures.",
                  "proof": ["The users are simulated; the anchors are real.",
                            "No wallet provider publishes data on its users"]},
        "how": [
            {"text": "Tuned four settings of the simulation to real State Bank and Findex figures, so the app matches Pakistan where "
                     "data exist.",
             "proof": ["Four of its settings are tuned so that the app matches real Pakistani figures"]},
            {"text": "Ran two A/B tests with a fraud guardrail, and showed how checking daily turns a 5% false-alarm rate into 33%.",
             "proof": ["Daily peeking turned a 5% false-alarm rate into 33%."]},
            {"text": "Estimated a launch nobody randomised, more cash-in agents in Sindh, by difference-in-differences, and said why "
                     "one treated province makes for fragile evidence.",
             "proof": ["By difference-in-differences the Sindh agent launch raised first cash-ins by about 7.5 points",
                       "one treated province makes for fragile evidence"]},
        ],
        "made": [
            {"text": "Interactive dashboard with tabs for the funnel, retention, both experiments and the Sindh launch.",
             "proof": ["Interactive dashboard"]},
            {"text": "Recommendation memo, method note and simulation note.",
             "proof": ["Recommendation memo", "Method", "Simulation and data"]},
            {"text": "Walkthrough notebook.", "proof": ["Walkthrough notebook"]},
        ],
        "libs": ["pandas", "statsmodels", "scipy"],
        "topics": ["A/B testing", "Sequential testing", "Causal inference", "Simulation"],
        "accent": "#b49bf5",
        "kpis": [
            {"value": "37.9%", "label": "of 64,546 installs made a first transaction within 30 days",
             "proof": ["Of 64,546 installs up to 1 December, 37.9% made a first transaction within 30 days."]},
            {"value": "+3.1 pts", "label": "more first transactions from a simpler CNIC check (95% CI +1.5 to +4.6)",
             "proof": ["+3.1 percentage points (95% CI +1.5 to +4.6; p < 0.001)"]},
            {"value": "64 of 69", "label": "planted effects inside the analysis's 95% intervals (93%)",
             "proof": ["Its 95% intervals covered 64 of the 69 planted values (93%)"]},
        ],
        "shot": {"alt": "The first tab of the interactive dashboard, \"The answer\": a note that the users are simulated, five headline "
                        "figures, what to do and what the analysis found.",
                 "caption": "The interactive dashboard, first tab"},
        "tools": [
            {"key": "python", "proof": []},
            {"key": "dashboard", "proof": ["Interactive dashboard"]},
            {"key": "notebook", "proof": ["Walkthrough notebook"]},
            {"key": "tests", "proof": ["actions/workflows/ci.yml/badge.svg"]},
            {"key": "memo", "proof": ["Recommendation memo"]},
        ],
        "memo": True,
    },
]

HOW = [
    {"title": "Show the working",
     "text": "Each project rebuilds from its raw files with one command, and its documents are generated from the results, so a "
             "number in the text cannot disagree with the data.",
     "proof": [("pakistan-financial-inclusion", "so a number in the text cannot disagree with the data"),
               ("pakistan-financial-inclusion", "python -m fininc all"), ("mobile-wallet-funnel", "python -m walletfunnel all")]},
    {"title": "Say how sure",
     "text": "Results come with intervals, resampling or placebo tests, and the write-up says plainly when the honest answer is "
             "\"borderline\" or \"a shortlist, not a winner\".",
     "proof": [("pakistan-remittance-corridors", "That is borderline"),
               ("psx-sector-risk-return", "Read the top group as a shortlist, not a winner")]},
    {"title": "Test the method on a known answer",
     "text": "Models are checked on cases with known answers. In the wallet project I planted every effect in a simulated app, then "
             "checked that the analysis finds them: 64 of 69.",
     "proof": [("pakistan-financial-inclusion", "every model on cases with known answers"),
               ("mobile-wallet-funnel", "covered 64 of the 69 planted values")]},
    {"title": "State the limits first",
     "text": "Every project says early what it cannot tell you: the credit data are from Taiwan, the wallet users are simulated, the "
             "stock ranking is not advice.",
     "proof": [("credit-risk-scorecard", "Read this first."), ("mobile-wallet-funnel", "The users are simulated; the anchors are real."),
               ("psx-sector-risk-return", "not investment advice")]},
]

# Skills: tools are checked against the projects' requirements.txt ("libs") and everything else against the READMEs ("proof").
SKILLS = [
    {"group": "Analysis in Python",
     "items": ["pandas", "NumPy", "SciPy", "statsmodels", "scikit-learn", "LightGBM"],
     "libs": ["pandas", "numpy", "scipy", "statsmodels", "scikit-learn", "lightgbm"], "proof": []},
    {"group": "Dashboards and reports",
     "items": ["Power BI and DAX", "Plotly dashboards", "Matplotlib", "Jupyter notebooks", "Memos for decision-makers"],
     "libs": ["plotly", "matplotlib"],
     "proof": [("pakistan-financial-inclusion", "73 DAX measures"), ("pakistan-financial-inclusion", "Analysis notebook"),
               ("pakistan-financial-inclusion", "Recommendation memo")]},
    {"group": "Working practice",
     "items": ["Git and GitHub", "GitHub Actions", "pytest", "Checksummed raw data", "One-command rebuilds"],
     "libs": [],
     "proof": [("pakistan-financial-inclusion", "actions/workflows/ci.yml/badge.svg"), ("pakistan-remittance-corridors", "pytest"),
               ("pakistan-financial-inclusion", "raw files match their checksums"), ("pakistan-remittance-corridors", "python -m remit all")]},
    {"group": "Methods",
     "items": ["Regression and logistic models", "Confidence intervals and resampling", "A/B tests, CUPED and sequential tests",
               "Difference-in-differences", "Credit scorecards, calibration and fairness checks", "Seasonality and placebo tests",
               "Multiple-testing correction"],
     "libs": [],
     "proof": [("mobile-wallet-funnel", "CUPED"), ("mobile-wallet-funnel", "O'Brien-Fleming"),
               ("mobile-wallet-funnel", "difference-in-differences"), ("psx-sector-risk-return", "resampled histories"),
               ("psx-sector-risk-return", "a correction for looking at 22 sectors at once"),
               ("credit-risk-scorecard", "checked for calibration and fairness"), ("pakistan-remittance-corridors", "made-up Eid calendars")]},
    {"group": "Data I have used",
     "items": ["World Bank Global Findex", "State Bank of Pakistan", "Pakistan Bureau of Statistics (2023 census)",
               "PSX company lists with Yahoo Finance prices", "UCI Machine Learning Repository"],
     "libs": [],
     "proof": [("pakistan-financial-inclusion", "World Bank Global Findex"), ("pakistan-financial-inclusion", "State Bank of Pakistan"),
               ("pakistan-financial-inclusion", "Pakistan Bureau of Statistics"),
               ("psx-sector-risk-return", "daily prices from Yahoo Finance"), ("credit-risk-scorecard", "UCI Machine Learning Repository")]},
]

ABOUT = [
    "I am a Business Data Analytics graduate with a fintech major, looking for my first data analyst job in Pakistan.",
    "I like questions where a number changes a decision: where to put branches, which corridors to serve first, where to draw a "
    "credit line, which product change to ship. I work from public data (the State Bank of Pakistan, the World Bank, the Pakistan "
    "Bureau of Statistics, the PSX) and write for the person who has to act on it: a short memo, a dashboard, and the method for "
    "anyone who wants to check.",
    "I enjoy turning complex data into simple, clear insights that help decision-making.",     # the user's own words, from their GitHub profile
]
