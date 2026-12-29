#!/usr/bin/env python3
"""Build tutorlawrence.com.

Reads src/ and site.json, writes the finished site to public/.
Run:  python3 build.py
No dependencies beyond the Python standard library.
"""
import hashlib
import html
import json
import re
import shutil
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"
OUT = ROOT / "public"
SITE = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))

NAV = [
    ("/business-english", "Business English"),
    ("/conversational-english", "Conversation"),
    ("/ielts", "IELTS"),
    ("/exam-prep", "ECL exam prep"),
    ("/packages", "Packages"),
    ("/guides", "Guides"),
    ("/quizzes", "Quizzes"),
    ("/about", "About"),
]


def price(n):
    if n != int(n):
        return f"{SITE['currency']}{n:,.2f}"
    return f"{SITE['currency']}{int(n):,}"


# Plain answers to the questions people (and AI assistants) ask about each service.
FACTS = {
    "business": ("Business English lessons: key facts", ["business", "interview"],
        "Adults who already use English at work, in any field, including finance, tax, logistics, marketing and software. Level B1 and above.",
        "Emails, meetings and calls, presentations, job interviews, grammar mistakes and pronunciation, using your own work."),
    "finance": ("English lessons for finance and accounting: key facts", ["business"],
        "Adults working in finance, accounts payable and receivable, bookkeeping, tax or audit. Level B1 and above.",
        "Month-end meetings, payment and timesheet reminders, explaining figures, presentations, emails, listening to fast speakers and grammar."),
    "logistics": ("English lessons for logistics: key facts", ["business"],
        "Adults working in transport, warehousing, freight forwarding, purchasing or supply chain. Level B1 and above.",
        "Emails to carriers and clients, delays and claims, calls and meetings, negotiating rates, trade vocabulary, listening to fast speakers and grammar."),
    "ielts": ("IELTS lessons: key facts", ["ielts"],
        "Adults who need an IELTS score for university, professional registration, a UK visa or a move abroad. Academic, General Training and IELTS for UKVI.",
        "Speaking mocks, Writing Task 1 and Task 2 marked against the band descriptors, and timing for Reading and Listening. You can focus on one paper, such as speaking."),
    "ecl": ("ECL exam lessons: key facts", ["ecl"],
        "Adults preparing for the ECL C1 English exam. For ECL B2, ask on the free call.",
        "Reading, writing, listening and speaking, with mock tests marked to the official criteria."),
    "conversation": ("Conversational English lessons: key facts", ["conversation"],
        "Adults living in, or moving to, the UK, Ireland or another English-speaking country. Level A2 to B1 and above.",
        "Small talk, phone calls, everyday situations, fast speech, slang and accents."),
    "settlement": ("B2 speaking lessons for settlement: key facts", ["settlement"],
        "Adults who need B2 speaking and listening for a UK settlement (ILR) application from 26 March 2027.",
        "Your prepared topic, asking questions, giving both sides of an argument, and two full mock speaking tests."),
}


def render_facts(key):
    title, packs, who, covers = FACTS[key]
    prices = "<br>".join(
        f"{SITE['packages'][k]['name']}: {price(SITE['packages'][k]['price'])} for {SITE['packages'][k]['length']}" for k in packs
    )
    rows = [
        ("Who it's for", who),
        ("What we cover", covers),
        ("Price", prices + ". Fixed price, no subscription."),
        ("Lesson length", f"{SITE['lesson_minutes']} minutes, one-to-one, online by Google Meet."),
        ("Times", "Weekday early mornings and evenings, and weekends, UK time. The booking calendar shows times in your own time zone, so students abroad can book too."),
        ("Your tutor", f"{SITE['owner']}, a British tutor based in Essex, UK, teaching since {SITE['since']}. {SITE['lessons']} lessons taught. No agency."),
        ("How to book", f'<a href="{SITE["booking_url"]}" data-booking="facts">Book a free {SITE["call_minutes"]}-minute call</a>. We agree a plan, you buy the package, then you book your lessons online.'),
    ]
    body = "".join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a, b in rows)
    return f'<h2 id="facts">{title}</h2>\n<div class="table-wrap"><table class="facts"><tbody>{body}</tbody></table></div>'


def render_packages(keys):
    rows = []
    for key in keys:
        p = SITE["packages"][key]
        items = "".join(f"<li>{html.escape(i)}</li>" for i in p["includes"])
        rows.append(
            f'<article class="package" id="{key}">'
            f'<div class="package-head"><h3>{html.escape(p["name"])}</h3>'
            f'<p class="package-length">{html.escape(p["length"])}</p></div>'
            f'<ul class="package-includes">{items}</ul>'
            f'<div class="package-buy"><p class="package-price"><span class="mark">{price(p["price"])}</span></p>'
            + (f'<a class="button" href="{html.escape(p["payment_link"])}" data-buy="{key}">Buy now</a>' if p.get("payment_link")
               else f'<a class="button" href="{html.escape(SITE["booking_url"])}" data-booking="package-{key}">Book a free call</a>')
            + (
                f'<p class="package-split"><a href="{html.escape(p["split"]["link"])}" data-buy="{key}-split">Or pay in two</a>: '
                f'{price(p["split"]["amount"])} now and {price(p["price"] - p["split"]["amount"])} before {html.escape(p["split"]["second_before"])}.</p>'
                if p.get("split") else ""
            )
            + "</div>"
            f"</article>"
        )
    return f'<div class="packages">{"".join(rows)}</div>'


def render_price_list(keys):
    rows = []
    for key in keys:
        p = SITE["packages"][key]
        rows.append(
            f'<li><a href="/packages#{key}"><span class="pl-name">{html.escape(p["name"])}</span>'
            f'<span class="pl-length">{html.escape(p["length"])}</span>'
            f'<span class="pl-price">{price(p["price"])}</span></a></li>'
        )
    return f'<ul class="price-list">{"".join(rows)}</ul>'


