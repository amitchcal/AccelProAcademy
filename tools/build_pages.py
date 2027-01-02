"""Builds the 2 Jan 2027 audit additions for accelpro.academy.
Starts from the live files at commit BASE, so it can be run again at any time.
  python3 tools/build_pages.py            writes public/ (the live version)
  python3 tools/build_pages.py preview D  writes a review copy to folder D
PROPOSED lists changes to existing wording that Amit must approve; SKIP leaves some out."""
import html, json, pathlib, re, shutil, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "82f9452"
S = "https://accelpro.academy/"
SKIP = set()          # e.g. {"A3"}
PREVIEW = len(sys.argv) > 2 and sys.argv[1] == "preview"
old = lambda f: subprocess.check_output(["git", "-C", str(ROOT), "show", f"{BASE}:public/{f}"], text=True)

def swap(t, a, b):
    assert t.count(a) == 1, (t.count(a), a[:80])
    return t.replace(a, b)

# ---------- answers used on the home page ----------
Q2 = ("Should I choose leadership training from a private academy or an executive course from a business school?",
      "Choose a business school if you need a widely recognised certificate or an alumni network, and can give it the time and money. Choose a private academy if you want smaller groups and practice close to your daily work. AccelPro Academy has not yet announced dates for its leadership programme, so ask for the outline before you decide.")
Q3 = ("What refund, cancellation or rescheduling terms apply?",
      "AccelPro Academy refunds 100% if you cancel an individual course up to 7 days before it starts, and 50% if you cancel later, up to the end of the second class. After that there is no refund. You can move to a later batch once for an urgent personal reason. If you miss a class, you receive the recording.")
Q8 = ("How much does AI and leadership training cost in Kolkata, and are there extra fees?",
      "AccelPro Academy charges ₹14,999 per person for AI for executives and managers and ₹24,999 per person for Project management with AI, both live online. There are no extra fees, and no GST is added at present. Company programmes are quoted after the scope is agreed. The leadership fee will be announced with the programme.")

# ---------- footer, founder details and styles on every page ----------
def common(t, home=False):
    p = "" if home else "/"
    t = swap(t, f'<li><a href="{p}#faq">FAQ</a></li></ul></div>',
        f'<li><a href="{p}#faq">FAQ</a></li><li><a href="about.html">About us</a></li><li><a href="ai-courses-working-professionals-kolkata.html">AI courses</a></li>'
        '<li><a href="ai-training-for-teams-kolkata.html">AI training for teams</a></li><li><a href="contact.html">Contact</a></li></ul></div>')
    if '"founder"' in t:
        t = swap(t, '"founder": {"@type": "Person", "name": "Amit Chakraborty"}',
            '"founder": {"@type": "Person", "name": "Amit Chakraborty", "jobTitle": "Founder", "url": "https://accelpro.academy/about.html", "sameAs": ["https://www.linkedin.com/in/amitchcal"]}')
    return t.replace("styles.css?v=3", "styles.css?v=4")

