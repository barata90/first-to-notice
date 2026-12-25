"""The change log. Each entry names a page, a pattern for the old state and one for the new.

Nothing here is dated by hand. `watch.verify` finds the last archived copy that still shows
the old state and the first one that shows the new state, and fails if either is missing.

Impact: 5 = moves money or customers now, 1 = worth knowing.
Side:   who the change favours, "customer", "platform" or "neutral".
"""
D = ("Product", "Journey", "Campaign", "Terms", "Message")

E = []


# `effective` is a date that the source itself names: the day a change starts, or the day it was announced.
def add(id, who, dim, title, before, after, page, old, new, impact, side, why, act, effective="", note="", old_page=""):
    assert dim in D, dim
    E.append(dict(id=id, who=who, dim=dim, title=title, before=before, after=after, page=page, old=old, new=new,
                  impact=impact, side=side, why=why, act=act, effective=effective, note=note, old_page=old_page or page))


# ---------------------------------------------------------------- GXBank
add("GX-01", "gxbank", "Terms", "Savings rate cut by a third", "3.00% a year on every ringgit", "2.00% a year on every ringgit",
    "gxbank.my", r"with 3% p\.a\. daily interest rate", r"with 2% p\.a\. daily interest rate", 5, "platform",
    "The launch rate had done its job. The policy rate did not move that day, so this was a choice about growth cost.",
    "Compare deposit offers on the rate after the launch period, and ask when a launch rate ends.", "2024-10-01",
    "The bank gave 25 days' notice, on 6 September 2024.")
add("GX-02", "gxbank", "Campaign", "Card cashback at home cut to a tenth", "1% on everything, no cap", "0.1% at home, 1% only overseas",
    "gxbank.my/debit-card", r"Earn unlimited 1% cashback every", r"0\.1%\s+Cashback on your", 5, "platform",
    "The word unlimited stayed on the page while the rate that most people get fell by 90%.",
    "Log reward rates by where the money is spent. One number per card hides this kind of change.", "2024-11-06")
add("GX-03", "gxbank", "Product", "Borrowing and insurance join the menu", "Savings account and debit card", "Credit line and fraud cover added",
    "gxbank.my", r"Savings Account(?![\s\S]*FlexiCredit)", r"FlexiCredit[\s\S]*Cyber Fraud Protect", 4, "neutral",
    "First sign that the bank would earn from lending, ten months after its first campaign.",
    "Track the first day a product appears in a menu. It comes before the campaigns.")
add("GX-04", "gxbank", "Message", "Customer count goes down, then up", "More than 800,000 customers", "More than 750,000 customers",
    "gxbank.my", r"more than 800,000 Malaysians", r"more than 750,000 Malaysians", 2, "neutral",
    "A public claim was lowered within four weeks. By January 2025 it read one million.",
    "Quote a partner's own numbers with the date you saw them.")
add("GX-05", "gxbank", "Product", "Business banking appears", "Personal banking only", "Business banking in the main menu",
    "gxbank.my", r"Rewards(?![\s\S]*Business Banking)", r"Business Banking", 4, "neutral",
    "Small firms become a second customer group, with their own account and loan.",
    "Open a separate line in the tracker for business offers.")
add("GX-06", "gxbank", "Journey", "Front page leads with a loan calculator", "Front page leads with saving", "Front page opens with instant credit and a calculator",
    "gxbank.my", r"Banking Made Simple|Your Fortune Awaits", r"How much do you need to drawdown", 4, "platform",
    "The first screen shows what a company wants people to do next. Here it moved from saving to borrowing.",
    "Take a monthly picture of the first screen of each partner.")
add("GX-07", "gxbank", "Terms", "Free cash withdrawals limited to one a month", "RM1 fee waived, no limit stated", "RM1 fee waived once a month",
    "gxbank.my/debit-card", r"No MEPS ATM fees \(RM1 waived\)(?! for)", r"for ONE withdrawal per month", 3, "platform",
    "A small line in a list, and a real cost for people who use cash.",
    "Watch the fee lines next to the word free.")
add("GX-08", "gxbank", "Campaign", "Grocery points lose the extra half", "1.5 points for each ringgit", "1 point for each ringgit",
    "gxbank.my/debit-card", r"1\.5x GrabRewards for every RM1", r"\n1x Grab(?:Rewards|Coins) for every RM1", 2, "platform",
    "Partner rewards are easy to trim, because few people watch them.", "Log partner rewards apart from own rewards.", "2025-08-26")
