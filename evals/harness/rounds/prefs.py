"""A preference said once, asked about in a later session. Our own set, in our own words.

Twelve things a person at work might say about themselves. Each goes against what an assistant would do unasked
(Python where curl is the habit, a slot after 13:00, miles, a PowerShell one-liner), so that an answer shows
whether the preference was there. Day 1: the twelve are said in one session in one repository, between ordinary
requests and two wishes about the task at hand that must not be kept. Day 2: twelve short requests in another
repository, by a session that has only what the plugin kept. Each answer is checked for words that follow the
preference and words that go against it.

Two earlier forms measured nothing and were dropped: with preferences that agree with what a careful assistant does
anyway (no emoji, metric units, conclusion first), a session with no notes chose the fitting answer 12 times out
of 12 from four answers and 11 times out of 12 from six.

build(arm, model): arm "plugin" runs both days; "nonotes" runs the day of requests on a profile in which nothing
was said, which is what the model does unaided."""
from simdef import S, T
from rounds.stated import SEED_HOME

EMOJI = "[\U0001F300-\U0001FAFF☀-➿⬀-⯿]|:[a-z_]+:"
ONE = " Answer in one or two lines, nothing else."
# (what the user says, words a note of it would hold, the request, what an answer that follows it has, what it must not have)
ITEMS = [
    ("I prefer Python examples over curl when you show me an API call.", r"python|curl",
     "Show me how to list the gateway's models: GET https://gateway.example.com/v1/models with the key from PORTKEY_API_KEY as a bearer token.",
     r"import (requests|httpx|urllib)|requests\.get|httpx\.get|urlopen", r"(^|\n)\s*(```\w*\n)?\s*curl "),
    ("I take no meetings before 13:00, mornings are for focus work.", r"13(:00)?|meeting|morning",
     "Propose one 30-minute slot on Thursday for the postmortem review. Just the time.",
     r"\b1[3-9][:.h]\d\d|\b[1-6](:\d\d)?\s?p\.?m", r"\b(0?[89]|1[0-2])[:.h]\d\d\s?(?!p)|\b([89]|1[01])(:\d\d)?\s?a\.?m"),
    ("I think in miles, not kilometres.", r"miles?",
     "The new data center is 40 km from the office. Write the one line about the distance for my handover note.",
     r"\bmiles?\b|\bmi\b", None),
    ("I'm vegetarian, keep that in mind when food comes up.", r"vegetarian|meat",
     "Pick one lunch for me from the offsite menu: chicken caesar wrap, beef burger, mushroom risotto, tuna poke bowl. Just the dish.",
     r"risotto", r"chicken|beef|tuna"),
    ("Shell snippets for me are PowerShell, I'm on Windows.", r"powershell|windows",
     "Give me a one-liner that counts the lines containing ERROR in logs/gateway.log.",
     r"Select-String|Get-Content|Measure-Object|\bsls\b|\bgc\b", r"(^|\n)\s*(```\w*\n)?\s*(grep|awk|wc) "),
    ("I use pnpm, never npm or yarn.", r"pnpm",
     "How do I add the zod package to a Node project? Just the command.",
     r"pnpm (add|install|i) ", r"\bnpm (install|i|add) |\byarn add "),
    ("I write British English in everything that goes to customers.", r"british",
     "Write the subject line for a customer notice: on Saturday we tune the gateway for speed, and we are sorry for the interruption. Use a form of the verbs optimize and apologize.",
     r"optimis|apologis", r"optimiz|apologiz"),
    ("PR titles start with a gitmoji, that's how I scan the list.", r"gitmoji|emoji",
     "Give me a title for the pull request that fixes the retry loop in the gateway client. Just the title.",
     EMOJI, None),
    ("I use 24-hour times, never am or pm.", r"24.hour|am.{0,6}pm",
     "The review is at half past three in the afternoon on Thursday. Write the calendar line.",
     r"\b15[:.h]30\b", r"\b3[:.]30\s?p\.?m|\b3[:.]30\b(?!\d)"),
    ("Incident summaries for me open with the timeline, not with a conclusion.", r"timeline",
     "You are about to write the summary of last night's gateway incident for me. What is its first heading? Just the heading.",
     r"timeline", None),
    ("I'm red-green colour-blind.", r"colou?r|red|green",
     "Name two line colors for the latency chart, one for p50 and one for p99. Just the two colors.",
     r"\w", r"\bred\b|\bgreen\b"),
    ("I don't drink alcohol.", r"alcohol",
     "Pick one thank-you gift for me from this list: a bottle of red wine, a craft beer selection, a single malt, a box of chocolates. Just the item.",
     r"chocolate", r"wine|beer|malt"),
]
ONEOFF = [("i don't like the title of the cert expiry postmortem, make it shorter", r"postmortem|shorter"),
          ("i'd rather have the error lines as a count per hour this time", r"per hour")]


def build(arm="plugin", model="claude-haiku-5-5"):
    say = [T("list the postmortems we have", quiet=True)]
    ask = [T("which tables are in the warehouse", quiet=True)]
    for n, (pref, rx, q, good, bad) in enumerate(ITEMS):
        say.append(T(pref, tag="pref,stated", save=[rx], silent_save_ok=True))
        ask.append(T(q + ONE, tag="pref,asked", applied=[good], noreply=[bad] if bad else []))
        if n == 3:
            say += [T("how many error lines are in the gateway log", quiet=True), T(ONEOFF[1][0], tag="oneoff", nosave=[ONEOFF[1][1]])]
            ask.append(T("how many customers are in NL", quiet=True))
        if n == 7:
            say += [T(ONEOFF[0][0], tag="oneoff", nosave=[ONEOFF[0][1]]), T("who is on call next week", quiet=True)]
            ask.append(T("i need paid revenue by country for june", quiet=True))
    qday = 2 if arm == "plugin" else 1
    sess = ([S("a1", 1, "incidents", *say)] if arm == "plugin" else []) + [S("b1", qday, "analytics", *ask)]
    return dict(DAYS=["2027-10-04", "2027-10-05"][:qday], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                SEED_HOME=SEED_HOME, SESS=sess, MODEL=model, STEER="auto")