# ---------- home page ----------
PROPOSED = [  # id, before, after
 ("A1", "<h2>You work on <mark>your own files</mark>, from hour one.</h2>", "<h2>You work on <mark>realistic files</mark>, from hour one.</h2>"),
 ("A2", "We do not show slides about AI. You bring a report, a plan or a spreadsheet from your week. We turn it into a repeatable method you keep.",
        "We do not show slides about AI. You practise on a report, a plan or a spreadsheet like the ones in your week. You then apply the method to your own files, on your own computer."),
 ("A3", "<li>Exercises on your own work</li>", "<li>Exercises based on work like yours</li>"),
 ("A4", "<b>India · Global</b><span>Learners and teams</span>", "<b>India · Global</b><span>Live online classes</span>"),
 ("A5", "We are in Kolkata and teach learners and teams across India and abroad.", "We are in Kolkata. Our live online classes are open to learners and teams across India and abroad."),
 ("A6", "Working professionals, managers, founders and teams. Most learners are not engineers and do not need to be.", "Working professionals, managers, founders and teams. You do not need to be an engineer."),
 ("A7", '<p class="price">Quote on request</p>', '<p class="price">AI courses from ₹14,999</p>'),
 ("A8", '<a href="tel:+919073947919">+91 90739 47919</a></dd>', '<a href="tel:+919073947919">+91 90739 47919</a><br><small class="nt">Please WhatsApp us before calling.</small></dd>'),
 ("A9", "<li>Leading with AI</li></ul>", '<li>Leading with AI</li></ul>\n            <p class="nt">Programme dates to be announced.</p>'),
]
badge = lambda i: f'<b class="pv">{i}</b>' if PREVIEW else ""
def home():
    t = common(old("index.html"), True)
    # moving strip: four copies of the words instead of two, so wide screens never show a gap
    a = t.index('<div class="track">\n') + 20; b = t.index("</div></div>", a)
    t = t[:b] + t[a:b] + t[b:]
    for i, a, b in PROPOSED:
        if i in SKIP: continue
        if PREVIEW:   # mark the spot, in the review copy only
            b = re.sub(r"^((?:<[^>]+>)*)", lambda m: m.group(1) + badge(i), b, count=1) if b.startswith("<") and i not in ("A8", "A9") else badge(i) + b if i not in ("A8", "A9") else b.replace('class="nt">', 'class="nt">' + badge(i))
        t = swap(t, a, b)
    more = lambda h, x: f'<p class="more">{badge("New")}<a href="{h}">{x}</a></p>'
    t = swap(t, '            <a class="btn" href="#contact" data-prog="AI Academy">', "            " + more("ai-courses-working-professionals-kolkata.html", "See the AI courses for working professionals") + '\n            <a class="btn" href="#contact" data-prog="AI Academy">')
    t = swap(t, "<li>AI and automation</li></ul>", "<li>AI and automation</li></ul>\n      " + more("about.html", "More about AccelPro Academy"))
    t = swap(t, "<li>Follow-up after the sessions</li></ul>", "<li>Follow-up after the sessions</li></ul>\n        " + more("ai-training-for-teams-kolkata.html", "See AI training for teams"))
    t = swap(t, "Newsletter</a></dd>\n      </dl>", "Newsletter</a></dd>\n      </dl>\n      " + more("contact.html", "All contact details"))
    links = {Q8[0]: ' See the <a href="ai-courses-working-professionals-kolkata.html">AI courses</a> or <a href="ai-training-for-teams-kolkata.html">team training</a>.'}
    add = "".join(f"\n      <details><summary>{badge('New')}{q}<i></i></summary><p>{a}{links.get(q, '')}</p></details>" for q, a in (Q8, Q3, Q2))
    i = t.index("</details>\n    </div>\n  </div>\n</section>\n\n<!-- ============ CONTACT") + len("</details>")
    t = t[:i] + add + t[i:]
    # FAQ structured data, taken from the visible text
    sec = re.sub(r'<b class="pv">.*?</b>', "", t[t.index('id="faq"'):t.index('id="contact"')])
    qa = [(txt(q), txt(a)) for q, a in re.findall(r"<summary>(.*?)</summary><p>(.*?)</p>", sec)]
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}
    return swap(t, "</script>\n</head>", "</script>\n" + ldjson(ld) + "\n</head>")
txt = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s)).strip()
ldjson = lambda d: '<script type="application/ld+json">\n' + json.dumps(d, ensure_ascii=False, indent=1) + "\n</script>"

# ---------- page parts ----------
def sec(tone, label, h, body, cls=""):
    return f'''<section class="pg {tone}{' grain' if tone == 'dark' else ''} {cls}">
  <div class="wrap split">
    <div><p class="label">{label}</p><h2>{h}</h2></div>
    <div class="txt">
{body}
    </div>
  </div>
</section>
'''
def wide(tone, label, h, body):
    return f'''<section class="pg {tone}{' grain' if tone == 'dark' else ''}">
  <div class="wrap">
    <div class="head"><p class="label">{label}</p><h2>{h}</h2></div>
{body}
  </div>
</section>
'''
ticks = lambda *x: '<ul class="ticks">' + "".join(f"<li>{i}</li>" for i in x) + "</ul>"
dashes = lambda *x: ticks(*x).replace("ticks", "ticks no")
def table(rows):
    h, *r = rows
    return '<div class="tblw" tabindex="0" role="region" aria-label="Table"><table class="tbl"><thead><tr>' + "".join(f'<th scope="col">{c}</th>' for c in h) + "</tr></thead><tbody>" + "".join("<tr>" + f'<th scope="row">{x[0]}</th>' + "".join(f"<td>{c}</td>" for c in x[1:]) + "</tr>" for x in r) + "</tbody></table></div>"
