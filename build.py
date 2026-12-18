#!/usr/bin/env python3
"""Builds the Prophet Javid site: one calm pre-order page, plus the legal pages.

Run:  python3 build.py

It writes two things next to this file:
  index.html   the one-page preview. Every view is in one file and the #hash picks the view.
  docs/        the real site for prophetjavid.com: the pre-order page, the four legal pages,
               a 404 page, sitemap.xml and robots.txt. GitHub Pages publishes this folder
               (branch main, folder /docs).

To change a tea, a price or a sentence, edit it below and run the script again.
While anything is still in [brackets] or marked as draft, the real pages keep the "draft"
tag and ask search engines not to list them. The script prints what is still open.

While GATE is True, every page of the real site first asks for a password (see GATE below).
"""
import hashlib, html, json, pathlib, re, shutil, unicodedata

HERE = pathlib.Path(__file__).parent
e = html.escape

# The site's own address. Matteo bought the domain on 17 Dec 2026.
DOMAIN = "prophetjavid.com"
SITE = f"https://{DOMAIN}/"
# The Instagram account, given by Matteo on 17 Dec 2026.
IG = "prophetjavid"
IG_URL = f"https://www.instagram.com/{IG}/"

# Where pre-orders are sent. On 17 Dec 2026 Matteo asked for a "pre order now" page that sends
# the order by email. He has not given the address yet. While this is empty, the button still
# opens an email with the order written out, but with nobody in the "To" line, and the page
# shows [order email address] where the address belongs.
ORDER_EMAIL = ""

# Set to True once Matteo confirms the prices and sizes. It removes the "draft price" notes.
PRICES_FINAL = False
DRAFT_PRICE = "" if PRICES_FINAL else " · draft price"
# The company charges VAT (Matteo, 17 Dec 2026). Tea is taken to be at the reduced French rate
# of 5.5%: that is Claude's reading, to be confirmed by the accountant.
VAT_NOTE = "incl. VAT (5.5%), excl. postage"

# The password page. Matteo asked on 17 Dec 2026 for a password on the site "for now".
# While GATE is True, every page of the real site (docs/) shows a password box first and asks
# search engines not to list it. The one-page preview (index.html) is not affected.
# What it is: a curtain, not a lock. It keeps ordinary visitors out. The pages are still inside
# the files, and this repository is public, so anyone who looks at the code can read them.
# The password is not written anywhere in this repository, only the check value below.
#   To change it:  python3 tools/set_password.py   then   python3 build.py
#   To take the password page off again: set GATE = False, then python3 build.py
GATE = True
GATE_SALT = "bbc0cf542d77e288"
GATE_HASH = "ad0b8fbca009c33a829a57fd7522d6553640d9220a919d6c2fe27c0e9268ced4"
GATE_ROUNDS = 10000

# Where each view lives on the real site. The preview uses the same names as #hashes.
ROUTES = {
    "home": "",
    "terms": "terms/",
    "privacy": "privacy/",
    "withdrawal": "withdrawal/",
    "legal": "mentions-legales/",
}


def euro(n):
    return f"€{n:.2f}" if round(n * 100) % 100 else f"€{n:.0f}"


def todo(text):
    """Something only Matteo can fill in. Shows in [brackets] with a marker line under it."""
    return f'<span class="todo">[{e(text)}]</span>'


EMAIL_SHOWN = f'<a href="mailto:{e(ORDER_EMAIL)}">{e(ORDER_EMAIL)}</a>' if ORDER_EMAIL else todo("order email address")

