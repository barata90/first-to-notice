"""Who is watched, and where."""

PLAYERS = {
    "gxbank": {"name": "GXBank", "kind": "Digital bank", "prefix": ["my,gxbank)/"], "app": ("gxbank", 6454673510)},
    "ryt": {"name": "Ryt Bank", "kind": "Digital bank", "prefix": ["my,rytbank)/"], "app": ("ryt-bank-ai-powered-bank", 6480042570)},
    "aeon": {"name": "AEON Bank", "kind": "Digital bank", "prefix": ["my,com,aeonbank)/"], "app": ("aeon-bank", 6469771768)},
    "boost": {"name": "Boost", "kind": "Wallet and digital bank", "prefix": ["co,myboost)/"], "app": ("boost-app-malaysia", 1235987570)},
    "tng": {"name": "Touch 'n Go eWallet", "kind": "Wallet", "prefix": ["my,com,tngdigital)/"], "app": ("touch-n-go-ewallet", 1344696702)},
    "setel": {"name": "Setel", "kind": "Fuel and driver app", "prefix": ["com,setel)/"], "app": ("setel-budi-madani", 1441424081)},
    "bigpay": {"name": "BigPay", "kind": "Wallet", "prefix": ["com,bigpayme)/"], "app": ("bigpay-financial-services", 1243379690)},
    # Release notes only
    "boostbank": {"name": "Boost Bank", "kind": "Digital bank", "prefix": [], "app": ("boost-bank", 6468943740)},
    "mae": {"name": "MAE by Maybank2u", "kind": "Bank app", "prefix": [], "app": ("mae-by-maybank2u", 1481028763)},
    "shopeepay": {"name": "ShopeePay", "kind": "Wallet", "prefix": [], "app": ("shopeepay", 6497068994)},
    "kaf": {"name": "KAF Digital Bank", "kind": "Digital bank", "prefix": [], "app": ("kaf", 6737322503)},
}
WEB = [k for k, v in PLAYERS.items() if v["prefix"]]

# Companies that sell the tools behind loyalty, referral and notification campaigns.
VENDORS = {
    "braze": ("Braze", "com,braze)/", "braze.com"),
    "customerio": ("Customer.io", "io,customer)/", "customer.io"),
    "clevertap": ("CleverTap", "com,clevertap)/", "clevertap.com"),
    "onesignal": ("OneSignal", "com,onesignal)/", "onesignal.com"),
    "talonone": ("Talon.One", "one,talon)/", "talon.one"),
    "airship": ("Airship", "com,airship)/", "airship.com"),
    "capillary": ("Capillary", "com,capillarytech)/", "capillarytech.com"),
    "moengage": ("MoEngage", "com,moengage)/", "moengage.com"),
    "webengage": ("WebEngage", "com,webengage)/", "webengage.com"),
    "insider": ("Insider One", "com,useinsider)/", "useinsider.com"),
    "antavo": ("Antavo", "com,antavo)/", "antavo.com"),
}
# Read by hand on 25 December 2026 at adstransparency.google.com: all regions, ads shown between 26 September and 25 December.
# The site rounds large numbers. Google only: no Meta, LinkedIn or events.
VENDOR_ADS = {"braze": 900, "customerio": 700, "clevertap": 300, "onesignal": 200, "talonone": 86, "airship": 69,
              "capillary": 20, "moengage": 10, "webengage": 6, "insider": 1, "antavo": 0}
# The same page for Malaysia: (any time, last 90 days). Setel was read for any time only.
PLAYER_ADS = {"gxbank": (71, 20), "ryt": (26, 15), "aeon": (14, 7), "tng": (31, 21), "boost": (300, 0), "bigpay": (0, 0), "setel": (30, None)}

# Pages read live every week. The robot rules of each site are checked first.
LIVE = {
    "gxbank": ["https://gxbank.my/", "https://gxbank.my/savings-account", "https://gxbank.my/bonus-pocket", "https://gxbank.my/fixed-deposit",
               "https://gxbank.my/debit-card", "https://gxbank.my/campaign-tnc", "https://gxbank.my/bizaccount", "https://gxbank.my/flexicredit",
               "https://gxbank.my/campaign-1000000dreams-fcreferralrara", "https://gxbank.my/notices"],
    "aeon": ["https://www.aeonbank.com.my/", "https://www.aeonbank.com.my/deposit", "https://www.aeonbank.com.my/promotions/awareness",
             "https://www.aeonbank.com.my/rewards/referral", "https://www.aeonbank.com.my/debit-card", "https://www.aeonbank.com.my/deposit/term-deposit",
             "https://www.aeonbank.com.my/rewards/neko-missions"],
    "ryt": ["https://www.rytbank.my/", "https://www.rytbank.my/savings-account", "https://www.rytbank.my/referral", "https://www.rytbank.my/ryt-card",
            "https://www.rytbank.my/campaign-terms-and-conditions", "https://www.rytbank.my/ryt-promos", "https://www.rytbank.my/bonus-interest-campaign"],
    "boost": ["https://myboost.co/", "https://myboost.co/personal/promotions", "https://myboost.co/boost-bank"],
    "setel": ["https://www.setel.com/"], "bigpay": ["https://www.bigpayme.com/"],
    "tng": ["https://www.tngdigital.com.my/", "https://www.tngdigital.com.my/promotions"],
}