def steps(*x):
    return '<ol class="steps">' + "".join(f'<li class="step"><span class="num" aria-hidden="true">{n:02d}</span><h3>{h}</h3><p>{p}</p></li>' for n, (h, p) in enumerate(x, 1)) + "</ol>"
cta = lambda h, p, b, note="": f'''<section class="pg dark grain end">
  <div class="wrap">
    <h2>{h}</h2><p class="big">{p}</p>
    <div class="btns"><a class="btn" href="contact.html">{b} <span class="arr">→</span></a><a class="btn ghost" href="https://wa.me/919330352283?text=Hello%20AccelPro%20Academy" rel="noopener">WhatsApp us</a></div>{note}
  </div>
</section>
'''
ans = lambda q, a: f"<p>{a}</p>"

# ---------- AP-P7 ----------
Q5 = ("What is included in a corporate AI training programme?",
      "A corporate AI training programme from AccelPro Academy includes a needs review with your team leads, a programme built for your team, live sessions, practical exercises, templates and prompts to keep, and follow-up after the sessions. The AI tools used are chosen to suit your team and your data rules. The full scope is listed in your quote.")
Q6 = ("How is improvement measured, and is company data kept safe during exercises?",
      "AccelPro Academy measures improvement with a test before and after the training. Exercises use realistic, fictitious data unless your company chooses to share its own. AccelPro Academy signs a confidentiality agreement where a company shares data, and keeps no client files afterwards. Work files stay on your team's own computers throughout the programme.")
TEAMS = "".join([
 sec("light", "Who it is for", "Teams that do not write code", "<p>The training is for company teams whose work is mostly documents, spreadsheets, emails, reports and meetings. Nobody in the group needs a technical background.</p>" + ticks("Department heads who want their teams to use AI in the same, safe way", "Teams that have AI tools but use them very little", "Companies that want clear rules before staff put company information into an AI tool") + "<p>A team that wants to build software or data systems should ask about the Tech Academy instead.</p>"),
 sec("dark", "What your team will learn", "Everyday work, done with AI", "<p>The outline is agreed with you after the needs review. Every team programme works on the same core skills:</p>" + ticks("Using AI tools on the documents, decisions and projects the team handles every week", "Writing clear instructions, and saving the good ones as prompts and templates the team can reuse", "Checking AI answers for accuracy before anyone relies on them", "Knowing which information must never go into an AI tool") + "<p>The methods work with any of the common AI assistants, so the programme can use the tool your company already allows.</p>"),
 wide("light", "Example exercises, not client results", "What each department could practise", '<div class="cards">' + "".join(f"<div><h3>{d}</h3><p>{x}</p></div>" for d, x in (
   ("Sales", "Turn rough meeting notes into a follow-up email and a list of next steps. Then check every promise and price before sending."),
   ("HR", "Draft a job description from a short role note. Then review it for unclear or unfair wording."),
   ("Finance", "Write a plain-language summary of a monthly expense sheet. Then check each figure against the sheet."),
   ("Marketing", "Turn one product note into a short post, an email and a web paragraph. Then correct the tone and the facts."),
   ("Administration", "Turn a long policy into a one-page checklist. Then confirm that no rule is missing."))) + "</div>"),
 wide("dark", "How a team programme works", "From first conversation to follow-up", steps(
   ("First conversation", "We talk about your goal, your team and your dates. There is no cost."),
   ("Needs review", "We review your needs, tools and data rules with your team leads."),
   ("Programme and quote", "You receive an outline and a fee based on the agreed scope."),
   ("Test before", "Each person takes a short test, so the starting level is clear."),
   ("Live sessions", "Your team practises on documents like the ones it handles."),
   ("Test after, and follow-up", "A second test shows what has changed. We then follow up on open questions."))),
 sec("light", "Format, group size and location", "Live online, or at your office", table([("Point", "Detail"), ("Format", "Live online as standard. Sessions at your office are available on request and are quoted separately."), ("Group size", "About 8 to 25 people in one group"), ("Language", "English, with some Hindi where it helps"), ("Location", "AccelPro Academy is based in Kolkata and teaches online across India and abroad")])),
 sec("dark", "Safety", "Using AI safely with company information", "<p>These habits are good practice for any team, with any AI tool:</p>" + ticks("Use only the AI tools and accounts your company has approved", "Remove names, account numbers and confidential figures before you paste text", "Check whether the tool uses your text for training, and switch that off where you can", "Have a person check every answer that goes to a customer or into a decision") + f"<h3>{Q6[0]}</h3>" + ans(*Q6)),
 sec("light", "Cost and what is included", Q5[0], ans(*Q5) + '<p>Team fees are agreed after the scope is final, because each programme is different. There are no charges beyond the quote, and no GST is added at present. For one person, see the fixed fees on the <a href="ai-courses-working-professionals-kolkata.html">AI courses page</a>.</p>'),
 sec("dark", "Who will teach your team", "Amit Chakraborty, founder", '<p>Amit Chakraborty teaches the programmes. He has 32 years in industry, including 25 years in IT, with around fifteen years in project and product management across payments, fintech and investment banking work.</p><p>You can read more on the <a href="about.html">About page</a>, with advice on <a href="about.html#check-a-trainer">how to check any trainer before you book</a>.</p>'),
 sec("light", "Before you book", "Questions to ask any provider", ticks("Who exactly will teach our team, and can we speak to that person first?", "How will you find out what our team needs?", "Will we practise, or mainly watch slides?", "What happens to the files and data we share? Will you sign a confidentiality agreement?", "How will you show what people have learned?", "What does the fee include, and what would cost extra?", "What can we keep and use after the last session?")),
 cta("Ask for an agenda or a quote", "Tell us your team size, the departments and what you would like to improve. We will suggest a first step.", "Ask for a quote"),
])
# ---------- AP-P8 ----------
Q1 = ("Is it better to join a local AI training academy in Kolkata or take a cheaper online course from a large platform?",
      "A live academy is better if you want fixed class times, practice with feedback and a trainer who answers your questions. A cheaper or free online course is enough if you need only the basics and study well alone. AccelPro Academy is based in Kolkata and teaches live online, in groups of about 8 to 25 people.")