# ---------------------------------------------------------------------
# The teas
# ---------------------------------------------------------------------
# The four with photographs. Name, description, brewing, size and price are copied word for word
# from the brothers' own Instagram posts of 11 Sep 2026 (@prophetjavid). The colour of the dot
# is the name of the folder Matteo keeps each tea's photos in: BLACK, BLUE, ORANGE, PUER.
# Open: the sourcing sheet says 15g for the same price where the posts and the notebook pages
# say 30g. The posts are what the public has seen, so they are used here.
TEAS = [
    dict(id="shou-mei", no=1, color="#1A1A1A", short="Shou Mei 2016",
         name=("Fuding White Tea", "Shou Mei 2016"), zh="福鼎白茶 · 寿眉", meta="White tea · Fuding, Fujian · 2016",
         desc="Aged white tea from Fuding, Fujian. Picked 2016, pressed into 5g tablets. Hay, dried jujube, honey — thick and mellow, no bitterness.",
         brew="95°C, rinse once, 10–15s pours.", lasts="8+ infusions from one tablet.",
         size="30g (6 × 5g)", price=5, tablets=6, pours=8,
         pic=("shou-mei-bar", "A pressed bar of white tea, scored into squares with one corner broken off, on its white wrapping paper", "The tea on its wrapping paper"),
         cards=[("shou-mei-card", "The handwritten notebook page for the Shou Mei, in blue biro, next to a glass of the tea", "The notebook page")]),
    dict(id="moli", no=2, color="#3FB8C2", short="Moli 2024",
         name=("Jasmine White Tea", "Moli 2024"), zh="茉莉白茶", meta="Scented white tea · Fuding, Fujian · 2024",
         desc="Fuding white tea scented with real jasmine flower. Not flavoured — scented the traditional way. Jasmine, honey, soft hay.",
         brew="95°C, rinse once, 10–15s pours.", lasts="5–6 infusions.",
         size="30g (6 × 5g)", price=6, tablets=6, pours=5,
         pic=("moli-bar", "A pressed bar of jasmine white tea with dried jasmine flowers on top, on its white wrapping paper", "The tea on its wrapping paper"),
         cards=[("moli-card", "The handwritten notebook page for the jasmine white tea, in blue biro, next to a glass of the tea", "The notebook page"),
                ("moli-tin", "A hand holding the small turquoise tin the tea comes in, with its Chinese label", "The tin")]),
    dict(id="chenpi", no=3, color="#E0702A", short="Chenpi 2016",
         name=("Orange Peel White Tea", "Chenpi 2016"), zh="陈皮白茶", meta="White tea and tangerine peel · Fuding, Fujian · 2016",
         desc="Aged Fuding white tea pressed with aged tangerine peel. Dried apricot, wood, honey, a bright citrus lift. The peel gives it a warm medicinal edge.",
         brew="95°C, rinse once, 10–15s pours.", lasts="6–8 infusions.",
         size="30g (6 × 5g)", price=5, tablets=6, pours=6,
         pic=("chenpi-bar", "A pressed bar of white tea with tangerine peel, one square broken off, on its white wrapping paper", "The tea on its wrapping paper"),
         cards=[("chenpi-card", "The handwritten notebook page for the chenpi white tea, in blue biro, next to a glass of the tea", "The notebook page")]),
    dict(id="pu-erh-7571", no=4, color="#6B3A1E", short="7571 Ripe Pu'er",
         name=("Zhongcha 7571", "Ripe Pu'er"), zh="中茶 · 熟普洱 · 7571", meta="Ripe pu'er · Yunnan",
         desc="One of the benchmark ripe pu'er recipes. Earthy, woody, dark sugar. Thick and smooth, no bitterness — the easiest entry into pu'er there is.",
         brew="Boiling water, rinse twice, 5–10s pours.", lasts="10+ infusions.",
         size="357g cake", price=40, grams=357,
         pic=("puerh-cake", "A round, dark cake of pu'er tea, unwrapped on its pleated white paper, with a tea pick beside it", "The cake, unwrapped, with its pick"),
         cards=[("puerh-card", "The handwritten notebook page for the 7571, in blue biro, next to a glass of dark amber tea", "The notebook page")]),
]
# The five without photographs or posts yet. Names, sizes and prices are from Matteo's sourcing
# sheet ("Sajan Sourcing 0.25"), so the prices are drafts too.
MORE = [
    dict(id="yunnan-white", no=5, name="Yunnan White Tea", zh="云南白茶", spec="White tea · Yunnan", size="70g", price=15),
    dict(id="raw-7741", no=6, name="Zhongcha 7741, Raw Pu'er", zh="中茶 · 生普洱 · 7741", spec="Raw pu'er · Yunnan · 2024", size="357g cake", price=30),
    dict(id="raw-7541", no=7, name="Zhongcha 7541, Raw Pu'er", zh="中茶 · 生普洱 · 7541", spec="Raw pu'er · Yunnan · 2021", size="357g cake", price=60),
    dict(id="raw-8921", no=8, name="Zhongcha 8921, Raw Pu'er", zh="中茶 · 生普洱 · 8921", spec="Raw pu'er · Yunnan · 2007", size="380g cake", price=120),
    dict(id="raw-grade-a", no=9, name="Zhongcha Grade A, Raw Pu'er", zh="中茶 · 生普洱 · 甲级", spec="Raw pu'er · Yunnan · 2010", size="380g cake", price=120),
]
GREY = "#9A9BA6"            # the dot of a tea that has no photograph yet
# Places inside the pre-order page that other pages and the bar can point at.
ANCHORS = ["top", "teas", "more", "slip", "how", "prophet"] + [t["id"] for t in TEAS]


def data(t, name, color):
    """What the slip needs to know about a tea. The page's script reads it from here."""
    return (f'data-tea="{t["id"]}" data-no="N°{t["no"]}" data-name="{e(name)}" data-size="{e(t["size"])}" '
            f'data-price="{t["price"]}" data-color="{color}"')


def qty(t, name):
    return (f'<span class="qty" data-for="{t["id"]}" role="group" aria-label="How many of {e(name)}">'
            '<button type="button" class="q-minus" aria-label="One less">−</button><output>0</output>'
            '<button type="button" class="q-plus" aria-label="One more">+</button></span>')


def figure(cls, pic, n, eager=False):
    name, alt, caption = pic
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return (f'<figure class="{cls}"><img src="img/{name}.jpg" alt="{e(alt)}" width="1050" height="1400" {load}>'
            f'<figcaption class="caps"><b>Fig. {n}</b><span>{e(caption)}</span></figcaption></figure>')


def tea_block(i, t):
    if "tablets" in t:      # the brothers' own numbers: so many tablets, so many pours from each
        cents = round(100 * t["price"] / (t["tablets"] * t["pours"]))
        per = f'About {cents} cents a pour <span class="fine">{t["tablets"]} tablets × {t["pours"]} pours</span>'
    else:
        per = f'{euro(100 * t["price"] / t["grams"])} per 100g'
    cards = "".join(figure("card", c, n + 2) for n, c in enumerate(t["cards"]))
    return f'''
      <article class="tea" id="{t["id"]}" {data(t, ", ".join(t["name"]), t["color"])}>
        {figure("tea-pic", t["pic"], 1, eager=(i == 0))}
        <div class="label">
          <p class="caps meta"><span>N°{t["no"]}</span><span class="dot" style="--c:{t["color"]}"></span><span>{e(t["meta"])}</span></p>
          <h3><span>{e(t["name"][0])}</span><span>{e(t["name"][1])}</span></h3>
          <p class="zh" lang="zh-Hans">{t["zh"]}</p>
          <p class="desc">{e(t["desc"])}</p>
          <dl class="facts">
            <div><dt>Brew</dt><dd>{e(t["brew"])}</dd></div>
            <div><dt>Lasts</dt><dd>{e(t["lasts"])}</dd></div>
            <div><dt>Size</dt><dd>{e(t["size"])}</dd></div>
            <div><dt>Price</dt><dd>{euro(t["price"])} <span class="fine">{VAT_NOTE}{DRAFT_PRICE}</span></dd></div>
            <div><dt>That is</dt><dd>{per}</dd></div>
          </dl>
          <div class="order-row"><span class="caps">Pre-order</span>{qty(t, t["short"])}<span class="caps">× {e(t["size"].split(" (")[0])}</span></div>
          <div class="cards">{cards}</div>
        </div>
      </article>'''