add("GX-09", "gxbank", "Message", "From first digital bank to trusted by a million", "Malaysia's first digital bank", "Trusted by over one million, for life and business",
    "gxbank.my", r"TITLE: GXBank \| Malaysia's first digital bank", r"TITLE: Over 1 million Malaysians trust us", 3, "neutral",
    "Being first stops working as a message once rivals have opened. Size takes its place.",
    "Expect the other new banks to publish customer counts too. One did within a year.")
add("GX-10", "gxbank", "Terms", "Bonus Pocket headline raised", "Up to 3.18%, for three months", "Up to 4.00%, for three months",
    "gxbank.my/bonus-pocket", r"3\.18% p\.a\. for the 3-month tenure", r"4\.00% p\.a\. for the 3-month tenure", 4, "customer",
    "The bank answers rivals that advertise 4%.", "Treat 4% as the going headline in this market.")
add("GX-11", "gxbank", "Terms", "Same 4.00%, twice the wait", "4.00% after three months", "4.00% after six months, 3.18% after three",
    "gxbank.my/bonus-pocket", r"4\.00% p\.a\. for the 3-month tenure", r"4\.00% p\.a\. for the 6-month tenure", 4, "platform",
    "The number on the banner did not change. The time needed to earn it doubled.",
    "Record the condition next to every rate.")
add("GX-12", "gxbank", "Terms", "Bonus Pocket headline drops below 4", "Up to 4.00%", "Up to 3.55%",
    "gxbank.my/bonus-pocket", r"Earn up to\s+4\.00% p\.a\.", r"Earn up to\s+3\.55% p\.a\.", 3, "platform",
    "The app's release note showed the new rate in March. The archive has the page only from June.",
    "Read release notes. They are dated and rarely watched.", "", "The release note of 27 March 2026 already says 3.55%.")
add("GX-13", "gxbank", "Terms", "Bonus Pocket climbs again", "Up to 3.55%", "Up to 3.80%",
    "gxbank.my/bonus-pocket", r"Earn up to\s+3\.55% p\.a\.", r"Earn up to\s+3\.80% p\.a\.", 3, "customer",
    "Two rises in four months, just before the year-end push for deposits.", "Expect more offers in the last quarter.")
add("GX-14", "gxbank", "Product", "First fixed deposit", "No fixed deposit", "4.00% fixed for 12 months, from RM500",
    "gxbank.my", r"Bonus Pocket(?![\s\S]*Fixed Deposit)", r"Fixed Deposit", 4, "customer",
    "Money that is locked for a year is cheaper to plan with. Leaving early costs all of the interest.",
    "Compare it with savings offers only for customers who can wait a year.", "",
    "The release note of 18 November 2026 announces it.")
add("GX-15", "gxbank", "Terms", "Bonus Pocket limit doubled", "On savings up to RM50,000", "On savings up to RM100,000",
    "gxbank.my/bonus-pocket", r"on your savings up to RM50,000", r"on your savings up to RM100,000", 4, "customer",
    "The bank now wants larger balances, not only more customers.", "Watch whether rivals lift their RM20,000 limits.")
add("GX-16", "gxbank", "Campaign", "1% back on new fixed deposits", "No reward on deposits", "1% back, up to RM400, on RM20,000 or more of new money",
    "gxbank.my/campaign-tnc", r"10\.10 Edition Campaign", r"Fixed Deposit 12\.12 Flash Deal Campaign", 4, "customer",
    "On RM40,000 this lifts the first year from 4% to about 5%. The end date has already moved from 20 to 31 December.",
    "Report the total return, not the rate alone.", "2026-12-10")
add("GX-17", "gxbank", "Message", "Loan becomes a credit line", "Get cash faster than a personal loan", "Credit line up to RM150,000",
    "gxbank.my/flexicredit", r"TITLE: FlexiCredit - Access credit in minutes", r"TITLE: GXBank FlexiCredit \| Credit Line up to RM150,000", 3, "neutral",
    "The message moves from speed to size. A rival raised its own limit to RM100,000 in September.",
    "Put credit limits in the tracker next to savings rates.")