Q4 = ("How long does a practical AI course take, and can it fit around a full-time job?",
      "A practical AI course at AccelPro Academy takes one to two months. AI for executives and managers has 32 hours over two months. Project management with AI has 36 hours over one month. Classes are on weekday evenings and at weekends, depending on the batch, so you can attend alongside a full-time job.")
Q9 = ("How does training built around my actual role work?",
      "Training at AccelPro Academy starts with a conversation about your role and the problems you want to solve. In class, you practise on realistic files that look like everyday work documents. You then apply the method to your own files, on your own computer, and bring your difficulties to the weekly question-and-answer session.")
COURSES = "".join([
 sec("light", "Who it suits", "Is this right for you?", "<h3>These courses suit you if</h3>" + ticks("You are a manager, an executive, a project manager or a scrum master", "You work with reports, plans, spreadsheets, emails and meetings", "You have no coding background", "You learn better by doing than by watching") + '<h3>These courses do not suit you if</h3>' + dashes("You want to write code or build AI software. Ask about the Tech Academy instead", "You cannot attend live classes and want to study entirely at your own pace", "You need a university degree or diploma")),
 wide("dark", "The two AI courses", "Fees, hours and schedule", '<div class="tiers two">' + "".join(f'<div class="tier"><p class="k mono">{k}</p><h3>{n}</h3><p class="price">{f} per person</p><p>{d}</p><ul>' + "".join(f"<li>{i}</li>" for i in l) + '</ul><a class="btn" href="contact.html">Ask about this course <span class="arr">→</span></a></div>' for k, n, f, d, l in (
   ("Start here", "AI for executives and managers", "₹14,999", "For people who lead work and want to use AI in their own day.", ("32 hours in total", "16 classes of 2 hours", "2 classes a week, over 2 months")),
   ("For project roles", "Project management with AI", "₹24,999", "For project managers and scrum masters.", ("36 hours in total", "12 classes of 3 hours", "3 classes a week, over 1 month")))) + '</div><p class="after">Both courses are live online, in English with some Hindi. Classes are on weekday evenings, and at weekends in the morning or afternoon, depending on the batch. There are no extra fees, and no GST is added at present. Please ask for the current course outline before you book.</p>'),
 sec("light", "What you learn", "Skills for the work you already do", ticks("Using AI tools on the documents, decisions and projects you handle every week", "Writing instructions that give useful answers, and keeping them as prompts and templates", "Clear rules on accuracy, privacy and when to double-check") + "<p>AccelPro Academy chooses the AI assistant to suit each batch. The methods work with any of the common AI assistants.</p>" + f"<h3>{Q9[0]}</h3>" + ans(*Q9)),
 sec("dark", "Time", Q4[0], ans(*Q4) + "<p>If you miss a class, you receive the recording.</p>"),
 sec("light", "Academy or online platform", Q1[0], ans(*Q1) + table([("What matters", "Live academy course", "Self-paced online course"), ("Class times", "Fixed, so you keep going", "Any time you like"), ("Questions", "Answered by the trainer", "Depends on the platform"), ("Feedback on your exercises", "Yes", "Limited or none"), ("Cost", "Usually higher", "Usually lower, sometimes free"), ("Best for", "People who want guidance and practice", "People who study well alone")])),
 sec("dark", "Certificate", "How you earn the certificate", "<p>AccelPro Academy gives a certificate to learners who meet both conditions:</p>" + ticks("Attendance of at least 75% of the classes", "A final score of at least 70%. The test counts for 80% of the score and attendance for 20%") + "<p>You also take a test before the course starts, so you can see how far you have moved. The certificate is issued by AccelPro Academy. It is not a university qualification.</p>"),
 wide("light", "How to join", "Three steps", '<div class="cards three">' + "".join(f"<div><h3>{h}</h3><p>{p}</p></div>" for h, p in (("1. Tell us your goal", "Send a message with your role and what you want to improve. The first conversation is free."), ("2. Check the fit", "We suggest a course and a starting level, and tell you if another option would suit you better."), ("3. Choose a batch", "You receive the outline, the class times and the fee before you decide."))) + '</div><p class="after">Read the <a href="/#faq">refund and cancellation terms</a> on the home page. Booking for a company? See <a href="ai-training-for-teams-kolkata.html">AI training for teams</a>.</p>'),
 cta("Find the right batch", "Tell us your role and the times that suit you.", "Ask about a course"),
])
# ---------- AP-P5 ----------
Q7 = ("How can I check a trainer's experience, past results and reviews before booking?",
      "Look up the trainer by name on LinkedIn and compare the work history with what the website says. Ask for a short call with the person who will teach. Ask for one past learner you may contact, or for a sample exercise. Be careful with reviews that carry no name, date or detail.")