def more_row(t):
    return (f'<li {data(t, t["name"], GREY)}><span class="caps">N°{t["no"]}</span>'
            f'<span class="nm">{e(t["name"])}<span class="zh" lang="zh-Hans">{t["zh"]}</span></span>'
            f'<span class="spec">{e(t["spec"])} · {e(t["size"])}</span><span class="pr">{euro(t["price"])}</span>{qty(t, t["name"])}</li>')


def index_row(t):
    return (f'<li><a href="#{t["id"]}"><span class="caps">N°{t["no"]}</span><span class="dot" style="--c:{t["color"]}"></span>'
            f'<span class="caps nm">{e(t["short"])}</span><span class="caps">{euro(t["price"])}</span></a></li>')


COUNTRIES = ["France", "Germany", "Austria", "Somewhere else"]
MORE_PRICES = f'{euro(min(t["price"] for t in MORE))} to {euro(max(t["price"] for t in MORE))}'

# =====================================================================
# The pre-order page
# =====================================================================
# Whose words are whose:
#   - "Tea by Javid" is the name on the Instagram profile. "Pre-order now" is what Matteo asked for.
#   - The haiku is Bashō's (1644-1694), out of copyright. It is shown in Japanese, with the reading
#     and a plain word-for-word English line by Claude. The English in the Instagram bio ("A monk
#     sips morning tea...") is Robert Hass's translation of 1994, which is still in copyright,
#     so it is not copied here. To use it, ask the publisher, and credit "translated by Robert Hass".
#   - The tea descriptions, "Who wants tea?" and "The prophet himself" are the brothers' own, from Instagram.
#   - Everything else is a plain draft by Claude for the brothers to rewrite.
HOME = f'''
<div class="view on" id="v-home">
<section class="hero" id="top">
  <p class="caps hero-tl">Chinese tea, N°1 to N°{MORE[-1]["no"]}</p>
  <h1 class="statement">Tea by Javid.<br>Pre-order now.</h1>
  <div class="hero-br">
    <div>
      <p class="caps"><span class="lamp" aria-hidden="true"></span>Pre-orders are open</p>
      <p class="caps">Posted from France {todo("dispatch date")}</p>
    </div>
    <a class="btn" href="#teas">Pre-order now</a>
  </div>
  <figure class="hero-pic"><img src="img/javid-hand.jpg" alt="The name Javid, handwritten in blue biro on paper, lit amber through a glass of tea" width="1080" height="1080" fetchpriority="high"></figure>
  <div class="haiku">
    <p class="jp" lang="ja">朝茶飲む<br>僧静かなり<br>菊の花</p>
    <div class="haiku-en">
      <p class="caps">Bashō, at Shōzui Temple</p>
      <p class="romaji" lang="ja-Latn">asacha nomu / sō shizukanari / kiku no hana</p>
      <p class="gloss">Morning tea. The monk drinking it is quiet. Chrysanthemums in flower.</p>
    </div>
  </div>
  <p class="caps hero-tr"><a href="{IG_URL}">Instagram: @{IG}</a></p>
</section>

<section class="sec" id="teas">
  <header class="sec-head">
    <p class="caps"><span class="n">(1)</span>The teas</p>
    <h2>Four teas with their notebook pages, and five more without photographs yet.</h2>
    <p class="caps side">N°1 to N°{MORE[-1]["no"]}</p>
  </header>
  <div class="cols">
    <nav class="index" aria-label="The teas">
      <ol>
        {"".join(index_row(t) for t in TEAS)}
        <li class="more-link"><a href="#more"><span class="caps">N°{MORE[0]["no"]}–{MORE[-1]["no"]}</span><span></span><span class="caps nm">Five more</span><span class="caps">{MORE_PRICES}</span></a></li>
      </ol>
      <p class="caps index-note">Prices {VAT_NOTE}.{"" if PRICES_FINAL else " Draft prices."}</p>
    </nav>
    <div class="objects">
      {"".join(tea_block(i, t) for i, t in enumerate(TEAS))}
      <div class="more" id="more">
        <div class="more-head"><p class="caps"><span class="n">N°{MORE[0]["no"]}–{MORE[-1]["no"]}</span>Also in the notebook</p><p class="caps">No photographs yet{DRAFT_PRICE}s</p></div>
        <ul class="more-list">
          {"".join(more_row(t) for t in MORE)}
        </ul>
      </div>
    </div>
  </div>
</section>

<section class="sec" id="slip">
  <header class="sec-head">
    <p class="caps"><span class="n">(2)</span>Your pre-order</p>
    <h2>“Who wants tea?”</h2>
  </header>
  <div class="cols">
    <div class="slip-wrap">
      <div class="slip" data-email="{e(ORDER_EMAIL)}">
        <div class="slip-top"><span class="caps">Pre-order slip</span><span class="caps">Prophet Javid</span></div>
        <p class="slip-empty">Nothing on the slip yet. Add a tea with the + next to it.</p>
        <ul class="slip-lines" hidden></ul>
        <div class="slip-total"><span class="caps">Total<small>incl. VAT (5.5%), before postage</small></span><strong data-total>€0</strong></div>
        <div class="slip-to"><label class="caps" for="slip-country">Send to</label>
          <select id="slip-country">{"".join(f"<option>{c}</option>" for c in COUNTRIES)}</select></div>
        <div class="slip-actions">
          <a class="btn" data-send href="mailto:{e(ORDER_EMAIL)}?subject=Pre-order">Send by email</a>
          <button class="btn ghost" type="button" data-copy>Copy the order</button>
          <a class="btn ghost" data-copy data-ig="{IG}" href="{IG_URL}" target="_blank" rel="noopener">Send on Instagram instead</a>
        </div>
        <p class="slip-msg" role="status"></p>
        <p class="slip-nojs">To pre-order, write to {EMAIL_SHOWN} or send a message to <a href="{IG_URL}">@{IG}</a> on Instagram with the numbers of the teas you want and how many of each.</p>
      </div>
      <p class="slip-fine">The slip writes the email and you send it. A pre-order is a request, not a purchase: we reply with what is available, the total with postage, the dispatch date and how to pay.</p>
      <p class="slip-fine">The email goes to {EMAIL_SHOWN}, from your own mail app. This page sends nothing and keeps nothing.</p>
    </div>
  </div>
</section>

<section class="sec" id="how">
  <header class="sec-head">
    <p class="caps"><span class="n">(3)</span>How it works</p>
    <h2>What happens after you send it.</h2>
  </header>
  <div class="cols">
    <ol class="steps">
      <li><span class="caps">1</span><h3>You send the slip.</h3><p>By email, with your name and address added. An Instagram message works too.</p></li>
      <li><span class="caps">2</span><h3>We reply with the total.</h3><p>What is available, postage to your country, and the dispatch date. Nothing is paid before that.</p></li>
      <li><span class="caps">3</span><h3>You pay, we confirm.</h3><p>By {todo("PayPal or bank transfer")}. The order is made when the payment arrives, and we confirm it by email.</p></li>
      <li><span class="caps">4</span><h3>The tea is posted from France.</h3><p>{todo("dispatch time after payment")}, by {todo("carrier")}, with tracking. To France, Germany and Austria {todo("other countries")}.</p></li>
    </ol>
    <p class="after">You have 14 days after the tea arrives to change your mind. Sealed tea that has been opened cannot be returned. The details are in the <a href="#terms">terms of sale</a>.</p>
  </div>
</section>

<section class="sec" id="prophet">
  <header class="sec-head">
    <p class="caps"><span class="n">(4)</span>The prophet</p>
    <h2>“The prophet himself.”</h2>
  </header>
  <div class="cols">
    <figure class="who-pic"><img src="img/prophet-himself.jpg" alt="Someone with a shaved head drinking from a yellow mug, eyes closed, at a wooden table with a bowl of walnuts" width="720" height="720" loading="lazy" decoding="async">
      <figcaption class="caps"><b>Fig. 1</b><span>As captioned on Instagram</span></figcaption></figure>
    <div class="who-text">
      <p class="big">Javid lives in China and chooses the tea. Matteo, the brother, is in France and posts it.</p>
      <p>{todo("Two or three sentences in the brothers' own words: who Javid is, and the family story.")}</p>
      <p>More of this on <a href="{IG_URL}">Instagram, @{IG}</a>.</p>
    </div>
  </div>
</section>
</div>'''


