#!/usr/bin/env python3
"""Builds the Prophet Javid site from the tea data below.

Run:  python3 build.py

It writes two things next to this file:
  index.html   the one-page preview. Every view is in one file and the #hash picks the view.
  docs/        the real site for prophetjavid.com. One page per view, with its own address,
               title and description, plus sitemap.xml, robots.txt and a 404 page.
               GitHub Pages publishes this folder (branch main, folder /docs).

To change a tea, a price or a sentence, edit it below and run the script again.
While anything is still in [brackets] or marked as draft, the real pages keep the "draft"
sticker and ask search engines not to list them. The script prints what is still open.

While GATE is True, every page of the real site first asks for a password (see GATE below).
"""
import hashlib, html, json, pathlib, re, shutil, unicodedata

HERE = pathlib.Path(__file__).parent
e = html.escape

# The site's own address. Matteo bought the domain on 17 Dec 2026.
DOMAIN = "prophetjavid.com"
SITE = f"https://{DOMAIN}/"
# The Instagram account, given by Matteo on 17 Dec 2026. Orders happen there.
IG = "prophetjavid"
IG_URL = f"https://www.instagram.com/{IG}/"
# Set to True once Matteo confirms the prices. It removes the "draft price" notes.
PRICES_FINAL = False
DRAFT_PRICE = "" if PRICES_FINAL else " · draft price"
# The photo of the person in the blanket. Set to True once Matteo has said who it is and that
# they are happy to be on the site. Until then it only shows in the private preview, and it
# stays out of docs/ and out of the public repository (see .gitignore).
PORTRAIT_OK = False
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
    "teas": "teas/",
    "shou-mei": "teas/fuding-shou-mei-white-tea/",
    "moli": "teas/jasmine-white-tea/",
    "chenpi": "teas/chenpi-white-tea/",
    "pu-erh-7571": "teas/ripe-pu-erh-7571/",
    "labels": "chinese-tea-labels/",
    "persian-table": "persian-tea-table/",
    "brothers": "brothers/",
    "order": "order/",
    "legal": "mentions-legales/",
}

WORDMARK = ('<svg class="wordmark" viewBox="0 0 1000 232" role="img" aria-label="Prophet Javid">'
            '<text x="0" y="170" font-size="218" textLength="1000" lengthAdjust="spacingAndGlyphs">Prophet Javid</text></svg>')