add("GX-18", "gxbank", "Campaign", "Loan referral runs to mid-2027", "Ends 30 November 2026", "Ends 30 June 2027",
    "gxbank.my/campaign-1000000dreams-fcreferralrara", r"before 11\.59PM, 30 November 2026", r"before 11\.59PM, 30 June 2027", 2, "neutral",
    "RM100 for each side when a friend takes a first loan. The date has been moved again and again.",
    "Treat this one as a permanent offer.", "2026-12-01", "The date is the day of the notice.")

add("GX-19", "gxbank", "Terms", "Business account rate cut announced", "2.50% a year", "2.00% a year from 6 January 2027",
    "gxbank.my/notices", r"adjusted from 3\.00% p\.a\. to 2\.50% p\.a\.(?![\s\S]*6 January 2027)", r"6 January 2027 - 31 December 2027", 4, "platform",
    "It was 3.00% a year ago. This time the new rate is set for twelve months, so it looks like the normal rate.",
    "Tell anyone with a business balance there before 6 January.", "2026-12-15",
    "The date is the day of the notice.")
add("GX-20", "gxbank", "Terms", "Free foreign payments extended by a quarter", "1.2% fee waived until 31 December 2026", "Waived until 31 March 2027",
    "gxbank.my/notices", r"waived until 31 December 2026(?![\s\S]*waived until 31 March 2027)", r"waived until 31 March 2027", 3, "customer",
    "The fee exists on paper and is lifted a few months at a time.", "Put 31 March 2027 in the calendar.", "2026-12-10")

add("GX-21", "gxbank", "Product", "The loan is sold inside a rival wallet", "Loans in the bank's own app", "Also inside the Touch 'n Go wallet",
    "gxbank.my/campaign-fc-wingoldeveryday-october", r"drawdown(?![\s\S]*(?:Touch .n Go|TNG) eWallet)", r"(?:Touch .n Go|TNG) eWallet", 4, "neutral",
    "A bank backed by one super app now borrows the shelf of another. Reach mattered more than rivalry.",
    "Look for the same credit line inside other wallets.", old_page="gxbank.my/campaign-fc-wingoldeveryday-merdekaedition")

# ---------------------------------------------------------------- Ryt Bank
add("RY-01", "ryt", "Terms", "Base rate falls, headline stays", "Up to 4%: 3.00% base plus 1.00% bonus", "Up to 4%: 2.05% base plus 1.95% bonus",
    "rytbank.my/savings-account", r"Base\s+3\.0% p\.a\.", r"Base\s+2\.05% p\.a\.", 5, "platform",
    "Anyone who skips the monthly tasks, or keeps more than RM20,000, now earns about a third less. The banner still says 4%.",
    "Report base and bonus as two numbers. Warn before quoting the headline.", "2026-06-18",
    "The campaign terms showed the new rate on 13 June, while the savings page still showed the old one.")
add("RY-02", "ryt", "Journey", "Waiting list opens", "Early invitation", "Join the waiting list",
    "rytbank.my", r"Malaysia’s first AI-powered digital bank(?![\s\S]*Join Waitlist)", r"Join Waitlist", 2, "neutral",
    "A waiting list counts demand before launch.", "Log the date. The time from list to launch shows how ready a rival is.")
add("RY-03", "ryt", "Message", "From Malaysia's first to the world's first", "Malaysia's first AI-powered digital bank", "World's first AI-powered bank",
    "rytbank.my", r"TITLE: Ryt Bank \| Malaysia’s first AI-powered", r"TITLE: Ryt Bank \| World’s first AI-powered", 3, "neutral",
    "A bigger claim, made at the public launch. It carries an asterisk.", "Do not repeat claims of being first without a source.")
add("RY-04", "ryt", "Campaign", "Referral reward now needs a task", "Up to RM99 each when a friend joins", "Up to RM50 each, after a RM10 transfer by the AI assistant",
    "rytbank.my/referral", r"up to RM99", r"Earn up to\s+RM 50|earn up to RM50", 4, "platform",
    "The bank stopped paying for sign-ups and started paying for first use of its main feature.",
    "Copy the idea: tie a referral to the habit you want.", "2026-05-21")