# =====================================================================
# The legal pages
# =====================================================================
# English drafts written on 17 Dec 2026 in the thread "Set up website, shop and business basics"
# (project file business-setup/legal-pages-draft.md). Not legal advice. French consumers are
# entitled to these in French, so a French version is needed before the password comes off.
COMPANY = (f'{todo("company name")}, EURL with a capital of {todo("amount")} €, registered office {todo("address")}, '
           f'RCS {todo("town")} {todo("SIREN number")}, VAT no. {todo("FR…")}')


def doc(view, label, title, lede, sections):
    body = "".join(f'<section class="doc-sec"><h2>{h}</h2><div>{c}</div></section>' for h, c in sections)
    return f'''
<div class="view" id="v-{view}">
<article class="doc">
  <header class="doc-head"><p class="caps">{label}</p><h1>{title}</h1><p class="lede">{lede}</p></header>
  {body}
</article>
</div>'''


FRENCH_NEEDED = f'English draft. A French version is needed before the site opens to the public {todo("French version")}.'

TERMS = doc("terms", "The small print", "Terms of sale", FRENCH_NEEDED, [
    ("Seller", f"<p>{COMPANY}. Contact: {EMAIL_SHOWN}, Instagram <a href=\"{IG_URL}\">@{IG}</a>. Trading as Prophet Javid.</p>"),
    ("Scope", "<p>These terms apply to every order placed with Prophet Javid by a consumer. Placing an order means accepting them.</p>"),
    ("Products", "<p>Loose and pressed teas, sold in their original packaging. Each tea is shown with its name, origin, net weight and harvest year where known. The only ingredient is tea, with jasmine flower or tangerine peel where the name says so. No known allergens. Photos are real, but colours and leaves vary.</p>"),
    ("Pre-orders", f"<p>A pre-order is a request, not a sale. You fill in the slip on the website, which opens an email to {EMAIL_SHOWN} with your order written out, and you send it. We reply by email with what is available, the total including VAT and postage, the estimated dispatch date and how to pay. The sale is made when you accept that total and we receive payment. We confirm the order by email.</p>"),
    ("Prices", "<p>In euros, including French VAT. Postage is added and shown before you pay. The price that applies is the one confirmed in our reply.</p>"),
    ("Payment", f"<p>By {todo('PayPal or bank transfer')}, in full before dispatch. If payment is not received within {todo('7')} days, the pre-order lapses.</p>"),
    ("Delivery", f"<p>We ship to France, Germany and Austria {todo('other countries')}. Dispatch within {todo('X')} days of payment, or on the date we confirmed. Delivery by {todo('carrier')} with tracking. If delivery is more than 30 days late, you may cancel and be refunded in full.</p>"),
    ("Right of withdrawal", "<p>You may withdraw within 14 days of receiving the order, without giving a reason, using the <a href=\"#withdrawal\">withdrawal form</a> or any clear statement. Return the goods within 14 days at your own cost. We refund the full amount, including the cheapest standard postage, within 14 days of your withdrawal, by the payment method you used, and may wait until the goods are back.</p><p>Exception: sealed tea that has been unsealed after delivery cannot be returned, for health and hygiene reasons (Code de la consommation, art. L221-28, 5°).</p>"),
    ("Damaged or wrong items", f"<p>Tell us within {todo('7')} days with a photo and we replace or refund. The legal guarantee of conformity (Code de la consommation, art. L217-3 and following) and the guarantee against hidden defects (Code civil, art. 1641 and following) apply.</p>"),
    ("Personal data", "<p>See the <a href=\"#privacy\">privacy page</a>.</p>"),
    ("Disputes", f"<p>French law applies. Contact us first. You may also use a consumer mediator: {todo('name and website of the mediator')}. Customers in other EU countries can also use their local courts.</p>"),
])