def render_reviews(keys):
    items = []
    for k in keys:
        r = SITE["reviews"][k]
        items.append(
            '<figure class="review">'
            f'<blockquote><p>{html.escape(r["text"])}</p></blockquote>'
            f'<figcaption><span class="review-name">{html.escape(r["name"])}</span> '
            f'<span class="review-meta">{html.escape(r["context"])}, {html.escape(r["date"])}</span></figcaption>'
            '</figure>'
        )
    tp = SITE.get("trustpilot_review_url")
    invite = f' Had lessons with me? <a href="{html.escape(tp)}">Leave a review on Trustpilot</a>.' if tp else ""
    return (
        '<div class="reviews">' + "".join(items)
        + "</div><p class=\"reviews-note\">These three reviews were left on Preply and are quoted in the students' own words."
        + invite + '</p>'
    )


def render_trustpilot(key):
    """One Trustpilot review, quoted in full and linked to the original."""
    r = SITE["trustpilot_reviews"][key]
    n = r["stars"]
    paras = "".join(f"<p>{html.escape(t)}</p>" for t in r["text"])
    return (
        '<figure class="tp-review">'
        f'<figcaption class="tp-head"><p class="tp-stars"><span aria-hidden="true">{"★" * n}{"☆" * (5 - n)}</span> {n} out of 5</p>'
        f'<h3>{html.escape(r["title"])}</h3>'
        f'<div class="tp-by"><span class="review-name">{html.escape(r["name"])}</span> '
        f'<span class="review-meta">{html.escape(r["date"])}</span> '
        f'<a href="{html.escape(r["url"])}">Read it on Trustpilot</a></div></figcaption>'
        f'<blockquote cite="{html.escape(r["url"])}">{paras}</blockquote>'
        '</figure>'
    )


TOPIC_ORDER = ["Business emails", "Meetings and speaking at work", "Job interviews", "IELTS", "ECL exam",
               "Common mistakes", "Vocabulary and pronunciation"]


def render_guides_list(guides):
    en = [g for g in guides if g["meta"].get("lang", "en") == "en"]
    if not en:
        return ""
    groups = {}
    for g in en:
        groups.setdefault(g["meta"].get("topic", "More guides"), []).append(g)
    order = [t for t in TOPIC_ORDER if t in groups] + [t for t in groups if t not in TOPIC_ORDER]
    out = []
    out.append('<div class="guide-search" hidden><label for="guide-q">Search the guides</label>'
               '<input type="search" id="guide-q" placeholder="Try: reading, visa, apologise" autocomplete="off">'
               '<p class="guide-search-count" role="status"></p></div>')
    if len(order) > 1:
        out.append('<nav class="topic-nav" aria-label="Guide topics"><ul>' + "".join(
            f'<li><a href="#{slugify(t)}">{html.escape(t)}</a></li>' for t in order) + "</ul></nav>")
    for t in order:
        items = sorted(groups[t], key=lambda g: g["meta"]["heading"])
        lis = "".join(
            f'<li class="guide-item"><a href="{g["path"]}"><span class="guide-title">{html.escape(g["meta"]["heading"])}</span>'
            f'<span class="guide-summary">{html.escape(g["meta"]["description"])}</span></a></li>' for g in items)
        gp = GUIDE_PATHS.get(t)
        start = (f'<p class="guide-start"><a href="{gp["hub"]}">New to this? Start with {hub_label(gp).lower().replace("ielts", "IELTS").replace("ecl ", "ECL ")}, in order</a></p>'
                 if gp and "#" not in gp["hub"] else "")
        out.append(f'<section class="guide-group" id="{slugify(t)}"><h2>{html.escape(t)}</h2>{start}<ul class="guide-list">{lis}</ul></section>')
    return "".join(out)


def render_lang_list(pages, lang, here):
    items = [p for p in pages if p["meta"].get("lang") == lang and p["path"] != here
             and not p["meta"].get("draft") and p["meta"].get("type") in ("guide", "landing")]
    if not items:
        return ""
    lis = "".join(
        f'<li class="guide-item"><a href="{p["path"]}"><span class="guide-title">{html.escape(p["meta"].get("heading", p["meta"]["title"]))}</span>'
        f'<span class="guide-summary">{html.escape(p["meta"]["description"])}</span></a></li>' for p in sorted(items, key=lambda p: p["path"]))
    heading = {"hu": "További oldalak", "pl": "Więcej stron", "es": "Más páginas", "it": "Altre pagine", "fr": "Autres pages", "zh-Hans": "更多页面", "ar": "صفحات أخرى"}.get(lang, "More")
    return f'<h2>{heading}</h2><ul class="guide-list">{lis}</ul>'


ANNOUNCE_PATHS = {"/", "/business-english", "/ielts", "/exam-prep", "/packages", "/hu", "/pl", "/es", "/it", "/fr", "/in", "/zh", "/ar"}


def render_announcement(path, lang):
    """Site-wide offer banner, set in site.json "announcement" ({"link": ..., "text": {lang: ...}})."""
    ann = SITE.get("announcement")
    if not ann or path not in ANNOUNCE_PATHS:
        return ""
    text = ann["text"].get(lang) or ann["text"].get("en")
    if not text:
        return ""
    rtl = ' dir="rtl"' if lang == "ar" else ""
    return (f'<div class="announce"{rtl}><div class="wrap"><a href="{ann.get("link", "/packages")}">'
            f'{html.escape(text)}</a></div></div>')


LANG_NAMES = {"hu": "Magyar", "pl": "Polski", "es": "Español", "it": "Italiano", "fr": "Français", "zh": "中文", "ar": "العربية", "in": "India"}