# ---- the teas. Words on each card are copied from the brothers' handwritten notebook pages. ----
TEAS = [
    dict(id="shou-mei", no=1, cover=1, family="white", color="#1A1A1A",
         name="Fuding White Tea, Shou Mei", year="2016", zh="福鼎白茶 · 寿眉", maker="Chabajie",
         kind="Aged compressed white tea", origin="Fuding, Fujian", leaf="Fuding Dabai & Dahao",
         weight="30 g · 6 tablets of 5 g", price="€5", per="per 15 g (3 tablets)",
         brew=["95°C", "rinse 1×", "10–15 s", "8+ infusions"],
         card=[("u", "Fuding White Tea – Shou Mei, 2016"), ("u", "Chabajie"), ("p", "Aged compressed white tea"),
               ("p", "Fuding Dabai & Dahao, Fuding, Fujian"), ("p", "30g (6 × 5g tablets)"),
               ("p", "95°C · rinse 1x · 10–15s · 8+ infusions"),
               ("p", "Hay, dried jujube, honey; thick and mellow, faint medicinal depth")],
         taste="Hay, dried jujube, honey.",
         pics=[("shou-mei-card", "The handwritten notebook page for the Shou Mei, next to a glass of it"),
               ("shou-mei-bar", "The pressed white tea bar, scored into squares, on its wrapping paper")],
         de="Weißer Tee, gepresst und gereift (Shou Mei), 2016. Fuding, Fujian, China. 30 g, 6 Stücke à 5 g.",
         fr="Thé blanc compressé et vieilli (Shou Mei), 2016. Fuding, Fujian, Chine. 30 g, 6 tablettes de 5 g."),
    dict(id="moli", no=2, cover=0, family="white", color="#62CDD0",
         name="Moli White Tea (Jasmine)", year="2024", zh="茉莉白茶", maker="Chabajie",
         kind="Compressed scented white tea", origin="Fujian", leaf="Fuding Dabai & jasmine flower",
         weight="30 g tin · 6 tablets of 5 g", price="€6", per="per 15 g (3 tablets)",
         brew=["95°C", "rinse 1×", "10–15 s", "5–6 infusions"],
         card=[("u", "Moli White Tea (Jasmin White)"), ("u", "Chabajie, 2024"), ("p", "Compressed scented white tea"),
               ("p", "Fuding Dabai & jasmin flower, Fujian"), ("p", "30g (6 × 5g tablets)"),
               ("p", "95°C · rinse 1x · 10–15s · 5–6 infusions"), ("p", "Jasmin, honey, soft hay; light and sweet")],
         taste="Jasmin, honey, soft hay.",
         pics=[("moli-card", "The handwritten notebook page for the jasmine white tea, next to a glass of it"),
               ("moli-tin", "A hand holding the turquoise Chabajie tin with its Chinese label"),
               ("moli-bar", "The pressed jasmine white tea bar with dried jasmine flowers on top")],
         de="Weißer Tee mit Jasminblüten, gepresst, 2024. Fujian, China. Dose 30 g, 6 Stücke à 5 g.",
         fr="Thé blanc au jasmin, compressé, 2024. Fujian, Chine. Boîte de 30 g, 6 tablettes de 5 g."),
    dict(id="chenpi", no=3, cover=1, family="white", color="#E0702A",
         name="Chenpi White Tea", year="2016", zh="陈皮白茶", maker="Chabajie",
         kind="Aged white tea & tangerine peel", origin="Fujian", leaf="Fuding Dabai",
         weight="30 g · 6 tablets of 5 g", price="€5", per="per 15 g (3 tablets)",
         brew=["95°C", "rinse 1×", "10–15 s", "6–8 infusions"],
         card=[("u", "Chenpi White Tea – Chabajie, 2016"), ("p", "Aged white tea & tangerine peel"),
               ("p", "Fuding Dabai, Fujian"), ("p", "30g (6 × 5g tablets)"),
               ("p", "95°C · rinse 1x · 10–15s · 6–8 infusions"), ("p", "Dried apricot, honey, wood, citrus peel")],
         taste="Dried apricot, honey, wood, citrus peel.",
         pics=[("chenpi-card", "The handwritten notebook page for the chenpi white tea, next to a glass of it"),
               ("chenpi-bar", "The pressed chenpi white tea bar with one square broken off")],
         de="Gereifter weißer Tee mit Mandarinenschale (Chenpi), 2016. Fujian, China. 30 g, 6 Stücke à 5 g.",
         fr="Thé blanc vieilli à l'écorce de mandarine (chenpi), 2016. Fujian, Chine. 30 g, 6 tablettes de 5 g."),
    dict(id="pu-erh-7571", no=4, cover=0, family="puerh", color="#6B3A1E",
         name="Ripe Pu-erh 7571", year="2021", zh="中茶 · 熟普洱 · 7571", maker="Zhongcha",
         kind="Ripe pu-erh", origin="Yunnan", leaf="Recipe 7571",
         weight="357 g cake", price="€40", per="per cake · €11.20 per 100 g",
         brew=["100°C", "rinse 2×", "5–10 s", "10+ infusions"],
         card=[("u", "7571 – Zhongcha, 2021"), ("p", "Ripe pu'er, Yunnan · 357g cake"),
               ("p", "100°C · rinse 2x · 5–10s · 10+ infusions"), ("p", "Earthy, woody, dark sugar")],
         taste="Earthy, woody, dark sugar.",
         pics=[("puerh-card", "The handwritten notebook page for the 7571, next to a glass of dark amber tea"),
               ("puerh-cake", "The round pu-erh cake, unwrapped, with a tea pick beside it")],
         de="Pu-Erh-Tee, gereift (Shou), Rezeptur 7571, Zhongcha, 2021. Yunnan, China. Fladen 357 g.",
         fr="Thé pu-erh fermenté (shou), recette 7571, Zhongcha, 2021. Yunnan, Chine. Galette de 357 g."),
]
VAULT = [
    dict(no=5, family="white", name="Yunnan White Tea", zh="云南白茶", spec="White tea · Yunnan · 70 g", price="€15", per="per 70 g"),
    dict(no=6, family="puerh", name="Raw Pu-erh 7741", zh="中茶 · 生普洱 · 7741", spec="Raw pu-erh · Zhongcha · 2024 · 357 g cake", price="€30", per="per cake"),
    dict(no=7, family="puerh", name="Raw Pu-erh 7541", zh="中茶 · 生普洱 · 7541", spec="Raw pu-erh · Zhongcha · 2021 · 357 g cake", price="€60", per="per cake"),
    dict(no=8, family="puerh", name="Raw Pu-erh 8921", zh="中茶 · 生普洱 · 8921", spec="Raw pu-erh · Zhongcha · 2007 · 380 g cake", price="€120", per="per cake"),
    dict(no=9, family="puerh", name="Raw Pu-erh, Grade A", zh="中茶 · 生普洱 · 甲级", spec="Raw pu-erh · Zhongcha · 2010 · 380 g cake", price="€120", per="per cake"),
]
BY_ID = {t["id"]: t for t in TEAS}


def tea_card(t):
    tags = "".join(f'<span class="pill">{e(x)}</span>' for x in (t["year"], t["origin"], t["weight"].split(" · ")[0]))
    return f'''<li><a class="prophecy" href="#{t["id"]}">
      <img src="img/{t["pics"][t["cover"]][0]}.jpg" alt="{e(t["pics"][t["cover"]][1])}" loading="lazy" width="1050" height="1400">
      <span class="meta"><span class="name"><small>Prophecy N°{t["no"]}</small>{e(t["name"])}</span>
      <span class="tags">{tags}</span></span></a></li>'''


def cat_row(t):
    return f'''<li data-family="{t["family"]}" data-pic="yes"><a class="row" href="#{t["id"]}">
      <span class="no">({t["no"]})</span>
      <span class="nm"><span class="dot" style="--c:{t["color"]}"></span>{e(t["name"])}<small>{e(t["zh"])} · {e(t["taste"])}</small></span>
      <span class="sp">{e(t["kind"])}<br>{e(t["maker"])} · {e(t["year"])} · {e(t["origin"])}<br>{e(t["weight"])}</span>
      <span class="pr">{e(t["price"])}<small>{e(t["per"])}</small></span>
      <img class="th" src="img/{t["pics"][-1][0]}.jpg" alt="" loading="lazy" width="96" height="96"></a></li>'''


def vault_row(v):
    return f'''<li data-family="{v["family"]}" data-pic="no"><div class="row">
      <span class="no">({v["no"]})</span>
      <span class="nm">{e(v["name"])}<small>{e(v["zh"])}</small></span>
      <span class="sp">{e(v["spec"])}</span>
      <span class="pr">{e(v["price"])}<small>{e(v["per"])}</small></span>
      <span class="th none">portrait<br>pending</span></div></li>'''