PRIVACY = doc("privacy", "The small print", "Privacy", FRENCH_NEEDED, [
    ("Who", f"<p>{todo('company name')} (Prophet Javid), {todo('address')}, {EMAIL_SHOWN}, is responsible for your data.</p>"),
    ("This website", "<p>This website collects no personal data, sets no cookies and uses no analytics. The slip is filled in on your own device and is gone when you close the page."
                     + (" The site stores one note in your own browser, to remember that you entered the site password." if GATE else "") + "</p>"),
    ("When you order", "<p>When you order by email or by Instagram message, we use your name, email address, messages, delivery name and address, and the payment details we receive when you pay. We use them only to handle your order, deliver it and keep our accounts.</p>"),
    ("Legal basis", "<p>Performing your order (contract), and our legal duty to keep accounting records.</p>"),
    ("Shared with", f"<p>The carrier {todo('Mondial Relay or La Poste')}, our bank or payment service {todo('PayPal or bank transfer')}, our accountant, our email provider {todo('provider')}, and Meta (Instagram) if you write to us there.</p>"),
    ("Kept for", "<p>Order and invoice records: 10 years (French accounting law). Order emails: with the order records. Other emails and messages: up to 3 years after our last contact.</p>"),
    ("Your rights", f"<p>Access, correction, deletion, restriction, objection and portability. Write to {EMAIL_SHOWN}. You can complain to the CNIL (cnil.fr).</p>"),
])

WITHDRAWAL = doc("withdrawal", "The small print", "Withdrawal form", "Fill this in and send it only if you want to withdraw from your order. " + FRENCH_NEEDED, [
    ("To", f"<p>{todo('company name')}, {todo('address')}, {EMAIL_SHOWN}</p>"),
    ("Notice", "<p>I hereby give notice that I withdraw from my contract for the sale of the following goods:</p>"
               '<div class="form-lines"><p>Ordered on:</p><p>Received on:</p><p>Goods:</p><p>Name:</p><p>Address:</p><p>Date:</p><p>Signature (only if sent on paper):</p></div>'),
])

LEGAL = f'''
<div class="view" id="v-legal">
<article class="doc" lang="fr">
  <header class="doc-head"><p class="caps">The small print</p><h1>Mentions légales</h1>
    <p class="lede" lang="en">A skeleton for an EURL based in France. Fill in the brackets, then have it checked.</p></header>
  <section class="doc-sec"><h2>Éditeur du site</h2><div>
    <dl class="facts">
      <div><dt>Site</dt><dd>{DOMAIN}</dd></div>
      <div><dt>Société</dt><dd>{todo("dénomination sociale")}, EURL au capital de {todo("montant")} €</dd></div>
      <div><dt>Siège social</dt><dd>{todo("adresse du siège")}</dd></div>
      <div><dt>Immatriculation</dt><dd>RCS {todo("ville")} {todo("numéro SIREN")}</dd></div>
      <div><dt>TVA intracommunautaire</dt><dd>{todo("FR + 11 chiffres")}</dd></div>
      <div><dt>Contact</dt><dd>{EMAIL_SHOWN} {todo("téléphone")}</dd></div>
      <div><dt>Directeur de la publication</dt><dd>{todo("Prénom Nom, gérant")}</dd></div>
      <div><dt>Hébergeur</dt><dd>GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis. support.github.com {todo("adresse et contact de l'hébergeur à vérifier")}</dd></div>
    </dl></div></section>
  <section class="doc-sec"><h2>Vente</h2><div>
    <p>Prix en euros, TVA française comprise. Les frais d'envoi sont indiqués avant le paiement. Les conditions de vente, le droit de rétractation et les données personnelles ont chacun leur page : <a href="#terms" lang="en">Terms of sale</a>, <a href="#withdrawal" lang="en">Withdrawal form</a>, <a href="#privacy" lang="en">Privacy</a>.</p>
    <p>Médiateur de la consommation : {todo("nom et site du médiateur")}.</p></div></section>
  <section class="doc-sec"><h2>Étiquetage</h2><div>
    <p>Chaque thé est vendu avec une étiquette dans la langue du pays de livraison : dénomination, origine, poids net, lot, date de durabilité minimale et nos coordonnées. {todo("à valider")}</p></div></section>
</article>
</div>'''

NOT_FOUND = '''
<div class="view on" id="v-404">
<section class="lost">
  <p class="caps">Page not found</p>
  <h1>This page was not foretold.</h1>
  <p>Whatever was here has moved, or it never existed. The teas are still where we left them.</p>
  <a class="btn" href="#teas">See the teas</a>
</section>
</div>'''

# =====================================================================
# Putting the pages together
# =====================================================================
VIEWS = {"home": HOME, "terms": TERMS, "privacy": PRIVACY, "withdrawal": WITHDRAWAL, "legal": LEGAL}
assert list(VIEWS) == list(ROUTES), "every view needs a route, in the same order"