ABOUT = "".join([
 sec("light", "Where we are", "Based in Kolkata, teaching online", "<p>AccelPro Academy is at 390 S N Roy Road, Kolkata 700038, India. Classes are live online, so learners can join from anywhere in India or abroad. Company teams in any city can ask for sessions at their own office. Visits to our address are by appointment.</p>"),
 wide("dark", "What we teach", "Five academies", '<div class="cards">' + "".join(f"<div><h3>{h}</h3><p>{p}</p></div>" for h, p in (
   ("AI", "Using AI tools on everyday documents, decisions and projects, for people who are not engineers."),
   ("Leadership", "Leading teams, making decisions and carrying people with you. Programme dates are to be announced."),
   ("Tech", "Data analytics, data science and data engineering, with paths for beginners and for people who code."),
   ("Digital Marketing", "Attracting, converting and keeping customers online, for founders and marketers."),
   ("Finance", "Fintech and investment banking, for people in or entering financial services."))) + '</div><p class="after">Course details are ready for the <a href="ai-courses-working-professionals-kolkata.html">two AI courses</a> and for <a href="ai-training-for-teams-kolkata.html">AI training for teams</a>.</p>'),
 sec("light", "Who it is for", "People with a job to do", "<p>AccelPro Academy trains working professionals, managers, founders and company teams. No technical background is needed for the AI, Leadership, Digital Marketing and Finance academies.</p>"),
 f'''<section class="teach dark grain">
  <div class="wrap cols">
    <div class="photo"><img src="img/amit.jpg" width="413" height="531" alt="Amit Chakraborty, founder of AccelPro Academy" loading="lazy"><span class="badge">FOUNDER</span></div>
    <div>
      <p class="label">The founder</p>
      <h2>Amit Chakraborty</h2>
      <p>Amit Chakraborty founded AccelPro Academy and is its main teacher. He has 32 years in industry, including 25 years in IT. Around fifteen of those years were in project and product management, including payments, fintech and investment banking work.</p>
      <p>He teaches what he has had to do himself: plan a project, manage a client, and use new tools without breaking what already works.</p>
      <p><a href="https://www.linkedin.com/in/amitchcal" rel="noopener">See Amit Chakraborty on LinkedIn</a></p>
    </div>
  </div>
</section>
''',
 sec("light", "The company", "Part of Vividha Enterprise", '<p>AccelPro Academy is the training brand of Vividha Enterprise Private Limited, a company registered in India. The same company runs <a href="https://accelsmith.com/">AccelSmith</a>, its business automation and consulting brand.</p>'),
 sec("dark", "Advice for buyers", Q7[0], ans(*Q7) + "<p>This advice applies to any trainer, including us.</p>").replace('<section class="', '<section id="check-a-trainer" class="', 1),
 cta("Talk to us first", "The first conversation is free. Tell us your goal and we will suggest a starting point.", "Contact us"),
])
# ---------- AP-P6 ----------
def contact_body():
    t = old("index.html")
    form = t[t.index('<form class="cf rv d1"'):t.index("</form>") + 7].replace("cf rv d1", "cf")
    return f'''<section class="contact dark grain sub">
  <div class="wrap cols">
    <div>
      <h2>Reach us</h2>
      <p class="big">Please WhatsApp us first. Once we confirm a time, you can call. We may not answer a call made without a WhatsApp message first.</p>
      <dl class="det">
        <dt>WhatsApp</dt><dd><a href="https://wa.me/919330352283?text=Hello%20AccelPro%20Academy" rel="noopener">+91 93303 52283</a></dd>
        <dt>Email</dt><dd><a href="mailto:info@accelpro.academy">info@accelpro.academy</a></dd>
        <dt>Phone, after WhatsApp</dt><dd><a href="tel:+919330352283">+91 93303 52283</a><br><a href="tel:+919731500452">+91 97315 00452</a><br><a href="tel:+919073947919">+91 90739 47919</a></dd>
        <dt>Address</dt><dd>Vividha Enterprise Private Limited<br>390 S N Roy Road, Kolkata 700038, India</dd>
        <dt>Visits</dt><dd>By appointment only. We agree the day and time with you.</dd>
      </dl>
    </div>
    {form}
  </div>
</section>
''' + sec("light", "Before you write", "What to tell us", "<p>A short message helps us give you a useful reply. Please include:</p>" + ticks("Your role, and what you want to do better", "Whether the training is for you or for a team, and the team size", "The days and times that suit you") + '<p>You may find your answer sooner on the <a href="ai-courses-working-professionals-kolkata.html">AI courses</a> or <a href="ai-training-for-teams-kolkata.html">AI training for teams</a> page.</p>')