def tea_view(i, t):
    prev_t, next_t = TEAS[i - 1], TEAS[(i + 1) % len(TEAS)]
    card = "".join(f'<p><u>{e(x)}</u></p>' if k == "u" else f'<p>{e(x)}</p>' for k, x in t["card"])
    pics = "".join(f'<figure class="photo"><img src="img/{f}.jpg" alt="{e(a)}" loading="lazy" width="1050" height="1400"></figure>' for f, a in t["pics"])
    brew = "".join(f'<span class="pill">{e(b)}</span>' for b in t["brew"])
    return f'''
<section class="view" id="v-{t["id"]}" data-tea>
  <div class="tea">
    <div class="spec">
      <a class="crumb caps" href="#teas">← All the teas</a>
      <p class="caps"><span class="dot" style="--c:{t["color"]}"></span>Prophecy N°{t["no"]}</p>
      <h1 class="grand">{e(t["name"])}, {e(t["year"])}</h1>
      <p class="zh">{e(t["zh"])}</p>
      <dl>
        <div><dt>What</dt><dd>{e(t["kind"])}</dd></div>
        <div><dt>Maker</dt><dd>{e(t["maker"])}</dd></div>
        <div><dt>From</dt><dd>{e(t["origin"])}, China</dd></div>
        <div><dt>Leaf</dt><dd>{e(t["leaf"])}</dd></div>
        <div><dt>Weight</dt><dd>{e(t["weight"])}</dd></div>
      </dl>
      <p class="price">{e(t["price"])}<small>{e(t["per"])}{DRAFT_PRICE}</small></p>
      <a class="btn" href="#order">Order Prophecy N°{t["no"]}</a>
    </div>
    <div class="pics">{pics}</div>
    <div class="side">
      <h2 class="grand">The card, <em>typed up.</em></h2>
      <div class="card">{card}</div>
      <div class="brew" aria-label="How to brew it">{brew}</div>
      <div class="langs">
        <p lang="de"><b>DE</b>{e(t["de"])}</p>
        <p lang="fr"><b>FR</b>{e(t["fr"])}</p>
      </div>
      <div class="next caps">
        <a href="#{prev_t["id"]}">← N°{prev_t["no"]}</a>
        <a href="#{next_t["id"]}">N°{next_t["no"]} {e(next_t["name"])} →</a>
      </div>
    </div>
  </div>
</section>'''


TICK = ["Prophecy N°4: ripe pu-erh 7571", "Every label read aloud", "No web shop. Send a DM",
        "France, Germany, Austria", "Written in blue biro", "One prophet, one brother", "Tea from China, post from France"]
ticker = "".join(f"<span>{e(x)}</span>" for x in TICK * 2)

PICKS = [("Black tea, strong, maybe sugar", "pu-erh-7571"), ("Jasmine tea at the restaurant", "moli"),
         ("Earl Grey", "chenpi"), ("Nothing yet. I'm curious", "shou-mei")]
picks = "".join(
    f'''<li><a href="#{tid}"><span class="if">If you drink</span><span class="q">{e(q)}</span>
    <span class="then"><span class="caps"><span class="dot" style="--c:{BY_ID[tid]["color"]}"></span>Prophecy N°{BY_ID[tid]["no"]}</span>
    <strong>{e(BY_ID[tid]["name"])}</strong>{e(BY_ID[tid]["taste"])}</span></a></li>''' for q, tid in PICKS)