# Title and description of each page on the real site: what search engines and link previews show.
META = {
    "home": ("Prophet Javid: Chinese tea by Javid. Pre-order now",
             "Pressed white teas from Fuding and pu'er from Yunnan, chosen by Javid in China and posted from France. Pick your teas and send the pre-order by email."),
    "terms": ("Terms of sale | Prophet Javid", "How pre-orders, prices, payment, delivery and withdrawal work at Prophet Javid."),
    "privacy": ("Privacy | Prophet Javid", "The website collects nothing. What we use when you order by email, and for how long."),
    "withdrawal": ("Withdrawal form | Prophet Javid", "The form to withdraw from an order within 14 days."),
    "legal": ("Mentions légales | Prophet Javid", "Mentions légales du site prophetjavid.com."),
}

BAR = f'''<a class="caps skip" href="#main">Skip to the page</a>
<header class="bar">
  <nav aria-label="Main"><a class="caps name" href="#home">Prophet Javid</a><a class="caps" href="#teas">Teas <span class="n">({len(TEAS) + len(MORE)})</span></a><a class="caps" href="#how">How it works</a><a class="caps" href="#prophet">The prophet</a></nav>
  <a class="seal" href="#home" aria-label="Prophet Javid, to the top of the pre-order page"><img src="img/javid-seal.jpg" alt="" width="36" height="36"></a>
  <a class="caps bar-r" href="#slip">Pre-order<span class="n" data-count>(0)</span></a>
</header>'''

FOOTER = f'''<footer>
  <div class="foot-say"><p>Pre-orders are open. <a href="#slip">Fill in the slip</a>, or say hello on <a href="{IG_URL}">Instagram</a>.</p></div>
  <div class="foot-cols">
    <div><span class="caps">Prophet Javid</span><span>Tea from China.</span><span>Posted from France.</span></div>
    <div><span class="caps">Write</span><span>{EMAIL_SHOWN}</span><a href="{IG_URL}">Instagram: @{IG}</a></div>
    <div><span class="caps">The small print</span><a href="#terms">Terms of sale</a><a href="#privacy">Privacy</a><a href="#withdrawal">Withdrawal form</a><a href="#legal">Mentions légales</a></div>
    <div><span class="caps">Prices</span><span>Prices include French VAT. Postage is quoted with your order before you pay.</span></div>
  </div>
</footer>
<a class="caps orderbar" href="#slip"><span data-bar>0 teas on the slip</span><span>Send it</span></a>'''

DRAFT_NOTE = '<p class="draft">Draft 2 · prices and wording not final</p>'

# The two fonts every page needs straight away. All fonts are served from fonts/, none from Google.
FONT_PRELOADS = "".join(
    f'<link rel="preload" href="fonts/{f}" as="font" type="font/woff2" crossorigin>\n'
    for f in ("shippori-mincho-400-latin.woff2", "courier-prime-400-latin.woff2"))


# ---------------------------------------------------------------------
# The password page (see GATE at the top)
# ---------------------------------------------------------------------
def gate_norm(password):
    """Forgiving on purpose: capitals, spaces, hyphens, dots and underscores do not matter."""
    return re.sub(r"[\s\-_.]+", "", unicodedata.normalize("NFKC", password).lower())


def gate_check(password, salt=None, rounds=None):
    """The check value for a password: SHA-256 of salt and password, run GATE_ROUNDS times.
    The script in GATE_BODY does exactly the same in the browser and compares the two."""
    digest = hashlib.sha256(f"{salt or GATE_SALT}:{gate_norm(password)}".encode("utf-8")).digest()
    for _ in range((rounds or GATE_ROUNDS) - 1):
        digest = hashlib.sha256(digest).digest()
    return digest.hex()


# Goes in the <head>. The style hides everything but the password box until the page is opened.
# The one-line script opens it straight away for a visitor who already gave the password here.
GATE_HEAD = '''<style>
html:not(.open) body > :not(#gate) { display: none !important; }
html.open #gate { display: none; }
#gate { min-height: 100vh; min-height: 100svh; display: grid; place-items: center; padding: 28px 20px; }
#gate form { width: min(100%, 400px); text-align: center; }
#gate .seal img { width: 88px; height: 88px; margin: 0 auto; }
#gate h1 { margin-top: 22px; font: 400 11px/1.55 var(--mono); letter-spacing: 0.2em; text-transform: uppercase; }
#gate .say { margin-top: 26px; font-size: 23px; line-height: 1.35; text-wrap: balance; }
#gate label { display: block; margin-top: 36px; text-align: left; }
#gate .row { display: flex; margin-top: 8px; }
#gate input { flex: 1; min-width: 0; height: 48px; padding: 2px 14px 0; border: 1px solid var(--ink); border-right: 0; border-radius: 0; background: var(--sheet); font: 400 16px/1 var(--mono); }
#gate .msg { min-height: 1.6em; margin-top: 14px; font: 400 14px/1.6 var(--mono); }
#gate .ig { margin-top: 20px; font-size: 15px; color: var(--ink-2); }
</style>
<script>try{if(localStorage.getItem("pj-gate")==="@@HASH@@")document.documentElement.classList.add("open")}catch(e){}</script>
'''