def slugify(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def render_jsonld(meta, path, body):
    url = SITE["site_url"] + path
    tutor = {
        "@type": "Person",
        "@id": SITE["site_url"] + "/#lawrence",
        "name": SITE["owner"],
        "jobTitle": "Online English tutor",
        "description": SITE["owner"] + " is a British English tutor based in Essex, UK, teaching adults one-to-one online.",
        "homeLocation": {"@type": "AdministrativeArea", "name": "Essex, England, United Kingdom"},
        "worksFor": {"@id": SITE["site_url"] + "/#business"},
        "url": SITE["site_url"] + "/about",
        "image": SITE["site_url"] + "/assets/img/lawrence-480.jpg?v=2",
        "alumniOf": {"@type": "CollegeOrUniversity", "name": "Goldsmiths, University of London"},
        "knowsLanguage": "en-GB",
        "sameAs": [u for k, u in SITE.get("social", {}).items() if k != "trustpilot"],
    }
    business = {
        # Not a LocalBusiness type: Google expects those to have a public street address.
        "@type": "Organization",
        "@id": SITE["site_url"] + "/#business",
        "name": SITE["site_name"],
        "url": SITE["site_url"] + "/",
        "email": SITE["email"],
        "image": SITE["site_url"] + "/assets/img/share.png?v=2",
        "founder": {"@id": tutor["@id"]},
        "areaServed": "Worldwide",
        "description": "One-to-one online English lessons with " + SITE["owner"] + ", a British tutor based in Essex, UK: Business English, IELTS and ECL exam preparation.",
        "sameAs": list(SITE.get("social", {}).values()),
    }
    graph = [business, tutor]
    if path == "/":
        graph.append({"@type": "WebSite", "@id": SITE["site_url"] + "/#website", "name": SITE["site_name"],
                      "url": SITE["site_url"] + "/", "inLanguage": "en-GB", "publisher": {"@id": business["@id"]}})
    services = meta.get("services")
    if services:
        for key in services:
            pk = SITE["packages"][key]
            # Only mark up a price that a visitor can read on this page.
            figure = re.escape(price(pk["price"]).lstrip(SITE["currency"]))
            if not re.search(rf"£\s?{figure}(?![\d.,]*\d)|(?<![\d.,]){figure}\s?(?:£|GBP)", html.unescape(body)):
                continue
            graph.append({
                "@type": "Service",
                "name": pk["name"],
                "provider": {"@id": business["@id"]},
                "areaServed": "Worldwide",
                "url": SITE["site_url"] + pk.get("page", "/packages"),
                "offers": {"@type": "Offer", "price": str(pk["price"]), "priceCurrency": "GBP",
                           "description": pk["length"]},
            })
    if meta.get("type") == "guide":
        graph.append({
            "@type": "Article",
            "headline": meta["heading"],
            "description": meta["description"],
            "datePublished": meta["published"],
            "dateModified": meta.get("updated", meta["published"]),
            "author": {"@id": tutor["@id"]},
            "publisher": {"@id": business["@id"]},
            "mainEntityOfPage": url,
            "inLanguage": meta.get("lang", "en-GB"),
        })
    if meta.get("type") == "quiz":
        qz = meta["quiz"]
        graph.append({
            "@type": "Quiz",
            "name": meta["heading"],
            "description": meta["description"],
            "url": url,
            "educationalLevel": "CEFR " + qz["level"],
            "about": {"@type": "Thing", "name": "English language: " + qz["topic"]},
            "learningResourceType": "Quiz",
            "educationalUse": "Self-assessment",
            "timeRequired": f'PT{qz["minutes"]}M',
            "isAccessibleForFree": True,
            "inLanguage": "en-GB",
            "author": {"@id": tutor["@id"]},
            "publisher": {"@id": business["@id"]},
            "datePublished": meta["published"],
        })
    if path == "/quizzes" and QUIZ_INDEX:
        graph.append({
            "@type": "ItemList",
            "name": "Free English quizzes",
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "url": SITE["site_url"] + "/quizzes/" + q["slug"], "name": q["title"]}
                for i, q in enumerate(QUIZ_INDEX)
            ],
        })
    crumbs = None
    if path.startswith("/guides/"):
        crumbs = [("Home", "/"), ("Guides", "/guides"), (meta.get("heading", meta["title"]), path)]
        gp = GUIDE_PATHS.get(meta.get("topic"))
        if gp and meta.get("type") == "guide" and "#" not in gp["hub"]:
            crumbs.insert(2, (hub_label(gp), gp["hub"]))
    elif path.startswith("/quizzes/"):
        crumbs = [("Home", "/"), ("Quizzes", "/quizzes"), (meta.get("heading", meta["title"]), path)]
    elif re.match(r"^/(hu|pl|es|it|fr)/", path):
        lang = path.split("/")[1]
        crumbs = [("Home", "/"), (LANG_NAMES.get(lang, lang), "/" + lang), (meta.get("heading", meta["title"]), path)]
    if crumbs:
        graph.append({
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE["site_url"] + u}
                for i, (n, u) in enumerate(crumbs)
            ],
        })
    data = {"@context": "https://schema.org", "@graph": graph}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>"


QUIZ_TOPICS = ["Level test", "Grammar", "English for work", "Business idioms", "IELTS", "Everyday English"]


QUIZ_INDEX = []


def load_quizzes():
    quizzes = []
    for f in sorted((ROOT / "quizzes").glob("*.json")):
        q = json.loads(f.read_text(encoding="utf-8"))
        q.setdefault("published", "2026-12-20")
        quizzes.append(q)
    return quizzes


def gap(text):
    return re.sub(r"_{3,}", '<span class="gap" role="img" aria-label="gap">______</span>', text)


def render_quiz_card(q):
    return (f'<li class="guide-item quiz-item"><a href="/quizzes/{q["slug"]}"><span class="guide-title">{html.escape(re.sub(r": \d+ questions$", "", q["title"]))}</span>'
            f'<span class="guide-summary">{len(q["questions"])} questions · about {q["minutes"]} minutes · level {html.escape(q["level"])}</span></a></li>')


def render_quizzes_list(quizzes):
    groups = {}
    for q in quizzes:
        if q["topic"] == "Level test":
            continue  # featured at the top of the hub instead
        groups.setdefault(q["topic"], []).append(q)
    order = [t for t in QUIZ_TOPICS if t in groups] + [t for t in groups if t not in QUIZ_TOPICS]
    return "".join(
        f'<section class="guide-group" id="{slugify(t)}"><h2>{html.escape(t)}</h2><ul class="guide-list">'
        + "".join(render_quiz_card(q) for q in groups[t]) + "</ul></section>" for t in order)