HOME = f'''
<section class="view on" id="v-home">
  <div class="hero">
    <h1 class="sr">Prophet Javid</h1>
    {WORDMARK}
    <p class="hand est">&amp; brother.</p>
    <div class="grid">
      <div class="say">
        <p class="grand">The leaves <em>have been read.</em></p>
        <p class="plain">By Javid, who lives in China and finds the tea. Matteo, the brother, posts it from France and writes every label by hand, because the ones on the tins are in Chinese. So far the prophecy covers France, Germany and Austria.</p>
        <p class="cta"><a class="btn" href="#teas">See the teas</a><a class="btn ghost" href="#order">How to order</a></p>
      </div>
      <figure class="shot">
        <div class="photo tilt-r"><img src="img/shou-mei-card.jpg" alt="A notebook page with handwritten tea notes in blue ink, beside a glass of pale tea on a white sheet" width="1050" height="1400"></div>
        <figcaption class="hand">the prophecies. it's a notebook. →</figcaption>
      </figure>
    </div>
  </div>

  <div class="ticker" aria-hidden="true"><div>{ticker}</div></div>

  <div class="band night">
    <div class="presents"><p class="sr">Prophet Javid presents nine teas from China.</p>
      <div class="row" aria-hidden="true"><span>Prophet Javid</span><span>presents</span></div><div class="row" aria-hidden="true"><span>Nine</span><span>teas</span></div><div class="row" aria-hidden="true"><span>F</span><span>R</span><span>O</span><span>M</span><span>&nbsp;</span><span>C</span><span>H</span><span>I</span><span>N</span><span>A</span></div>
      <p class="sub">Four have had their portrait taken. The other five are waiting their turn.</p></div>
    <ul class="prophecies">{"".join(tea_card(t) for t in TEAS)}</ul>
    <div class="more"><p class="grand">All nine, <em>as foretold.</em></p><a class="btn" href="#teas">Open the list</a></div>
  </div>

  <div class="band accounts">
    <div class="grid">
      <div class="say">
        <h2 class="grand">The prophecy, <em>with a receipt.</em></h2>
        <p>One cake of ripe pu-erh is 357 g. At 5 g a pot that is 71 pots, and each pot gets refilled ten times or more. We typed it up so you can check.</p>
      </div>
      <div class="receipt tilt-r">
        <h3>Prophet Javid<br>Accounts Dept.</h3>
        <hr>
        <dl><dt>Prophecy N°4</dt><dd>Ripe pu-erh 7571</dd><dt>1 cake, 357 g</dt><dd>€ 40.00</dd><dt>per 100 g</dt><dd>€ 11.20</dd><dt>pots per cake (5 g each)</dt><dd>71</dd><dt>infusions per pot</dt><dd>10+</dd></dl>
        <hr>
        <dl class="total"><dt>Per pot</dt><dd>€ 0.56</dd></dl>
        <hr>
        <span class="hand">the accounts dept. is one spreadsheet.</span>
      </div>
    </div>
  </div>

  <div class="band label">
    <div class="grid">
      <figure class="shot">
        <div class="photo tilt-l"><img src="img/moli-tin.jpg" alt="A hand holding a turquoise tea tin with a Chinese label" loading="lazy" width="1050" height="1400"></div>
        <b style="left:59%;top:35.5%">1</b><b style="left:37%;top:45%">2</b><b style="left:60%;top:66%">3</b>
      </figure>
      <div class="say">
        <h2 class="grand">We read the label <em>so you don't have to.</em></h2>
        <ol class="notes">
          <li><span class="n">1</span><span class="zh">茶八戒</span><span>Chá Bājiè. The maker. They print CHABAJIE underneath, which helps.</span></li>
          <li><span class="n">2</span><span class="zh">茉莉白茶</span><span>Mòlì báichá. Jasmine white tea.</span></li>
          <li><span class="n">3</span><span class="zh">净含量 30克</span><span>Net weight 30 g. The small print says 5 g × 6 pieces. You break one off like chocolate.</span></li>
        </ol>
        <a class="btn ghost" href="#labels">Chinese tea, read aloud</a>
      </div>
    </div>
  </div>

  <div class="band pick">
    <h2 class="grand">Tell us what you drink. <br><em>Javid predicts the rest.</em></h2>
    <ul>{picks}</ul>
  </div>

  <div class="band order">
    <h2 class="grand">There is no web shop. <em>There is a DM.</em></h2>
    <ol class="steps">
      <li><span class="num">1</span><strong>Say "tea".</strong>Comment it under any post by <a href="{IG_URL}">@{IG}</a> on Instagram, or send a DM.</li>
      <li><span class="num">2</span><strong>A brother answers.</strong>With what is in stock, the total and the postage. No bots. There are only two of us.</li>
      <li><span class="num">3</span><strong>Pay, then post.</strong>PayPal or bank transfer. We pack it and post it from France.</li>
    </ol>
    <p class="foot"><a class="btn" href="{IG_URL}">Message @{IG}</a><a class="btn ghost" href="#order">The full procedure</a><span class="hand">no bots. two brothers.</span></p>
  </div>

  <div class="band persian">
    <div class="grid">
      <div class="say"><h2 class="grand">The Persian <em>tea table.</em></h2></div>
      <div class="txt">
        <p>In our family tea comes in a small glass, with a sugar cube or a stick of nabat, which is rock sugar with saffron in it. You can see the colour. That is half the point.</p>
        <p>We serve Chinese tea the same way. Nobody has stopped us yet.</p>
        <a class="btn" href="#persian-table">Set the table</a>
      </div>
    </div>
  </div>

  <div class="band bros">
    <div class="grid">
      <figure class="shot"><!--portrait--><div class="photo tilt-l"><img src="img/portrait.jpg" alt="Someone wrapped in a brown blanket, drinking through a metal straw and looking at the camera" loading="lazy" width="720" height="960"><figcaption class="hand">one of us, off duty. (that's mate. we know.)</figcaption></div><!--/portrait--></figure>
      <div class="say">
        <h2 class="grand">A prophet <em>and a brother.</em></h2>
        <ul class="pair">
          <li><span class="who">Javid</span><span><em>The prophet</em>Lives in China. Reads the leaves: finds the tea, tastes it first, writes down what it is.</span></li>
          <li><span class="who">Matteo</span><span><em>The brother</em>Answers the DMs, writes the labels by hand, goes to the post office.</span></li>
        </ul>
        <p>About the name: Javid is the real first name of the brother in China. The prophet part is about tea. Javid says you will like it, and then you do.</p>
        <p><a class="btn ghost" href="#brothers">Meet the brothers</a></p>
      </div>
    </div>
  </div>
</section>'''

TEAS_VIEW = f'''
<section class="view" id="v-teas">
  <div class="page-head">
    <h1 class="grand">The teas, <em>as foretold.</em></h1>
    <p>Nine teas, all from China, all chosen by Javid. Each one gets a number, a notebook page and, eventually, a portrait. Prices are per item as listed.</p>
  </div>
  <div class="filters" role="group" aria-label="Filter the teas">
    <button type="button" data-f="all" aria-pressed="true">All nine</button>
    <button type="button" data-f="white" aria-pressed="false" style="--f:#BFEDEE">White tea</button>
    <button type="button" data-f="puerh" aria-pressed="false" style="--f:#E7C3A4">Pu-erh</button>
    <button type="button" data-f="pic" aria-pressed="false" style="--f:#F3D27F">With a portrait</button>
  </div>
  <ul class="cat" id="cat">{"".join(cat_row(t) for t in TEAS)}{"".join(vault_row(v) for v in VAULT)}</ul>
</section>'''