# Goes first in the <body>. The script checks the password without sending it anywhere,
# remembers a right answer in this browser, and then takes the password box away.
GATE_BODY = '''<div id="gate">
  <form>
    <span class="seal" aria-hidden="true"><img src="img/javid-seal.jpg" alt="" width="88" height="88"></span>
    <h1>Prophet Javid</h1>
    <p class="say">Not open yet. If you have the password, come in.</p>
    <label class="caps" for="gate-pw">Password</label>
    <div class="row">
      <input id="gate-pw" type="password" autocomplete="off" autocapitalize="none" autocorrect="off" spellcheck="false" aria-describedby="gate-msg" required autofocus>
      <button class="btn" type="submit">Come in</button>
    </div>
    <p class="msg" id="gate-msg" role="status"></p>
    <p class="ig">No password? Say hello on Instagram: <a href="@@IG_URL@@">@@@IG@@</a></p>
    <noscript><p>This page needs JavaScript to check the password.</p></noscript>
  </form>
</div>
<script>
(function () {
  var CHECK = "@@HASH@@", SALT = "@@SALT@@", ROUNDS = @@ROUNDS@@;
  var root = document.documentElement, gate = document.getElementById("gate");
  if (root.classList.contains("open")) { gate.parentNode.removeChild(gate); return; }
  var K = [0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
           0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
           0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
           0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
           0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
           0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
           0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
           0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
  function sha256(m) {                       /* bytes in, 32 bytes out */
    var h = [0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19];
    var l = m.length, n = ((l + 8) >> 6) + 1, b = new Uint8Array(n * 64), w = new Int32Array(64), i, j, o;
    b.set(m); b[l] = 0x80;
    b[n * 64 - 4] = (l * 8) >>> 24; b[n * 64 - 3] = (l * 8) >>> 16; b[n * 64 - 2] = (l * 8) >>> 8; b[n * 64 - 1] = l * 8;
    for (i = 0; i < n; i++) {
      for (j = 0; j < 16; j++) { o = i * 64 + j * 4; w[j] = b[o] << 24 | b[o + 1] << 16 | b[o + 2] << 8 | b[o + 3]; }
      for (j = 16; j < 64; j++) {
        var x = w[j - 15], y = w[j - 2];
        w[j] = (w[j - 16] + ((x >>> 7 | x << 25) ^ (x >>> 18 | x << 14) ^ (x >>> 3)) + w[j - 7] + ((y >>> 17 | y << 15) ^ (y >>> 19 | y << 13) ^ (y >>> 10))) | 0;
      }
      var a = h[0], c = h[1], d = h[2], e = h[3], f = h[4], g = h[5], p = h[6], q = h[7];
      for (j = 0; j < 64; j++) {
        var t1 = (q + ((f >>> 6 | f << 26) ^ (f >>> 11 | f << 21) ^ (f >>> 25 | f << 7)) + ((f & g) ^ (~f & p)) + K[j] + w[j]) | 0;
        var t2 = (((a >>> 2 | a << 30) ^ (a >>> 13 | a << 19) ^ (a >>> 22 | a << 10)) + ((a & c) ^ (a & d) ^ (c & d))) | 0;
        q = p; p = g; g = f; f = (e + t1) | 0; e = d; d = c; c = a; a = (t1 + t2) | 0;
      }
      h[0] = (h[0] + a) | 0; h[1] = (h[1] + c) | 0; h[2] = (h[2] + d) | 0; h[3] = (h[3] + e) | 0;
      h[4] = (h[4] + f) | 0; h[5] = (h[5] + g) | 0; h[6] = (h[6] + p) | 0; h[7] = (h[7] + q) | 0;
    }
    var out = new Uint8Array(32);
    for (i = 0; i < 8; i++) { out[i * 4] = h[i] >>> 24; out[i * 4 + 1] = h[i] >>> 16; out[i * 4 + 2] = h[i] >>> 8; out[i * 4 + 3] = h[i]; }
    return out;
  }
  function bytes(s) {
    if (window.TextEncoder) return new TextEncoder().encode(s);
    s = unescape(encodeURIComponent(s));
    var b = new Uint8Array(s.length);
    for (var i = 0; i < s.length; i++) b[i] = s.charCodeAt(i);
    return b;
  }
  function check(password) {
    if (password.normalize) password = password.normalize("NFKC");
    var d = sha256(bytes(SALT + ":" + password.toLowerCase().replace(/[\\s\\-_.]+/g, "")));
    for (var i = 1; i < ROUNDS; i++) d = sha256(d);
    for (var s = "", j = 0; j < 32; j++) s += (d[j] < 16 ? "0" : "") + d[j].toString(16);
    return s;
  }
  var input = document.getElementById("gate-pw"), msg = document.getElementById("gate-msg");
  gate.querySelector("form").addEventListener("submit", function (ev) {
    ev.preventDefault();
    if (check(input.value) === CHECK) {
      try { localStorage.setItem("pj-gate", CHECK); } catch (e) {}
      root.classList.add("open");
      gate.parentNode.removeChild(gate);
      window.scrollTo(0, 0);
    } else {
      msg.textContent = "That is not the one. Try again.";
      input.value = "";
      input.focus();
    }
  });
})();
</script>
'''


def gate_parts():
    """The two pieces of the password page with the current values filled in, or two empty strings."""
    if not GATE:
        return "", ""
    def fill(part):
        return (part.replace("@@HASH@@", GATE_HASH).replace("@@SALT@@", GATE_SALT)
                .replace("@@ROUNDS@@", str(GATE_ROUNDS)).replace("@@IG_URL@@", IG_URL).replace("@@IG@@", IG))
    return fill(GATE_HEAD), fill(GATE_BODY)


def finish(doc):
    """Last touches shared by both outputs."""
    return doc


def open_items():
    """What still has to be settled before the site is final: anything in [brackets] and the draft prices."""
    found = []
    for view, body in VIEWS.items():
        text = html.unescape(re.sub(r"<[^>]+>", " ", body))
        seen = set()
        for m in re.finditer(r"\[[^\]]+\]", text):
            if m.group(0) not in seen:
                seen.add(m.group(0))
                found.append((view, m.group(0)))
    if not PRICES_FINAL:
        found.append(("home", 'prices and sizes are still marked "draft price" (set PRICES_FINAL = True when confirmed)'))
    if not ORDER_EMAIL:
        found.append(("home", "no address for pre-orders yet (ORDER_EMAIL): the email opens with an empty To line"))
    return found