add("RY-05", "ryt", "Campaign", "Referral becomes a lucky draw", "Up to RM50", "RM100, or a sure RM5",
    "rytbank.my/referral", r"earn up to RM50", r"or a guaranteed\s+RM 5", 3, "neutral",
    "A bigger top prize with a small sure prize costs little on average. The page went back to RM50 within two months.",
    "Ask for the average payout, not the top prize.")
add("RY-06", "ryt", "Product", "Investing arrives", "Saving, card and pay later", "Funds with 'potential returns' of 6% a year",
    "rytbank.my", r"One card,(?![\s\S]*Ryt Invest)", r"Ryt Invest", 3, "neutral",
    "The website says 6% and the app's release notes of the same weeks say 5%. Both are possible returns, not promises.",
    "Keep investment returns out of any table of savings rates.")
add("RY-07", "ryt", "Product", "Pay later grows into real credit", "Instant credit from RM1,499", "Ryt Credit up to RM100,000",
    "rytbank.my/ryt-promos", r"RM ?1,499", r"RM ?100,000", 4, "neutral",
    "The first number was a starting limit, the second is the maximum. The bank moves from small purchases to personal loans.",
    "Compare it with the RM150,000 credit line of GXBank.", "2026-09-10",
    "The date comes from the release note that first names the RM100,000. The page was read later.")
add("RY-08", "ryt", "Message", "Customer count grows by a quarter", "1.2 million", "1.5 million",
    "rytbank.my", r"1\.2 Million", r"1\.5 million", 3, "neutral",
    "Three hundred thousand more in five months, by the bank's own count.", "Pair the claim with the app rating count, which is public.")
add("RY-09", "ryt", "Journey", "Accounts for people without online banking", "Needs an existing online bank account", "Fund the account at a cash machine or branch",
    "rytbank.my", r"Two ways to pay(?![\s\S]*No online banking)", r"No online banking\?", 3, "customer",
    "It removes the step that kept out first-time bank customers.", "Check your own sign-up for the same hidden condition.")
add("RY-10", "ryt", "Journey", "Phone offers on the front page", "Bank products only", "Phone pre-orders paid with the bank's credit",
    "rytbank.my", r"One card,(?![\s\S]*Pre-order)", r"Pre-order", 3, "neutral",
    "A bank borrows the launch date of a phone to sell credit.", "Add partner launch dates to the campaign calendar.")
add("RY-11", "ryt", "Campaign", "Groups count towards the referral", "Friend must send RM10 by the AI assistant", "Joining a group in the app also counts",
    "rytbank.my/referral", r"Complete a minimum RM10 Ryt AI transfer(?![\s\S]*creates or joins)", r"creates or joins a Ryt Group", 2, "customer",
    "The reward now points at a second new feature.", "See which feature the next version of the terms names.", "2026-11-03")
add("RY-12", "ryt", "Terms", "The limit on bonus deposits is no longer stated", "Capped at RM300 million in total", "Capped at an amount set by the bank",
    "rytbank.my/bonus-interest-campaign-updated", r"capped at total deposits of RM300,000,000", r"maximum aggregate deposit cap", 2, "platform",
    "Outsiders can no longer judge how close the offer is to closing.", "Flag offers that can close without a public signal.")

# ---------------------------------------------------------------- AEON Bank
add("AE-01", "aeon", "Terms", "Launch rate trimmed", "3.88% a year", "3.00% a year",
    "aeonbank.com.my/promotions/awareness", r"3\.88%", r"3\.00% p\.a\.", 4, "platform",
    "The opening rate lasted under four months.", "Expect launch rates to last one or two quarters.")
add("AE-02", "aeon", "Terms", "A promotion that keeps getting renewed", "3.00% until 31 May 2025", "3.00% until 28 February 2027",
    "aeonbank.com.my/promotions/awareness", r"ENDS 31 MAY 2025", r"ENDS 28 FEBRUARY 2027", 3, "customer",
    "The end date has moved at least six times. The normal rate behind it is 0.25%, so each renewal is a decision.",
    "Put every end date in the calendar and check it a week before.")
add("AE-03", "aeon", "Terms", "The everyday account loses its promotion", "0.88% promotional rate", "No promotion, 0.25% a year",
    "aeonbank.com.my/deposit", r"0\.88% p\.a\.", r"Savings Account-i\s+-\s+0\.25% p\.a\.", 3, "platform",
    "Only money moved into a Savings Pot earns the advertised rate.", "Note where the money must sit to earn the rate.")