LABELS = '''
<section class="view" id="v-labels">
  <div class="page-head">
    <a class="crumb caps" href="#home">← Home</a>
    <h1 class="grand">Chinese tea, <em>read aloud.</em></h1>
    <p>Our teas arrive packed and labelled in Chinese. We leave the labels on and translate them here, one word at a time. This page grows with every tin.</p>
  </div>
  <div class="prose">
    <aside><div class="photo tilt-r"><img src="img/moli-tin.jpg" alt="The turquoise Chabajie jasmine white tea tin" loading="lazy" width="1050" height="1400"><figcaption class="hand">exhibit A.</figcaption></div></aside>
    <div>
      <h2>Words on our tins</h2>
      <ul class="gloss">
        <li><span class="zh">白茶</span><span class="py">báichá</span><span>White tea. Picked, withered, dried. Very little else is done to it.</span></li>
        <li><span class="zh">福鼎</span><span class="py">Fúdǐng</span><span>A town in Fujian province. Where our white teas come from.</span></li>
        <li><span class="zh">寿眉</span><span class="py">Shòu Méi</span><span>A white tea made from the bigger, later leaves. Ours was pressed and aged since 2016.</span></li>
        <li><span class="zh">茉莉</span><span class="py">mòlì</span><span>Jasmine. The flowers are laid on the tea so it takes the scent.</span></li>
        <li><span class="zh">陈皮</span><span class="py">chénpí</span><span>Aged tangerine peel.</span></li>
        <li><span class="zh">普洱</span><span class="py">pǔ'ěr</span><span>Pu-erh. Tea from Yunnan, usually pressed into a cake and kept for years.</span></li>
        <li><span class="zh">熟 / 生</span><span class="py">shú / shēng</span><span>Ripe or raw. Ripe pu-erh is dark and ready to drink. Raw is brighter and changes as it ages.</span></li>
        <li><span class="zh">中茶</span><span class="py">Zhōngchá</span><span>The maker of our pu-erh cakes. It is short for China Tea.</span></li>
        <li><span class="zh">甲级</span><span class="py">jiǎ jí</span><span>Grade A.</span></li>
        <li><span class="zh">净含量</span><span class="py">jìng hánliàng</span><span>Net weight.</span></li>
        <li><span class="zh">克</span><span class="py">kè</span><span>Grams. 30克 is 30 g.</span></li>
      </ul>
    </div>
    <div>
      <h2>How to read a pu-erh number</h2>
      <p>Pu-erh cakes are named like bus routes. 7571 is three facts in a row.</p>
      <div class="digits">
        <div><b>75</b>The recipe dates from 1975.</div>
        <div><b>7</b>The grade of leaf used. Lower numbers mean smaller leaves.</div>
        <div><b>1</b>The factory. 1 is Kunming.</div>
      </div>
      <p class="hand" style="margin-top:16px">Javid, check this one before we print it.</p>
    </div>
  </div>
</section>'''

PERSIAN = '''
<section class="view" id="v-persian-table">
  <div class="page-head">
    <a class="crumb caps" href="#home">← Home</a>
    <h1 class="grand">The Persian <em>tea table.</em></h1>
    <p>We sell Chinese tea and we drink it the way we were raised to. Here is the table, piece by piece.</p>
  </div>
  <div class="prose">
    <aside><p class="hand" style="font-size:40px;transform:rotate(-3deg)">photo of our actual table goes here. glass, nabat, the lot.</p></aside>
    <div>
      <h2>The glass</h2>
      <p>Small, clear, no handle. You hold it by the rim. The tea should be the colour of the 7571 in our photos, or you send it back to the kitchen.</p>
    </div>
    <div>
      <h2>Nabat</h2>
      <p>Rock sugar grown on a stick or a string, often yellow from saffron. You stir it in, or you just leave it in the glass and let it do its work.</p>
    </div>
    <div>
      <h2>The sugar cube</h2>
      <p>The other school. The cube goes between your teeth and the tea goes through it. We are both still bad at it.</p>
    </div>
    <div>
      <h2>What we pour</h2>
      <p>Ripe pu-erh is the one that behaves most like the black tea of the Persian table: dark, round, good with sugar. Start with Prophecy N°4.</p>
      <p><a class="btn" href="#pu-erh-7571">Prophecy N°4, ripe pu-erh</a></p>
    </div>
    <div><p class="todo">Draft wording. Matteo and Javid: replace with your own table, your own words.</p></div>
  </div>
</section>'''

BROTHERS = '''
<section class="view" id="v-brothers">
  <div class="page-head">
    <a class="crumb caps" href="#home">← Home</a>
    <h1 class="grand">A prophet <em>and a brother.</em></h1>
    <p>Prophet Javid is two brothers and a notebook. One is in China. One is in France. The tea travels between them.</p>
  </div>
  <div class="prose">
    <aside><!--portrait--><div class="photo tilt-l"><img src="img/portrait.jpg" alt="Someone wrapped in a brown blanket, drinking through a metal straw" loading="lazy" width="720" height="960"><figcaption class="hand">official portrait.</figcaption></div><!--/portrait--></aside>
    <div>
      <h2>Javid, the prophet</h2>
      <p>Lives in China. Finds the tea, tastes it first, writes down what it is and sends over the ones worth the postage.</p>
    </div>
    <div>
      <h2>Matteo, the brother</h2>
      <p>Based in France. The face on Instagram. Answers the DMs, writes every label by hand and queues at the post office.</p>
    </div>
    <div>
      <h2>The name</h2>
      <p>Javid is a real first name and it belongs to the brother in China. The prophet part is about tea: Javid says you will like it, and then you do.</p>
      <p>We are grand about the name and plain about the tea. If a tea is only fine, the notebook says so.</p>
    </div>
    <div>
      <h2>A short glossary</h2>
      <dl class="facts">
        <div><dt>A prophecy</dt><dd>A tea Javid has picked. Numbered in the order they arrived.</dd></div>
        <div><dt>Reading the leaves</dt><dd>Tasting a great deal of tea in China.</dd></div>
        <div><dt>Followers</dt><dd>You, on Instagram. That is just what the button says.</dd></div>
        <div><dt>The accounts dept.</dt><dd>One spreadsheet.</dd></div>
      </dl>
    </div>
    <div><p class="todo">Draft wording. The family story goes here, in your words: where the family is from, how Javid ended up in China, why tea, and where the name Prophet comes from.</p></div>
  </div>
</section>'''