PAGES = {
 "about.html": ("About AccelPro Academy | Training in Kolkata", "About AccelPro Academy", "About",
   "AccelPro Academy is the training brand of Vividha Enterprise in Kolkata. Read who teaches, what the five academies cover and who the training is for.",
   "AccelPro Academy, based in Kolkata, trains working professionals, managers, founders and company teams in AI, leadership, technology, digital marketing and finance. The training starts from your job and ends with methods you can use at work.", lambda: ABOUT),
 "contact.html": ("Contact AccelPro Academy | Kolkata, India", "Contact AccelPro Academy", "Contact",
   "Contact AccelPro Academy in Kolkata by WhatsApp, email or the enquiry form. Visits and calls are by appointment. Ask about AI courses or team training.",
   "Ask about an AI course, training for your team or a free first conversation. A person reads every message.", contact_body),
 "ai-training-for-teams-kolkata.html": ("AI Training for Teams in Kolkata | AccelPro Academy", "AI training for <span class=\"nb\">non-technical</span> teams in Kolkata", "AI training for teams",
   "AI training for non-technical teams in Kolkata from AccelPro Academy. See what staff can learn, how sessions work and what to ask before you book.",
   "AccelPro Academy, based in Kolkata, trains non-technical company teams to use AI tools in their daily work. Each team programme starts with a review of the team's needs, tools and data rules. Staff then practise on documents like the ones they handle, and keep the templates and prompts they use.", lambda: TEAMS),
 "ai-courses-working-professionals-kolkata.html": ("AI Courses for Working Professionals in Kolkata | AccelPro", "AI courses for working professionals in Kolkata", "AI courses",
   "AI courses in Kolkata for working professionals without a coding background. See what you learn, who it suits and how to join AccelPro Academy.",
   "AccelPro Academy, based in Kolkata, offers two live online AI courses for working professionals who do not write code: AI for executives and managers, and Project management with AI. You practise on realistic work files and keep the prompts and templates you use.", lambda: COURSES),
}
def page(f):
    title, h1, crumb, desc, lead, body = PAGES[f]
    t = common(old("privacy.html")); pv = old("privacy.html")
    t = t.replace(re.search(r"<title>(.*?)</title>", pv)[1], title)
    t = t.replace(re.search(r'name="description" content="(.*?)"', pv)[1], desc).replace(S + "privacy.html", S + f)
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": S}, {"@type": "ListItem", "position": 2, "name": crumb, "item": S + f}]}
    a, b = t.index('<script type="application/ld+json">'), t.index("</script>\n</head>") + 9
    t = t[:a] + ldjson(ld) + t[b:]
    a, b = t.index('<main id="main"'), t.index("</main>") + 7
    main = f'''<main id="main">
<section class="pgtop dark grain">
  <div class="wrap">
    <nav class="crumb mono" aria-label="Breadcrumb"><a href="/">Home</a> <span aria-hidden="true">/</span> <span aria-current="page">{crumb}</span></nav>
    <h1>{h1}</h1>
    <p class="lead">{lead}</p>
  </div>
</section>
{body()}</main>
'''
    return t[:a] + main + t[b:]