def render_level_signup(ls):
    e, f = ls["embed_id"], ls["form_id"]
    return f"""
        <div id="mlb2-{e}" class="ml-form-embedContainer ml-subscribe-form ml-subscribe-form-{e} level-signup" hidden>
          <div class="row-form">
            <p class="level-signup-title">Get a free 4-week study plan for your level</p>
            <p>One email with a week-by-week plan, using the free quizzes and guides on this site. Now and then you'll also get a short English tip. Unsubscribe any time.</p>
            <form class="ml-block-form" action="https://assets.mailerlite.com/jsonp/{ls['account']}/forms/{f}/subscribe" data-code="" method="post" target="_blank">
              <div class="signup-fields">
                <div class="ml-field-group ml-field-name">
                  <label for="lvl-name">First name</label>
                  <input id="lvl-name" type="text" name="fields[name]" autocomplete="given-name">
                </div>
                <div class="ml-field-group ml-field-email ml-validate-email ml-validate-required">
                  <label for="lvl-email">Email</label>
                  <input id="lvl-email" type="email" name="fields[email]" autocomplete="email" required aria-required="true">
                </div>
              </div>
              <input type="hidden" name="fields[english_level]" value="" class="level-field">
              <div class="ml-form-recaptcha ml-validate-required"><div class="g-recaptcha" data-sitekey="6Lf1KHQUAAAAAFNKEX1hdSWCS3mRMv4FlFaNslaD"></div></div>
              <input type="hidden" name="ml-submit" value="1">
              <input type="hidden" name="anticsrf" value="true">
              <div class="ml-form-embedSubmit">
                <button type="submit" class="button primary">Send me my plan</button>
                <button disabled type="button" class="button loading" style="display:none">Sending…</button>
              </div>
              <p class="signup-small">When you click into this form, it loads Google reCAPTCHA to stop spam sign-ups and MailerLite to send you the plan. Both store a small amount of data on your device. Details: <a href="/privacy">privacy policy</a> and <a href="/cookies">cookies</a>.</p>
            </form>
          </div>
          <div class="row-success" style="display:none" role="status">
            <p class="level-signup-title">Check your inbox</p>
            <p>I've sent you a short email to confirm your address. Click the button in it and your study plan will follow straight away. If it isn't there in a few minutes, look in your spam folder.</p>
          </div>
        </div>"""


def render_quiz(q, quizzes):
    import random
    n = len(q["questions"])
    rows, last_part = [], None
    for i, item in enumerate(q["questions"]):
        part = item.get("part")
        head = f'<p class="q-part">{html.escape(part)}</p>' if part and part != last_part else ""
        last_part = part or last_part
        ctx = f'<p class="q-context">{gap(item["context"])}</p>' if item.get("context") else ""
        prompt = f'<p class="q-prompt">{gap(item["prompt"])}</p>' if item.get("prompt") else ""
        hint = f'<p class="q-hint">{html.escape(item["hint"])}</p>' if item.get("hint") else ""
        note = f'<p class="q-note">{item["note"]}</p>' if item.get("note") else ""
        if item["type"] == "mc":
            opts = item["options"]
            correct = item.get("answer", 0)
            order = list(range(len(opts)))
            if len(opts) > 2:
                random.Random(f'{q["slug"]}-{i}').shuffle(order)
            answer = order.index(correct)
            body = (f'<div class="q-options" role="group" aria-label="Question {i + 1}">'
                    + "".join(f'<button type="button" class="q-opt" data-i="{k}">{opts[o]}</button>' for k, o in enumerate(order))
                    + "</div>")
            attrs = f'data-type="mc" data-answer="{answer}"'
            answer_line = ""
        else:
            answers = html.escape(json.dumps(item["answers"], ensure_ascii=False), quote=True)
            exact = ' data-exact="1"' if item.get("exact") else ""
            spoken = re.sub(r"_{3,}", "(gap)", re.sub(r"<[^>]+>", "", item.get("prompt") or "Type your answer"))
            label = html.escape(f"Question {i + 1}: {html.unescape(spoken)}")
            body = (f'<form class="q-type" data-answers="{answers}"{exact}>'
                    f'<input type="text" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" aria-label="{label}" placeholder="Type your answer">'
                    f'<button type="submit" class="button button-small">Check</button></form>')
            attrs = 'data-type="type"'
            answer_line = '<p class="q-answer" hidden></p>'
        rows.append(
            f'<li class="q" {attrs}>{head}<div class="q-card"><span class="q-num">{i + 1}</span><div class="q-body">'
            f'{ctx}{prompt}{hint}{body}'
            f'<div class="q-feedback" hidden><p class="q-verdict"></p>{answer_line}'
            f'<p class="q-explain">{item["explain"]}</p>{note}</div></div></div></li>')
    level_box = ""
    ls = SITE.get("level_signup", {})
    if q.get("bands") and ls.get("embed_id") and ls.get("form_id"):
        level_box = render_level_signup(ls)
    bands = ""
    if q.get("bands"):
        bands = ' data-bands="' + html.escape(json.dumps(q["bands"], ensure_ascii=False), quote=True) + '"'
    others = [o for o in quizzes if o["slug"] != q["slug"]]
    others.sort(key=lambda o: (o["slug"] not in q.get("related", []), o["topic"] != q["topic"], o["title"]))
    more = "".join(render_quiz_card(o) for o in others[:4])
    guides = ""
    if q.get("guides"):
        guides = ('<section class="band-sheet"><div class="wrap prose"><h2>Read more in the free guides</h2><ul>'
                  + "".join(f'<li><a href="{html.escape(g["href"])}">{html.escape(g["title"])}</a></li>' for g in q["guides"])
                  + "</ul></div></section>\n\n")
    service = ""
    if q.get("service"):
        service = f'<p class="quiz-service"><a href="{html.escape(q["service"]["href"])}">{q["service"]["text"]}</a>.</p>\n    '
    return f"""
<section class="hero page-hero">
  <div class="wrap">
    <p class="crumbs"><a href="/quizzes">Free English quizzes</a> · {html.escape(q["topic"])}</p>
    <h1>{html.escape(q["title"])}</h1>
    <p class="lead">{q["intro"]}</p>
    <p class="quiz-meta">{n} questions · about {q["minutes"]} minutes · level {html.escape(q["level"])} · free, no sign-up</p>
  </div>
</section>

<section class="band-sheet">
  <div class="wrap">
    <div class="quiz" data-quiz="{q["slug"]}"{bands}>
      <div class="quiz-bar">
        <span class="quiz-count">0 of {n} answered</span><span class="quiz-score">Score 0</span>
        <span class="quiz-track" aria-hidden="true"><i></i><b></b></span>
      </div>
      <noscript><p class="quiz-noscript">Turn on JavaScript in your browser to check your answers.</p></noscript>
      <ol class="quiz-list">{"".join(rows)}</ol>
      <div class="quiz-result" hidden>
        <p class="quiz-result-label">Your score</p>
        <p class="quiz-result-score"></p>
        <p class="quiz-result-level" hidden></p>
        <p class="quiz-result-msg"></p>{level_box}
        <p class="actions"><button type="button" class="button" data-act="missed">Practise the ones I missed</button>
        <button type="button" class="button button-ghost" data-act="again">Start again</button></p>
        <p class="quiz-result-cta">Want to fix these for good? In a free {{{{call_minutes}}}}-minute call we can look at where your English needs work. <a href="{{{{booking}}}}" data-booking="quiz-{q["slug"]}">Book a free call</a></p>
      </div>
    </div>
  </div>
</section>

{guides}<section class="band">
  <div class="wrap">
    <h2>More quizzes</h2>
    <ul class="guide-list">{more}</ul>
    {service}<p class="more-link"><a href="/quizzes">All free English quizzes</a></p>
  </div>
</section>

<section class="band-ink closing">
  <div class="wrap">
    <h2>Want lessons built around your own English?</h2>
    <p>I write quizzes like this for each student, based on the mistakes they actually make. Start with a free {{{{call_minutes}}}}-minute call.</p>
    <p class="actions"><a class="button" href="{{{{booking}}}}" data-booking="quiz-footer">Book a free call</a></p>
  </div>
</section>
<script src="/assets/js/quiz.js?v={{{{version}}}}" defer></script>
"""


MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


def long_date(iso):
    y, m, d = (int(x) for x in iso.split("-"))
    return f"{d} {MONTHS[m - 1]} {y}"


def add_byline(content, meta):
    """Put 'By Lawrence Drew · Updated <date>' under the lead of an English guide."""
    if meta.get("type") != "guide" or meta.get("lang", "en") != "en":
        return content
    when = meta.get("updated") or meta["published"]
    word = "Updated" if meta.get("updated") else "Published"
    line = (f'<p class="byline">By <a href="/about" rel="author">{html.escape(SITE["owner"])}</a>, '
            f'British English tutor · {word} <time datetime="{when}">{long_date(when)}</time></p>')
    m = re.search(r'(<p class="lead">.*?</p>)', content, re.S)
    if not m:
        return content
    return content[:m.end()] + "\n    " + line + content[m.end():]


# ---------- Guide navigation: contents list, topic crumbs, next guide ----------

GUIDE_PATHS = json.loads((SRC / "guide_paths.json").read_text(encoding="utf-8"))


def check_guide_paths(guides):
    """Every English guide must sit in exactly one path, and every path entry must exist."""
    have = {g["path"].rsplit("/", 1)[1]: g["meta"].get("topic") for g in guides if g["meta"].get("lang", "en") == "en"}
    seen = {}
    for topic, p in GUIDE_PATHS.items():
        for _, slugs in p["sections"]:
            for s in slugs:
                if s in seen:
                    raise SystemExit(f"guide_paths.json: {s} listed twice")
                if have.get(s) != topic:
                    raise SystemExit(f"guide_paths.json: {s} is not a guide with topic {topic!r}")
                seen[s] = topic
    missing = sorted(set(have) - set(seen))
    if missing:
        raise SystemExit(f"guide_paths.json: guides missing from a path: {missing}")


def hub_label(p):
    return f'All {p["name"]} guides'


def add_guide_nav(content, meta, path, by_path):
    """Contents list, crumb to the topic's hub, and where to read next."""
    kind = meta.get("type")
    if kind not in ("guide", "hub") or not path.startswith("/guides/"):
        return content
    m = re.search(r'(<section class="band-sheet">\s*)<div class="wrap prose">\n(.*?)\n  </div>\n</section>', content, re.S)
    if not m:
        raise SystemExit(f"{path}: guide body not in the expected layout")
    body, toc, used = m.group(2), [], set()

    def head(h):
        text = re.sub(r"<[^>]+>", "", h.group(2))
        base = slugify(html.unescape(text)) or "part"
        sid, n = base, 2
        while sid in used:
            sid, n = f"{base}-{n}", n + 1
        used.add(sid)
        toc.append((sid, text))
        return f'<h2 id="{sid}"{h.group(1)}>{h.group(2)}</h2>'

    body = re.sub(r"<h2((?: [^>]*)?)>(.*?)</h2>", head, body, flags=re.S)
    if len(toc) >= 3:
        lis = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in toc)
        aside = (f'<details class="toc"><summary>On this page</summary><nav aria-label="On this page"><ul>{lis}</ul></nav></details>')
        new = f'{m.group(1)}<div class="wrap with-toc">\n    {aside}\n    <div class="prose">\n{body}\n    </div>\n  </div>\n</section>'
    else:
        new = f'{m.group(1)}<div class="wrap prose">\n{body}\n  </div>\n</section>'
    p = GUIDE_PATHS.get(meta.get("topic"))
    after = ""
    if kind == "guide" and p:
        slug = path.rsplit("/", 1)[1]
        flat = [(sec, s) for sec, slugs in p["sections"] for s in slugs]
        i = next(k for k, (_, s) in enumerate(flat) if s == slug)
        sec = flat[i][0]

        def link(s):
            return f'<a href="/guides/{s}">{html.escape(by_path["/guides/" + s]["heading"])}</a>'

        out = ['<section class="band guide-path" aria-label="More guides"><div class="wrap">']
        if i + 1 < len(flat):
            nsec, nslug = flat[i + 1]
            nm = by_path["/guides/" + nslug]
            out.append(f'<a class="next-guide" href="/guides/{nslug}"><span class="next-label">Read next</span>'
                       f'<span class="next-title">{html.escape(nm["heading"])}</span>'
                       f'<span class="next-text">{html.escape(nm["description"])}</span></a>')
        else:
            out.append(f'<a class="next-guide" href="{p["hub"]}"><span class="next-label">You have reached the last guide in this topic</span>'
                       f'<span class="next-title">{hub_label(p)}</span></a>')
        nxt = flat[i + 1][1] if i + 1 < len(flat) else None
        same = [s for c, s in flat if c == sec and s not in (slug, nxt)]
        cols = []
        if same:
            cols.append(f'<div><h2>{html.escape(p["name"] + " " + sec if sec in ("Listening", "Reading", "Writing", "Speaking") else sec)}</h2><ul>'
                        + "".join(f"<li>{link(s)}</li>" for s in same) + "</ul></div>")
        secs = []
        for c, slugs in p["sections"]:
            if c == sec:
                continue
            href = f'{p["hub"]}#{slugify(c)}' if "#" not in p["hub"] else "/guides/" + slugs[0]
            secs.append(f'<li><a href="{href}">{html.escape(c)}</a></li>')
        cols.append(f'<div><h2>The rest of this topic</h2><ul>{"".join(secs)}<li><a href="{p["hub"]}">{hub_label(p)}</a></li>'
                    f'<li><a href="{p["service"][0]}">{html.escape(p["service"][1])}</a></li></ul></div>')
        out.append(f'<div class="guide-path-cols">{"".join(cols)}</div></div></section>')
        after = "\n\n" + "".join(out)
        content = content.replace('<p class="crumb"><a href="/guides">Guides</a></p>',
                                  f'<p class="crumb"><a href="/guides">Guides</a> <span aria-hidden="true">/</span> <a href="{p["hub"]}">{hub_label(p)}</a></p>', 1)
        m2 = content.index(m.group(0))
        return content[:m2] + new + after + content[m2 + len(m.group(0)):]
    return content.replace(m.group(0), new, 1)