ORDER = f'''
<section class="view" id="v-order">
  <div class="page-head">
    <a class="crumb caps" href="#home">← Home</a>
    <h1 class="grand">How to <em>get the tea.</em></h1>
    <p>Plainly: you message us on Instagram, we tell you the total, you pay, we post it. Everything below is the detail.</p>
    <p class="cta"><a class="btn" href="{IG_URL}">Message @{IG}</a></p>
  </div>
  <div class="prose">
    <aside><p class="hand" style="font-size:40px;transform:rotate(-3deg)">no bots. two brothers. be patient with us.</p></aside>
    <div>
      <h2>The procedure</h2>
      <dl class="facts">
        <div><dt>1. Ask</dt><dd>Comment "tea" under any post, or DM us the prophecy numbers you want. We are <a href="{IG_URL}">@{IG}</a> on Instagram.</dd></div>
        <div><dt>2. Total</dt><dd>We reply with what is in stock, the price and the postage. <span class="todo">Usual reply time: [to set]</span></dd></div>
        <div><dt>3. Pay</dt><dd>PayPal (Goods and Services, so you are covered) or bank transfer. We send the details in the DM.</dd></div>
        <div><dt>4. Post</dt><dd>Packed by hand and posted from France. <span class="todo">[tracked or not, to set]</span></dd></div>
      </dl>
    </div>
    <div>
      <h2>Where we post</h2>
      <dl class="facts">
        <div><dt>France</dt><dd><span class="todo">[postage, days]</span></dd></div>
        <div><dt>Germany, Austria</dt><dd><span class="todo">[postage, days]</span></dd></div>
        <div><dt>Rest of the EU</dt><dd>Ask us. Usually yes.</dd></div>
      </dl>
    </div>
    <div>
      <h2>If something is wrong</h2>
      <p>Tell Matteo. Complaints go to the brother. For orders within the EU you have 14 days after delivery to change your mind and send it back unopened.</p>
      <p><a class="btn ghost" href="#legal">The legal page</a></p>
    </div>
  </div>
</section>'''

LEGAL = f'''
<section class="view" id="v-legal">
  <div class="page-head">
    <a class="crumb caps" href="#home">← Home</a>
    <h1 class="grand">Mentions <em>légales.</em></h1>
    <p>The one page where nobody is allowed to joke. This is a skeleton for an EURL based in France. Fill in the brackets, then have it checked.</p>
  </div>
  <div class="prose" lang="fr">
    <div>
      <h2>Éditeur du site</h2>
      <dl class="facts">
        <div><dt>Site</dt><dd>{DOMAIN}</dd></div>
        <div><dt>Société</dt><dd class="todo">[dénomination sociale], EURL au capital de [montant] €</dd></div>
        <div><dt>Siège social</dt><dd class="todo">[adresse du siège]</dd></div>
        <div><dt>Immatriculation</dt><dd class="todo">RCS [ville] [numéro SIREN]</dd></div>
        <div><dt>TVA</dt><dd class="todo">[numéro de TVA intracommunautaire, ou « TVA non applicable, art. 293 B du CGI » en franchise en base]</dd></div>
        <div><dt>Contact</dt><dd class="todo">[e-mail, téléphone]</dd></div>
        <div><dt>Directeur de la publication</dt><dd class="todo">[Prénom Nom, gérant]</dd></div>
        <div><dt>Hébergeur</dt><dd>GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis. support.github.com <span class="todo">[adresse et contact de l'hébergeur à vérifier]</span></dd></div>
      </dl>
    </div>
    <div>
      <h2>Vente et rétractation</h2>
      <p>Prix en euros. Les frais d'envoi sont indiqués avant le paiement. Vous disposez de 14 jours après réception pour vous rétracter, sans motif. <span class="todo">[adresse de retour, modèle de formulaire, médiateur de la consommation]</span></p>
    </div>
    <div>
      <h2>Données personnelles</h2>
      <p>Nous utilisons votre nom, votre adresse et votre e-mail uniquement pour traiter et expédier votre commande. <span class="todo">[durée de conservation, droits RGPD, contact]</span></p>
    </div>
    <div>
      <h2>Étiquetage</h2>
      <p>Chaque thé est vendu avec une étiquette dans la langue du pays de livraison : dénomination, origine, poids net, lot, date de durabilité minimale et nos coordonnées. <span class="todo">[à valider]</span></p>
    </div>
  </div>
</section>'''

# =====================================================================
# Putting the pages together
# =====================================================================

VIEWS = {"home": HOME, "teas": TEAS_VIEW}
for _i, _t in enumerate(TEAS):
    VIEWS[_t["id"]] = tea_view(_i, _t)
VIEWS.update({"labels": LABELS, "persian-table": PERSIAN, "brothers": BROTHERS, "order": ORDER, "legal": LEGAL})
assert list(VIEWS) == list(ROUTES), "every view needs a route, in the same order"

