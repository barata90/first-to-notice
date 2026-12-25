"""Eleven vendors of loyalty, referral and message tools: what they say, how they sell, what to ask.

Written by hand from the first and the last archived front page of each one. Own words, no copied lines.
`route` is what the front page asks a visitor to do. It is the best public sign of who they sell to.
"""

PARTNERS = {
    "braze": dict(sells="Messages", then="A platform for contact between brands and people, in real time.", now="Sells results of marketing, with AI agents as a new product.", route="Free trial or talk to sales",
                  reads="The biggest advertiser of the group by far. It buys attention instead of waiting for it.", ask="Which parts of the AI product are in the price, and which are charged by use?"),
    "customerio": dict(sells="Messages", then="Automation for messages.", now="More effect from each message, with an agent that builds the campaign.", route="Free 14-day trial, no card",
                       reads="Few front page words, many ads, a trial without a card. Built to win small teams without a salesperson.", ask="Can the finance team live with a bill that grows with the contact list?"),
    "clevertap": dict(sells="Messages", then="More value from each customer over time.", now="Decisions by software in every contact, with several agents by task.", route="Personal demo",
                      reads="Website popularity doubled in a year while the ad count stayed in the hundreds. Names Asia on the front page.", ask="Which customers in Southeast Asia can we call?"),
    "onesignal": dict(sells="Messages", then="Push messages, fewer lost users.", now="Users are leaving, and AI can win them back.", route="Free to start",
                      reads="Sells with a fear, not a feature. The free plan does the selling.", ask="What does the free plan leave out, and when do teams outgrow it?"),
    "talonone": dict(sells="Promotions and loyalty", then="Better incentives for better results.", now="Incentives as a technology, with shopping by AI agents as the new theme.", route="Talk to sales",
                     reads="The biggest climb in popularity here, from outside the top 450,000 to inside the top 180,000, with fewer than a hundred ads.", ask="How does the rule engine stop two offers from being used together?"),
    "airship": dict(sells="Messages", then="A platform for the experience inside an app.", now="Loyalty and growth, with a guarantee of results.", route="Demo",
                    reads="The only one here that promises results on the front page. A guarantee is a price tool: read what counts as a result.", ask="What exactly is guaranteed, and what do we get when it is missed?"),
    "capillary": dict(sells="Loyalty", then="Loyalty as part of a move to digital.", now="Loyalty with AI first.", route="Talk to sales",
                      reads="Names Asia, and speaks to large companies. The last archived copy is from October 2025, so this one needs a fresh look.", ask="How long did the last launch take, from contract to first member?"),
    "moengage": dict(sells="Messages", then="Insight from data, turned into personal messages.", now="The word agentic is now part of its name for itself.", route="Demo",
                     reads="Its title changed from insights to agents. The whole company now stands behind one word.", ask="Which tasks does an agent finish without a person today?"),
    "webengage": dict(sells="Messages", then="Tools to keep users.", now="Customer data plus agentic marketing, six products on one customer record.", route="Demo",
                      reads="The last of the group to say agentic, in October 2026. A follower on message, so ask what is new in the product.", ask="Can we buy one of the six products alone?"),
    "insider": dict(sells="Messages", then="First in personal experiences across channels.", now="A system of agents that improves itself, under a new name.", route="Demo",
                    reads="Rebuilt its name and its claim around agents. Almost no Google ads: it leans on analyst reports.", ask="Which claims come from an analyst report, and what year is it?"),
    "antavo": dict(sells="Loyalty", then="Loyalty software without code, for large companies.", now="Loyalty that brings growth you can measure.", route="Talk to sales",
                   reads="First to say agent, in November 2024, and it has since taken the word off the front page. No Google ads.", ask="Why did the word agent leave the front page?"),
}