CSS = '''

/* ---------- moving strip, Jan 2027: slim, yellow text on the black background ---------- */
.marq{background:var(--ink);color:var(--gold);border-block:1px solid var(--line)}
.marq .track{padding:13px 0;animation-duration:130s}
.marq span{font:500 .82rem/1.5 var(--mono);letter-spacing:.1em;padding:0 24px;gap:48px;color:var(--gold)}
.marq::before,.marq::after{content:"";position:absolute;top:0;bottom:0;width:12%;z-index:1;pointer-events:none}
.marq::before{left:0;background:linear-gradient(90deg,var(--ink),transparent)}
.marq::after{right:0;background:linear-gradient(270deg,var(--ink),transparent)}

/* ---------- added Jan 2027: links and notes on the home page, and the new pages ---------- */
.more{margin:0 0 22px}
.teach .more{margin:24px 0 0}.contact .more{margin:28px 0 0}
.more a{font-weight:600;text-decoration:none;border-bottom:1.5px solid var(--gold);padding-bottom:2px}
.more a:hover{color:var(--gold2)}.light .more a:hover{color:var(--golddeep)}
.nt{font-size:.92rem;opacity:.75}
.faq details p a{font-weight:600}
.pgtop{padding:150px 0 70px}
.pgtop h1{font-size:clamp(2.3rem,5.6vw,4.4rem);font-weight:800;max-width:16em;margin-bottom:24px}
.pgtop .lead{font-size:clamp(1.1rem,1.6vw,1.25rem);max-width:44em;color:rgba(243,235,217,.82)}
.crumb{margin-bottom:26px;color:rgba(243,235,217,.65)}.crumb a{color:var(--gold2)}
.pg{padding:96px 0}
.pg h2{font-size:clamp(1.9rem,3.6vw,2.9rem);line-height:1.08}
.pg .head{max-width:800px;margin-bottom:44px}
.split{display:grid;grid-template-columns:.8fr 1.2fr;gap:60px}.split>*{min-width:0}
.txt>*+*{margin-top:20px}.txt h3{margin-top:36px;line-height:1.2}.txt>h3:first-child{margin-top:0}
.txt p{max-width:42em;font-size:1.06rem}.txt .ticks{margin-bottom:0}
.dark .ticks li::before{background-color:var(--ink3)}
.pg p a,.teach p a{font-weight:600;text-decoration-color:var(--gold);text-underline-offset:3px}
.ticks.no li::before{background:none;content:"–";font-weight:700;text-align:center;margin-top:0}
.nb{white-space:nowrap}
.dark+.end{border-top:1px solid var(--line)}
.after{margin-top:34px;max-width:46em}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(215px,1fr));gap:18px}
.cards>div{border-radius:var(--r);border:1.5px solid var(--creamline);padding:26px;background:rgba(255,255,255,.35)}
.dark .cards>div{border-color:var(--line);background:var(--ink2)}
.cards h3{margin-bottom:10px;font-size:1.35rem}
.tiers.two{grid-template-columns:repeat(2,1fr)}
ol.steps{list-style:none;grid-template-columns:repeat(3,1fr);row-gap:54px}ol.steps::before{display:none}ol.steps .step{padding-top:96px}ol.steps h3{font-size:1.5rem}
.tblw{overflow-x:auto}
.tbl{width:100%;border-collapse:collapse;min-width:440px}
.tbl th,.tbl td{text-align:left;vertical-align:top;padding:14px 16px 14px 0;border-bottom:1.5px solid var(--creamline)}
.tbl thead th{font:500 .78rem var(--mono);letter-spacing:.06em;text-transform:uppercase;border-bottom-color:var(--ink)}
.tbl tbody th{font-weight:700;width:30%}
.teach.dark .photo img{border-color:var(--ink3)}
.end .big{font-size:1.15rem;opacity:.85;margin:18px 0 30px;max-width:36em}
.contact.sub{padding-top:40px}.contact.sub h2{font-size:clamp(1.9rem,3.6vw,2.9rem)}
@media(max-width:900px){.pg{padding:70px 0}.split{grid-template-columns:1fr;gap:26px}.tiers.two{grid-template-columns:1fr}ol.steps{grid-template-columns:1fr 1fr}.pgtop{padding:120px 0 54px}}
@media(max-width:540px){ol.steps{grid-template-columns:1fr}.tbl{min-width:0;font-size:.93rem}.tbl th,.tbl td{padding-right:10px}.tbl thead th{font-size:.68rem;letter-spacing:0}}
'''
LLMS = f'''# AccelPro Academy

> AccelPro Academy, based in Kolkata, India, trains working professionals and company teams in AI, leadership, technology, digital marketing and finance.

## Main pages

- [Home]({S}): the five academies, how we teach, ways to join and common questions, including fees and refund terms
- [AI courses for working professionals]({S}ai-courses-working-professionals-kolkata.html): two live online courses, with fees, hours, schedule and certificate rules
- [AI training for teams]({S}ai-training-for-teams-kolkata.html): how a company programme works, data safety and questions to ask any provider
- [About]({S}about.html): the founder, the company and what each academy teaches
- [Contact]({S}contact.html): WhatsApp, email, address and enquiry form
'''
def build():
    out = {"index.html": home(), "privacy.html": common(old("privacy.html")), "styles.css": old("styles.css").rstrip("\n") + CSS, "llms.txt": LLMS}
    out.update({f: page(f) for f in PAGES})
    out["sitemap.xml"] = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{S}{f}</loc></url>\n" for f in ["", *PAGES, "privacy.html"]) + "</urlset>\n"
    return out