# ---------------------------------------------------------------------
# Output 1: the one-page preview
# ---------------------------------------------------------------------
def preview():
    doc = f'''<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Prophet Javid</title>
<meta name="claude:search" content="Second draft of the Prophet Javid website: a quiet pre-order page for Chinese tea sold by two brothers. White paper, biro-blue type, a handwritten Javid lit by tea light, a Bashō haiku in Japanese, nine numbered teas with plus and minus buttons, and a slip that writes the pre-order as an email. Legal pages for terms of sale, privacy, withdrawal and mentions légales.">
<meta name="description" content="Prophet Javid: Chinese tea chosen by Javid in China and posted from France. Pick your teas and send the pre-order by email.">
{FONT_PRELOADS}<link rel="stylesheet" href="css/site.css">
<script>document.documentElement.classList.add("js")</script>
</head>
<body>
{BAR}
<main id="main" tabindex="-1">
{"".join(VIEWS.values())}
</main>
{FOOTER}
{DRAFT_NOTE}
<script src="js/site.js"></script>
</body>
</html>
'''
    (HERE / "index.html").write_text(finish(doc), encoding="utf-8")
    return len(doc)


# ---------------------------------------------------------------------
# Output 2: the real site, one page per view
# ---------------------------------------------------------------------
def localise(doc, root, view):
    """Turn the preview's #hash links and asset paths into real addresses, starting from `root`."""
    def link(m):
        name = m.group(1)
        if name in ROUTES:
            return f'href="{root}{ROUTES[name]}"'
        if name in ANCHORS and view != "home":       # a place on the pre-order page, seen from another page
            return f'href="{root}#{name}"'
        return m.group(0)
    doc = re.sub(r'href="#([a-z0-9-]+)"', link, doc)
    return re.sub(r'(src|href)="(img|css|js|fonts)/', rf'\1="{root}\2/', doc)


def live_page(title, desc, body, root, view, url=None, draft=False, index=True, extra_head=""):
    canonical = f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">\n' if url else ""
    robots = "" if index else '<meta name="robots" content="noindex">\n'
    gate_head, gate_body = gate_parts()
    body = body.replace('class="view"', 'class="view on"', 1)      # the one view of this page is the one that shows
    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{robots}{canonical}<meta property="og:type" content="website">
<meta property="og:site_name" content="Prophet Javid">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}img/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{root}favicon.ico" sizes="32x32">
<link rel="apple-touch-icon" href="{root}apple-touch-icon.png">
{FONT_PRELOADS}<link rel="stylesheet" href="css/site.css">
{gate_head}{extra_head}</head>
<body>
{gate_body}{BAR}
<main id="main" tabindex="-1">
{body}
</main>
{FOOTER}
{DRAFT_NOTE if draft else ""}
<script src="js/site.js"></script>
</body>
</html>
'''
    return finish(localise(doc, root, view))


def live():
    out = HERE / "docs"
    if out.exists():
        shutil.rmtree(out)          # docs/ only ever holds what this script writes
    todo_list = open_items()
    draft = bool(todo_list)
    about = json.dumps({"@context": "https://schema.org", "@type": "Organization", "name": "Prophet Javid",
                        "url": SITE, "logo": SITE + "apple-touch-icon.png", "sameAs": [IG_URL]}, ensure_ascii=False)
    pages = []
    for view, body in VIEWS.items():
        title, desc = META[view]
        folder = out / ROUTES[view]
        folder.mkdir(parents=True, exist_ok=True)
        page = live_page(title, desc, body, root="../" * ROUTES[view].count("/") or "./", view=view, url=SITE + ROUTES[view],
                         draft=draft, index=not draft and not GATE,
                         extra_head=f'<script type="application/ld+json">{about}</script>\n' if view == "home" else "")
        (folder / "index.html").write_text(page, encoding="utf-8")
        pages.append(page)
    # The page shown for an address that does not exist. It can be served from any depth, so its links start at "/".
    lost = live_page("Page not found | Prophet Javid", "This page does not exist.", NOT_FOUND, root="/", view="404", draft=draft, index=False)
    (out / "404.html").write_text(lost, encoding="utf-8")
    pages.append(lost)
    for folder in ("css", "js", "fonts"):
        shutil.copytree(HERE / folder, out / folder)
    # Only the pictures the pages use, plus the one for link previews. Anything else in img/ stays behind.
    used = set(re.findall(r'img/([A-Za-z0-9._-]+\.(?:jpg|png|svg))', "".join(pages))) | {"og.jpg"}
    (out / "img").mkdir()
    for name in sorted(used):
        shutil.copy2(HERE / "img" / name, out / "img" / name)
    for f in ("favicon.ico", "apple-touch-icon.png"):
        shutil.copy2(HERE / f, out / f)
    # GitHub Pages: the address this folder is served at, and "serve the files as they are".
    (out / "CNAME").write_text(DOMAIN + "\n", encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    urls = "".join(f"  <url><loc>{SITE}{ROUTES[v]}</loc></url>\n" for v in VIEWS)
    (out / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                     f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n', encoding="utf-8")
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n", encoding="utf-8")
    return todo_list


if __name__ == "__main__":
    size = preview()
    todo_list = live()
    print(f"index.html   the one-page preview, {size // 1024} KB")
    print(f"docs/        the real site, {len(VIEWS)} pages plus 404.html, sitemap.xml and robots.txt")
    if todo_list:
        print(f"\nNot final yet: {len(todo_list)} things are still open. Until they are settled, the real pages keep")
        print("the draft tag and tell search engines not to list them.")
        for view, what in todo_list:
            print(f"  {view:12} {what}")
    else:
        print("\nNothing is open. The real pages have no draft tag" + ("." if GATE else " and can be listed by search engines."))
    if GATE:
        print("\nThe password page is ON (GATE = True): every real page asks for the password first and stays")
        print("out of search engines. It is a curtain, not a lock: the pages are still in the files.")