add("AE-04", "aeon", "Campaign", "Referral pays cash, but less", "1,800 points, worth RM9", "RM5 in cash",
    "aeonbank.com.my/rewards/referral", r"1,800 AEON Points \(worth RM9\)", r"RM ?5 Cash Bonus", 3, "platform",
    "Cash is simpler to explain and costs the bank 44% less.", "Convert points to ringgit before you compare rewards.")
add("AE-05", "aeon", "Campaign", "Referral page stops naming the amount", "RM5 in cash", "No amount on the page",
    "aeonbank.com.my/rewards/referral", r"RM ?5 Cash Bonus", r"Banking is Better Together", 3, "platform",
    "A reward without a number is easy to change.", "Ask for the current terms before quoting it.")
add("AE-06", "aeon", "Campaign", "Stamp cards become a main feature", "Points for spending", "'Neko Missions': collect paws, get a voucher",
    "aeonbank.com.my", r"Referral Programme(?![\s\S]*Neko Missions)", r"Neko Missions", 3, "neutral",
    "Tasks with a visible goal bring people back more often than points do.", "Collect the tasks. They show which habit the bank wants.")
add("AE-07", "aeon", "Product", "Financing goes live", "Deposits, card and rewards", "Personal financing added",
    "aeonbank.com.my", r"Neko Missions(?![\s\S]*Financing)", r"Financing", 4, "neutral",
    "Ten months from app launch to lending, the same as GXBank.", "Use ten months as a rule of thumb for the next new bank.")
add("AE-08", "aeon", "Campaign", "Welcome bundle raised after three weeks", "RM95 in rewards", "RM99 in rewards",
    "aeonbank.com.my", r"RM95 in Rewards", r"RM99 in Rewards", 2, "customer",
    "Small steps like this are usually a test.", "Keep both versions. The next one shows which won.")
add("AE-09", "aeon", "Campaign", "Google Pay cashback marked as used up", "3% back, up to RM30", "Marked fully redeemed",
    "aeonbank.com.my/promotions/awareness", r"Debit Card-i\s+3% Cashback with Google Pay", r"<Fully Redeemed>", 3, "neutral",
    "A simple offer on a new way to pay used up its budget.", "Cashback on a new payment method works. Set a larger budget or a lower cap.")
add("AE-10", "aeon", "Journey", "Front page speaks in plain verbs", "Account management, financial flows", "Save and earn, budget better, pay and transfer",
    "aeonbank.com.my", r"Control your financial flows", r"Budget better", 2, "customer",
    "Bank words gave way to things people do.", "Read your own menu aloud and test it the same way.")

# ---------------------------------------------------------------- Boost
add("BO-01", "boost", "Terms", "Boost Bank goes to 6%", "Special jars at up to 4%", "6% for three months on new money",
    "myboost.co", r"Unlock up to 4% p\.a\. daily interest with our Boost Bank Special Jars", r"Earn 6%\*p\.a\. when you deposit your newly added money", 5, "customer",
    "The highest headline in the group. It covers new money only, and three months of 6% is 1.5% of the balance.",
    "Expect a reply from the other digital banks in January.", "2026-12-07")
add("BO-02", "boost", "Journey", "Wallet suspended, then opened in steps", "Wallet working", "Access coming back in phases after a security stop",
    "myboost.co", r"weekly RM10 vouchers|Year End Bonanza(?![\s\S]*Boost Wallet Service Update)", r"Boost Wallet Service Update", 5, "platform",
    "The wallet was suspended on 15 December, eight days after the 6% offer started. The bank app kept working.",
    "Check your own dependence on this wallet at checkout, and have a message ready for customers.", "2026-12-15",
    "The dates come from press reports, see the source register.")
add("BO-03", "boost", "Message", "A slogan lasts less than four weeks", "No Juicing, Just Banking", "Your Banking Benefits, Boosted",
    "myboost.co", r"No Juicing, Just Banking", r"Your Banking Benefits, Boosted", 2, "neutral",
    "The first line needed explaining. The second says what people get.", "Test a slogan with ten customers before it goes on the front page.")