if __name__ == "__main__":
    for n, (q, a) in dict(Q1=Q1, Q2=Q2, Q3=Q3, Q4=Q4, Q5=Q5, Q6=Q6, Q7=Q7, Q8=Q8, Q9=Q9).items():
        w = len(a.split()); print(n, w, "" if 40 <= w <= 60 else "<<< not 40 to 60 words")
    out = build()
    if PREVIEW:
        d = pathlib.Path(sys.argv[2]); shutil.rmtree(d, ignore_errors=True); shutil.copytree(ROOT / "public", d)
        bar = '<style>.pv{display:inline-block!important;background:#ff7a45;color:#131315;font:700 12px/1 monospace!important;padding:5px 8px;border-radius:6px;margin-right:8px;vertical-align:middle;letter-spacing:0;opacity:1}#pvb{position:fixed;left:0;right:0;bottom:0;z-index:99;background:#ff7a45;color:#131315;font:600 14px/1.4 Figtree,sans-serif;padding:10px 16px;display:flex;flex-wrap:wrap;gap:4px 16px}#pvb a{color:#131315}body{padding-bottom:70px}</style><div id="pvb"><span>Preview, not live. The form does not send here.</span><a href="index.html">Home</a><a href="ai-training-for-teams-kolkata.html">Teams</a><a href="ai-courses-working-professionals-kolkata.html">AI courses</a><a href="about.html">About</a><a href="contact.html">Contact</a></div>'
        for f, t in out.items():
            if f.endswith(".html"):
                t = t.replace('href="/#', 'href="index.html#').replace('href="/"', 'href="index.html"').replace("</body>", bar + "</body>")
                t = t.replace('<link rel="canonical"', '<meta name="robots" content="noindex"><link rel="canonical"')
            (d / f).write_text(t)
    else:
        for f, t in out.items(): (ROOT / "public" / f).write_text(t)
    print("written", len(out), "files")