# Title and description of each page on the real site: what search engines and link previews show.
META = {
    "home": ("Prophet Javid: Chinese tea, chosen by one brother, posted by the other",
             "Chinese tea chosen by Javid in China and posted by his brother from France. Nine teas, every label read aloud. Order by Instagram message."),
    "teas": ("The teas: white tea and pu-erh from China | Prophet Javid",
             "Nine Chinese teas, numbered and priced: pressed white teas from Fujian and pu-erh cakes from Yunnan, each with its handwritten notebook page."),
    "labels": ("Chinese tea labels, read aloud | Prophet Javid",
               "What the Chinese words on a tea tin mean, one at a time, and how to read a pu-erh number such as 7571."),
    "persian-table": ("The Persian tea table | Prophet Javid",
                      "A small glass, a stick of nabat or a sugar cube, and Chinese tea served the Persian way."),
    "brothers": ("The brothers | Prophet Javid",
                 "Prophet Javid is two brothers and a notebook. Javid is in China and finds the tea. Matteo is in France and posts it."),
    "order": ("How to order | Prophet Javid",
              f"There is no web shop. Message @{IG} on Instagram, pay by PayPal or bank transfer, and the tea is posted from France."),
    "legal": ("Mentions légales | Prophet Javid",
              "Mentions légales, conditions de vente, droit de rétractation et données personnelles."),
}
for _t in TEAS:
    META[_t["id"]] = (f'{_t["name"]}, {_t["year"]} | Prophet Javid',
                      f'{_t["kind"]} from {_t["origin"]}, China. {_t["weight"]}. {_t["taste"]} Brewing notes typed up from the handwritten card.')


def bar(current=None):
    def a(view, label):
        cur = ' aria-current="page"' if view == current else ""
        return f'<a href="#{view}"{cur}>{label}</a>'
    return f'''<header class="bar">
  <nav class="left" aria-label="Main">{a("teas", "The teas")}{a("labels", "The label")}{a("persian-table", "The table")}</nav>
  <a class="seal" href="#home" aria-label="Prophet Javid, home">PJ</a>
  <nav class="right" aria-label="More">{a("brothers", "The brothers")}{a("order", "How to order")}</nav>
</header>'''


FOOTER = f'''<footer>
  {WORDMARK}
  <div class="cols">
    <div><a href="#teas">The teas</a><a href="#labels">Chinese tea, read aloud</a><a href="#persian-table">The Persian tea table</a></div>
    <div><a href="#brothers">The brothers</a><a href="#order">How to order and shipping</a><a href="#legal">Mentions légales</a></div>
    <div><span>{DOMAIN}</span><a href="{IG_URL}">Instagram: @{IG}</a><span>Tea from China. Post from France.</span></div>
  </div>
  <p class="fine">Prophet Javid &amp; brother.</p>
</footer>'''

DRAFT_NOTE = '<p class="draft">draft 1. prices and wording not final.</p>'

# The two fonts every page needs straight away. All fonts are served from fonts/, none from Google.
FONT_PRELOADS = "".join(
    f'<link rel="preload" href="fonts/{f}" as="font" type="font/woff2" crossorigin>\n'
    for f in ("instrument-serif-400-latin.woff2", "courier-prime-400-latin.woff2"))

NOT_FOUND = '''
<section class="view on" id="v-404">
  <div class="page-head">
    <a class="crumb caps" href="#home">← Home</a>
    <h1 class="grand">This page <em>was not foretold.</em></h1>
    <p>Whatever was here has moved, or it never existed. The teas are still where we left them.</p>
    <p class="cta"><a class="btn" href="#teas">See the teas</a></p>
  </div>
</section>'''


PORTRAIT_PENDING = '<p class="hand" style="font-size:40px;transform:rotate(-3deg)">official portrait pending. the brothers are shy.</p>'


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
#gate { min-height: 100vh; min-height: 100svh; display: grid; place-items: center; padding: 28px 22px; }
#gate form { width: min(100%, 430px); text-align: center; }
#gate .seal { margin: 0 auto 30px; }
#gate h1 { font-size: 0; }
#gate .wordmark { color: var(--ink); }
#gate p { margin-top: 20px; text-wrap: balance; }
#gate label { display: block; margin-top: 34px; text-align: left; padding-left: 18px; color: var(--ink); }
#gate .row { display: flex; gap: 10px; margin-top: 8px; }
#gate input { flex: 1; min-width: 0; font: inherit; font-size: 16px; padding: 12px 18px 10px; border: 1.5px solid var(--ink); border-radius: 999px; background: #fff; color: var(--text); }
#gate input:focus-visible, #gate .btn:focus-visible { outline: 3px solid var(--saffron); outline-offset: 2px; }
#gate .msg { min-height: 1.55em; margin-top: 14px; color: var(--tea); }
#gate .ig { margin-top: 26px; font-size: 14px; color: var(--muted); }
</style>
<script>try{if(localStorage.getItem("pj-gate")==="@@HASH@@")document.documentElement.classList.add("open")}catch(e){}</script>
'''

# Goes first in the <body>. The script checks the password without sending it anywhere,
# remembers a right answer in this browser, and then takes the password box away.
GATE_BODY = '''<div id="gate">
  <form>
    <span class="seal" aria-hidden="true">PJ</span>
    <h1>@@WORDMARK@@</h1>
    <p>Not open yet. If you have the password, come in.</p>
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
                .replace("@@ROUNDS@@", str(GATE_ROUNDS)).replace("@@WORDMARK@@", WORDMARK)
                .replace("@@IG_URL@@", IG_URL).replace("@@IG@@", IG))
    return fill(GATE_HEAD), fill(GATE_BODY)