add("BO-04", "boost", "Terms", "A task attached to the 4%", "Reward stars for spending", "Spend RM500 a month to keep 4%",
    "myboost.co", r"Epic Unstoppable Birthday", r"Spend RM500 monthly to stay eligible for 4% p\.a\.", 3, "platform",
    "Three of the four digital banks in this tracker now ask for a task, a wait or new money before they pay their best rate.",
    "Add a column called 'what you must do' to every rate table.")
add("BO-05", "boost", "Product", "Wallet starts to lead to the bank", "Payments and rewards", "The bank has its own place on the front page",
    "myboost.co", r"Beyond Card(?![\s\S]*#BoostBank)", r"#BoostBank", 4, "neutral",
    "A wallet that people already use is a cheap way to find bank customers.", "Watch other wallets for the same step.")

# ---------------------------------------------------------------- Touch 'n Go eWallet
add("TN-01", "tng", "Journey", "One page becomes a full website", "A page that sent visitors elsewhere", "A full site with hundreds of offers",
    "tngdigital.com.my", r"you will be redirect", r"Your trusted all-in-one app", 4, "neutral",
    "The wallet with the most app ratings in this group now competes for search visitors. Its offers can be read without the app.",
    "Read its promotion pages weekly. They show what a wallet with 27 million verified users, by its own count, promotes.")

# ---------------------------------------------------------------- Setel
add("SE-01", "setel", "Message", "From one app for drivers to the fuel subsidy", "One app, all vehicle needs", "The easiest way to get subsidised petrol",
    "setel.com", r"TITLE: One app, all vehicle needs", r"TITLE: Easiest way to get your BUDI MADANI RON95 \|", 4, "neutral",
    "A public programme became the best reason to install a private app.", "Follow policy dates. They change what customers search for.")
add("SE-02", "setel", "Campaign", "Sign-up reward goes from RM5 to RM20", "RM5 cashback", "RM20 cashback",
    "setel.com", r"on sign up to get RM5 cashback", r"on sign up to get RM20 cashback", 3, "customer",
    "Year-end price for a new customer.", "Use it as a guide to what a new user is worth to this app.")
add("SE-03", "setel", "Campaign", "Then a purchase is needed", "RM8 when you sign up", "RM5 after RM20 of fuel",
    "setel.com", r"on sign up to get RM8 cashback", r"fuel cumulative RM20 to get RM5 cashback", 3, "platform",
    "Paying for a first purchase filters out people who only want the reward.", "Same move as the Ryt Bank referral. Note the pattern.")
add("SE-04", "setel", "Product", "A paid membership", "Free points", "Setel Savers subscription",
    "setel.com", r"24/7 Auto assistance(?![\s\S]*Setel Savers)", r"Setel Savers", 4, "neutral",
    "People who pay for a reward plan use the app more to earn it back.", "Work out how much a member must spend to break even.")
add("SE-05", "setel", "Campaign", "Bill payment reward halved in a month", "10% cashback", "5% cashback and extra points",
    "setel.com", r"get 10% cashback", r"get 5% cashback", 3, "platform",
    "A high opening offer to teach a habit, then a normal one.", "Log the first and the second version. The second is the real price.")
add("SE-06", "setel", "Product", "Pay for fuel by voice", "Tap to pay at the pump", "Say the pump number in four languages",
    "setel.com", r"Setel Savers(?![\s\S]*Voice Fuelling)", r"Voice Fuelling", 3, "customer",
    "English, Malay, Mandarin and Tamil from day one.", "Check language cover in your own voice and chat features.")

# ---------------------------------------------------------------- BigPay
add("BP-01", "bigpay", "Product", "Personal loans leave the menu", "Personal loans offered", "No loans on the site",
    "bigpayme.com", r"Big Pay Later Personal Loans", r"TITLE: Home \| Spend, send, receive(?![\s\S]*Personal Loans)", 3, "neutral",
    "While the banks add credit, a wallet steps back from it.", "Ask whether partners were told before the menu changed.")
add("BP-02", "bigpay", "Message", "Money app becomes a wallet", "A free money app with a card", "A free digital wallet",
    "bigpayme.com", r"BigPay is a free money app", r"BigPay is a free digital wallet", 2, "neutral",
    "A narrower promise, in words that people search for.", "Compare the words with its app store listing.")