QUIZ_FOR_GUIDE = [
    ("ielts", "ielts-vocabulary"),
    ("interview", "job-interview-english"),
    ("email", "business-email-english"),
    ("idiom", "business-idioms-in-context"),
    ("phrasal", "phrasal-verbs-for-work"),
    ("british", "british-vs-american-english"),
    ("american", "british-vs-american-english"),
    ("tense", "present-perfect-or-past-simple"),
    ("grammar", "c1-grammar-and-vocabulary"),
    ("ecl", "c1-grammar-and-vocabulary"),
    ("travel", "travel-english"),
]


def add_quiz_link(content, meta, path, quizzes):
    """Point every English guide at a matching quiz and the level test."""
    if meta.get("type") != "guide" or meta.get("lang", "en") != "en" or '<aside class="guide-cta">' not in content:
        return content
    by_slug = {q["slug"]: q for q in quizzes}
    slug = next((s for k, s in QUIZ_FOR_GUIDE if k in path and s in by_slug), "business-english-essentials")
    q = by_slug.get(slug)
    if not q:
        return content
    name = html.escape(re.sub(r": \d+ questions$|,? ?\d+-question quiz$", "", q["title"]))
    block = (f'<aside class="guide-quiz"><p><strong>Test yourself:</strong> <a href="/quizzes/{slug}">{name}</a>, '
             f'{len(q["questions"])} questions with instant answers.</p>'
             f'<p>Not sure of your level? Try the <a href="/quizzes/english-level-test">free English level test</a>.</p></aside>\n\n    ')
    return content.replace('<aside class="guide-cta">', block + '<aside class="guide-cta">', 1)


def share_image(rel):
    """A page's own share picture if one has been made, otherwise the site's."""
    slug = rel.replace("/", "--")
    if (SRC / "static" / "og" / f"{slug}.jpg").exists():
        return f"{SITE['site_url']}/og/{slug}.jpg"
    return f"{SITE['site_url']}/assets/img/share.png?v=2"


# The same page for readers of different languages. Each row names every version,
# and every version gets the full row, so the links always point both ways.
TRANSLATIONS = [
    {"en": "/", "hu": "/hu", "pl": "/pl", "es": "/es", "it": "/it", "fr": "/fr", "zh-Hans": "/zh", "ar": "/ar", "en-IN": "/in"},
    {"en": "/business-english", "hu": "/hu/uzleti-angol-online-anyanyelvi-tanarral",
     "pl": "/pl/angielski-biznesowy-online-z-brytyjskim-lektorem", "es": "/es/ingles-de-negocios-online-con-profesor-britanico",
     "it": "/it/inglese-commerciale-online-con-insegnante-britannico",
     "fr": "/fr/cours-anglais-professionnel-en-ligne-avec-professeur-britannique"},
    {"en": "/ielts", "pl": "/pl/przygotowanie-do-ielts-online", "es": "/es/preparacion-ielts-online-con-profesor-nativo",
     "it": "/it/preparazione-ielts-online-con-insegnante-madrelingua"},
    {"en": "/exam-prep", "hu": "/hu/ecl-c1-angol-nyelvvizsga-felkeszites-online"},
    {"en": "/guides/common-job-interview-questions-in-english", "hu": "/hu/allasinterju-angolul-igy-keszulj-fel",
     "pl": "/pl/rozmowa-kwalifikacyjna-po-angielsku-jak-sie-przygotowac", "es": "/es/entrevista-de-trabajo-en-ingles-como-prepararte",
     "it": "/it/colloquio-di-lavoro-in-inglese-come-prepararsi"},
    {"en": "/guides/how-to-chase-an-unpaid-invoice-in-english", "fr": "/fr/lettre-de-relance-facture-impayee-en-anglais-modeles"},
    {"en": "/guides/is-the-ecl-exam-accepted-for-university-and-work", "hu": "/hu/elfogadjak-e-az-ecl-nyelvvizsgat"},
]