def finish(doc, public=False):
    """Last touches shared by both outputs."""
    if public and not PORTRAIT_OK:      # the real site waits for a yes on the portrait
        doc = re.sub(r"<!--portrait-->.*?<!--/portrait-->", PORTRAIT_PENDING, doc, flags=re.S)
    doc = doc.replace("<!--portrait-->", "").replace("<!--/portrait-->", "")
    # mark the Chinese text as Chinese so browsers pick the right glyphs
    return doc.replace('class="zh"', 'class="zh" lang="zh-Hans"')


def open_items():
    """What still has to be settled before the site is final: anything in [brackets], notes to the brothers, draft prices."""
    found = []
    for view, body in VIEWS.items():
        for m in re.finditer(r'<p class="todo">(.*?)</p>', body, re.S):
            note = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", m.group(1)))).strip()
            found.append((view, "note to the brothers: " + note[:70] + ("..." if len(note) > 70 else "")))
        text = html.unescape(re.sub(r"<[^>]+>", " ", body))
        for m in re.finditer(r"\[[^\]]+\]", text):
            found.append((view, m.group(0)))
    if not PRICES_FINAL:
        found.append(("teas", 'prices are still marked "draft price" (set PRICES_FINAL = True when confirmed)'))
    if not PORTRAIT_OK:
        found.append(("brothers", "the portrait photo is held back until Matteo says who it is (PORTRAIT_OK)"))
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
<meta name="claude:search" content="First draft of the Prophet Javid website, a small brand selling Chinese loose tea from an Instagram account. It has a home page, a numbered list of nine teas, a page for each of four teas with photos of handwritten notebook cards, a guide to reading Chinese tea labels, and pages on ordering and legal details. White linen, biro blue, saffron, with a big serif wordmark and typewriter text.">
<meta name="description" content="Prophet Javid: Chinese tea chosen by one brother in China and posted by the other from France. Nine teas, every label read aloud.">
{FONT_PRELOADS}<link rel="stylesheet" href="css/site.css">
<script>document.documentElement.classList.add("js")</script>
</head>
<body>
{bar()}
<main>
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
def localise(doc, root):
    """Turn the preview's #hash links and asset paths into real addresses, starting from `root`."""
    def link(m):
        return f'href="{root}{ROUTES[m.group(1)]}"' if m.group(1) in ROUTES else m.group(0)
    doc = re.sub(r'href="#([a-z0-9-]+)"', link, doc)
    return re.sub(r'(src|href)="(img|css|js|fonts)/', rf'\1="{root}\2/', doc)


def live_page(title, desc, body, root, url=None, current=None, draft=False, index=True, extra_head=""):
    canonical = f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">\n' if url else ""
    robots = "" if index else '<meta name="robots" content="noindex">\n'
    gate_head, gate_body = gate_parts()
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
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{root}apple-touch-icon.png">
{FONT_PRELOADS}<link rel="stylesheet" href="css/site.css">
{gate_head}{extra_head}</head>
<body>
{gate_body}{bar(current)}
<main>
{body}
</main>
{FOOTER}
{DRAFT_NOTE if draft else ""}
<script src="js/site.js"></script>
</body>
</html>
'''
    return finish(localise(doc, root), public=True)


def live():
    out = HERE / "docs"
    if out.exists():
        shutil.rmtree(out)          # docs/ only ever holds what this script writes
    todo = open_items()
    draft = bool(todo)
    about = json.dumps({"@context": "https://schema.org", "@type": "Organization", "name": "Prophet Javid",
                        "url": SITE, "logo": SITE + "apple-touch-icon.png", "sameAs": [IG_URL]}, ensure_ascii=False)
    for view, body in VIEWS.items():
        title, desc = META[view]
        folder = out / ROUTES[view]
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "index.html").write_text(live_page(
            title, desc, body, root="../" * ROUTES[view].count("/") or "./", url=SITE + ROUTES[view],
            current="teas" if view in BY_ID else view, draft=draft, index=not draft and not GATE,
            extra_head=f'<script type="application/ld+json">{about}</script>\n' if view == "home" else ""), encoding="utf-8")
    # The page shown for an address that does not exist. It can be served from any depth, so its links start at "/".
    (out / "404.html").write_text(live_page(
        "Page not found | Prophet Javid", "This page does not exist.", NOT_FOUND, root="/", draft=draft, index=False), encoding="utf-8")
    for folder in ("css", "js", "img", "fonts"):
        shutil.copytree(HERE / folder, out / folder)
    if not PORTRAIT_OK:
        (out / "img" / "portrait.jpg").unlink(missing_ok=True)
    for f in ("favicon.ico", "favicon.svg", "apple-touch-icon.png"):
        shutil.copy2(HERE / f, out / f)
    # GitHub Pages: the address this folder is served at, and "serve the files as they are".
    (out / "CNAME").write_text(DOMAIN + "\n", encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    urls = "".join(f"  <url><loc>{SITE}{ROUTES[v]}</loc></url>\n" for v in VIEWS)
    (out / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                     f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n', encoding="utf-8")
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n", encoding="utf-8")
    return todo


if __name__ == "__main__":
    size = preview()
    todo = live()
    print(f"index.html   the one-page preview, {size // 1024} KB")
    print(f"docs/        the real site, {len(VIEWS)} pages plus 404.html, sitemap.xml and robots.txt")
    if todo:
        print(f"\nNot final yet: {len(todo)} things are still open. Until they are settled, the real pages keep")
        print("the draft sticker and tell search engines not to list them.")
        for view, what in todo:
            print(f"  {view:14} {what}")
    else:
        print("\nNothing is open. The real pages have no draft sticker" + ("." if GATE else " and can be listed by search engines."))
    if GATE:
        print("\nThe password page is ON (GATE = True): every real page asks for the password first and stays")
        print("out of search engines. It is a curtain, not a lock: the pages are still in the files.")