def render_hreflang(path, by_path):
    row = next((r for r in TRANSLATIONS if path in r.values()), None)
    if not row:
        return ""
    for lang, p in row.items():
        if p not in by_path or by_path[p].get("noindex") or by_path[p].get("draft"):
            raise SystemExit(f"TRANSLATIONS: {p} is not an indexable page")
    return "\n".join(f'<link rel="alternate" hreflang="{lang}" href="{SITE["site_url"]}{p}">'
                     for lang, p in [*row.items(), ("x-default", row["en"])])


def page_title(title):
    """Drop the site name where it would push the title past what Google shows."""
    return title.removesuffix(" | Tutor Lawrence") if len(title) > 65 else title


def render_nav(current):
    links = []
    for href, label in NAV:
        cur = ' aria-current="page"' if href == current else ""
        links.append(f'<li><a href="{href}"{cur}>{label}</a></li>')
    return "".join(links)


def fill(text, extra):
    values = {
        "booking": SITE["booking_url"],
        "email": SITE["email"],
        "lesson_booking": SITE["lesson_booking_url"],
        "lessons": SITE["lessons"],
        "students": SITE["students"],
        "since": SITE["since"],
        "call_minutes": str(SITE["call_minutes"]),
        "lesson_minutes": str(SITE["lesson_minutes"]),
        "site_url": SITE["site_url"],
        "owner": SITE["owner"],
        "x_url": SITE.get("social", {}).get("x", ""),
        "trustpilot_url": SITE.get("social", {}).get("trustpilot", ""),
        "year": str(date.today().year),
    }
    values.update(extra)
    text = re.sub(r"\{\{facts:([a-z]+)\}\}", lambda m: render_facts(m.group(1)), text)
    text = re.sub(r"\{\{packages:([a-z,]+)\}\}", lambda m: render_packages(m.group(1).split(",")), text)
    if "{{signup}}" in text:
        text = text.replace("{{signup}}", (SRC / "partials" / "signup.html").read_text(encoding="utf-8").replace("{{signup_id}}", "a"), 1)
    text = re.sub(r"\{\{trustpilot:([a-z]+)\}\}", lambda m: render_trustpilot(m.group(1)), text)
    text = re.sub(r"\{\{reviews:([a-z,]+)\}\}", lambda m: render_reviews(m.group(1).split(",")), text)
    text = re.sub(r"\{\{pricelist:([a-z,]+)\}\}", lambda m: render_price_list(m.group(1).split(",")), text)
    return re.sub(r"\{\{(\w+)\}\}", lambda m: values.get(m.group(1), m.group(0)), text)


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(SRC / "assets", OUT / "assets")
    for item in (SRC / "static").iterdir():
        dest = OUT / item.name
        shutil.copytree(item, dest) if item.is_dir() else shutil.copy2(item, dest)

    css = (OUT / "assets/css/site.css").read_bytes()
    js = (OUT / "assets/js/site.js").read_bytes()
    js += (OUT / "assets/js/quiz.js").read_bytes()
    version = hashlib.sha1(css + js).hexdigest()[:8]

    layout = (SRC / "layout.html").read_text(encoding="utf-8")

    # Read every page first, so the guides index can list the guides.
    pages = []
    for page in sorted((SRC / "pages").rglob("*.html")):
        raw = page.read_text(encoding="utf-8")
        m = re.match(r"\s*<!--\s*(\{.*?\})\s*-->\s*", raw, re.S)
        meta = json.loads(m.group(1))
        rel = page.relative_to(SRC / "pages").with_suffix("").as_posix()
        if rel == "index":
            path = "/"
        elif rel.endswith("/index"):
            path = "/" + rel[: -len("/index")]
        else:
            path = "/" + rel
        pages.append({"meta": meta, "body": raw[m.end():], "rel": rel, "path": path})

    quizzes = load_quizzes()
    QUIZ_INDEX[:] = quizzes
    for q in quizzes:
        pages.append({
            "meta": {"title": f'{q["title"]} | Tutor Lawrence', "description": q["description"], "type": "quiz",
                     "heading": q["title"], "published": q["published"], "lang": "en",
                     "quiz": {"level": q["level"], "minutes": q["minutes"], "topic": q["topic"], "count": len(q["questions"])}},
            "body": render_quiz(q, quizzes), "rel": f'quizzes/{q["slug"]}', "path": f'/quizzes/{q["slug"]}',
        })

    guides = sorted(
        (p for p in pages if p["meta"].get("type") == "guide" and not p["meta"].get("draft")),
        key=lambda p: p["meta"]["published"], reverse=True,
    )

    check_guide_paths(guides)
    by_path = {p["path"]: p["meta"] for p in pages}

    sitemap = []
    for p in pages:
        meta, path = p["meta"], p["path"]
        if meta.get("draft"):
            continue
        robots = '<meta name="robots" content="noindex">' if meta.get("noindex") else ""
        extra = {
            "title": html.escape(page_title(meta["title"])),
            "description": html.escape(meta["description"]),
            "path": path,
            "canonical": SITE["site_url"] + path,
            "nav": render_nav(path),
            "version": version,
            "robots": robots,
            "hreflang": render_hreflang(path, by_path),
            "chrome_lang": "" if meta.get("lang", "en").startswith("en") else ' lang="en-GB"',
            "lang": meta.get("lang", "en-GB"),
            "share_image": share_image(p["rel"]),
            "guides_list": render_guides_list(guides),
            "quizzes_list": render_quizzes_list(quizzes),
            "quiz_count": str(len(quizzes)),
            "lang_list": render_lang_list(pages, meta.get("lang", "en"), path),
        }
        extra["signup_scripts"] = ""
        extra["announcement"] = render_announcement(path, meta.get("lang", "en"))
        content = add_quiz_link(add_byline(fill(p["body"], extra), meta), meta, path, quizzes)
        extra["jsonld"] = render_jsonld(meta, path, re.sub(r"<[^>]+>", " ", content))
        content = add_guide_nav(content, meta, path, by_path)
        # The forms' third-party scripts (Google reCAPTCHA, MailerLite) load only
        # once a visitor starts using a form, so reading a page stores nothing
        # on their device. See /cookies.
        forms = [("48738236", "204499188840399998")]
        ls = SITE.get("level_signup", {})
        if ls.get("embed_id") and ls.get("form_id"):
            forms.append((ls["embed_id"], ls["form_id"]))
        forms = [(e, f) for e, f in forms if f"ml-subscribe-form-{e}" in content]
        if forms:
            succ = "".join(
                f'function ml_webform_success_{e}(){{var $=ml_jQuery||jQuery;'
                f'$(".ml-subscribe-form-{e} .row-success").show();$(".ml-subscribe-form-{e} .row-form").hide();}}\n'
                for e, f in forms)
            takel = "".join(f'fetch("https://assets.mailerlite.com/jsonp/2807138/forms/{f}/takel").catch(function(){{}});' for e, f in forms)
            sel = ",".join(f".ml-subscribe-form-{e} form" for e, f in forms)
            extra["signup_scripts"] = (
                '<script>' + succ +
                '(function(){var done=false;function load(){if(done)return;done=true;'
                '["https://www.google.com/recaptcha/api.js","https://groot.mailerlite.com/js/w/webforms.min.js?v83147fa8ce2d95cb73ece7f28b469519"]'
                '.forEach(function(u){var s=document.createElement("script");s.src=u;s.async=true;document.body.appendChild(s);});'
                + takel + '}'
                f'document.querySelectorAll("{sel}").forEach(function(f){{'
                '["focusin","pointerdown"].forEach(function(e){f.addEventListener(e,load,{once:true});});'
                'f.addEventListener("submit",function(ev){if(!window.grecaptcha){ev.preventDefault();load();}});});})();</script>\n'
            )
        out = fill(layout, {**extra, "content": content})
        leftover = re.findall(r"\{\{[^}]+\}\}", out)
        if leftover:
            raise SystemExit(f"{p['rel']}: unfilled tokens {leftover}")
        dest = OUT / (f"{p['rel'][:-len('/index')]}.html" if p['rel'].endswith('/index') else f"{p['rel']}.html")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(out, encoding="utf-8")
        if not meta.get("noindex"):
            when = meta.get("updated") or meta.get("published")
            if path == "/guides":  # the list changes whenever a guide does
                when = max(g["meta"].get("updated") or g["meta"]["published"] for g in guides if g["meta"].get("lang", "en") == "en")
            sitemap.append((SITE["site_url"] + path, when))

    # lastmod only where a page has a real date, so Google can trust it.
    urls = "".join(
        f"<url><loc>{u}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + "</url>"
        for u, d in sitemap
    )
    (OUT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>',
        encoding="utf-8",
    )
    # A plain summary for AI assistants and other tools (llmstxt.org format).
    pk = SITE["packages"]
    lines = [
        f"# {SITE['site_name']}",
        "",
        f"> One-to-one online English lessons with {SITE['owner']}, a British tutor based in Essex, UK (Lawrence is his first name, not a place): "
        "Business English, job interview English, IELTS (including IELTS for UKVI), ECL C1 and B2 exam preparation, "
        f"B2 speaking for UK settlement (ILR), and conversational English. {SITE['lessons']} lessons taught. Every lesson is with Lawrence; no agency.",
        "",
        f"- Lessons: one-to-one by video, {SITE['lesson_minutes']} minutes, weekday early mornings and evenings plus weekends (UK time), bookable from any time zone, written corrections after every lesson.",
        "- Best for adults from intermediate level (B1) upwards who use English at work or need an exam score.",
        f"- Start with a free {SITE['call_minutes']}-minute call: {SITE['booking_url']}",
        f"- Contact: {SITE['email']}",
        "",
        "## Packages (fixed prices in GBP, no subscription)",
        "",
    ]
    for key in ["starter", "conversation", "business", "interview", "ielts", "ecl", "settlement"]:
        lines.append(f"- {pk[key]['name']}: {price(pk[key]['price'])}, {pk[key]['length']}. {SITE['site_url']}{pk[key]['page']}")
    lines += [
        "",
        "## Key pages",
        "",
        f"- [At a glance]({SITE['site_url']}/at-a-glance): facts, prices and how lessons work",
        f"- [Business English]({SITE['site_url']}/business-english)",
        f"- [Business English for finance and accounting]({SITE['site_url']}/business-english-for-finance)",
        f"- [Business English for logistics]({SITE['site_url']}/business-english-for-logistics)",
        f"- [IELTS preparation]({SITE['site_url']}/ielts)",
        f"- [ECL exam preparation]({SITE['site_url']}/exam-prep)",
        f"- [Conversational English]({SITE['site_url']}/conversational-english)",
        f"- [B2 speaking for UK settlement]({SITE['site_url']}/b2-speaking-for-settlement): from 26 March 2027",
        f"- [English training for teams]({SITE['site_url']}/english-training-for-teams): employer-paid lessons, invoices, no VAT",
        f"- [Packages and prices]({SITE['site_url']}/packages)",
        f"- [Free English quizzes]({SITE['site_url']}/quizzes), including a [free English level test]({SITE['site_url']}/quizzes/english-level-test)",
        f"- [Free guides]({SITE['site_url']}/guides) on work emails, meetings, interviews, IELTS and the ECL",
        *(f"- [{hub_label(p)}]({SITE['site_url']}{p['hub']})" for p in GUIDE_PATHS.values() if "#" not in p["hub"]),
        f"- [Voice coaching for creators]({SITE['site_url']}/creators)",
        f"- [Contact]({SITE['site_url']}/contact)",
        f"- [About Lawrence]({SITE['site_url']}/about)",
        f"- [Reviews on Trustpilot]({SITE['social']['trustpilot']})",
        "",
        "## Notes",
        "",
        "- Independent tutor, not affiliated with IELTS or the ECL Examination Centre.",
        "- Lessons are taught in English; overview pages exist in Hungarian, Polish, Spanish, Italian, French, Chinese and Arabic, and for learners in India.",
        "",
    ]
    (OUT / "llms.txt").write_text("\n".join(lines), encoding="utf-8")
    (OUT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {SITE['site_url']}/sitemap.xml\n", encoding="utf-8"
    )
    print(f"Built {len(sitemap)} indexable pages into {OUT}")


if __name__ == "__main__":
    main()
