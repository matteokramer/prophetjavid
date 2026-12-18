# Prophet Javid: the website

The site for [prophetjavid.com](https://prophetjavid.com). Chinese tea, chosen by Javid in China and posted by Matteo from France.

Since 17 Dec 2026 the site is one calm pre-order page. Visitors pick teas with plus and minus, the page writes the order on a slip, and one button opens an email with the order already written, in the visitor's own mail app. A second button copies the order for a message to [@prophetjavid](https://www.instagram.com/prophetjavid/) on Instagram. Nothing is paid on the site, and the site collects nothing.

## What is in here

- `build.py`: the whole site in one script. The teas, the prices and every sentence are near the top.
- `docs/`: the real site, written by `build.py`. The pre-order page, four legal pages (terms of sale, privacy, withdrawal form, mentions légales) and a "page not found" page. GitHub Pages publishes this folder.
- `index.html`: a one-page preview of the same content, for looking at a change before it goes out.
- `css/`, `js/`, `img/`, `fonts/`: what both of them use. `build.py` copies them into `docs/`.
- `tools/make_brand_images.py`: draws the round seal, the browser-tab icon and the link-preview picture from the photo of the handwritten name. Only needed if that photo or the headline changes.
- `tools/set_password.py`: sets or changes the password of the password page (see below).

## Changing something

1. Edit `build.py` (a price, a tea, a sentence).
2. Run `python3 build.py`. It needs nothing installed beyond Python 3.
3. Commit and push. GitHub Pages republishes `docs/` within a minute or two.

Never edit files inside `docs/` by hand: the next run of `build.py` replaces the folder.

## Where pre-orders go

`ORDER_EMAIL` near the top of `build.py` is the address the "Send by email" button writes to. While it is empty, the email still opens with the order written out, but with nobody in the "To" line, and the pages show `[order email address]`. Put the address between the quotes, run `python3 build.py`, push. Use an address that may be shown in public: it appears on the page and in this public repository.

## Draft or final

`build.py` prints a list of what is still open: anything in [brackets], draft prices, the missing order address. While that list is not empty, every page of the real site carries a small "draft" tag and asks search engines not to list it. When the list is empty, both go away by themselves.

The legal pages are English drafts with brackets for the company details. They are not legal advice. French customers are entitled to them in French, so a French version is needed before the password page comes off.

## The password page

While `GATE = True` in `build.py`, every page of the real site first asks for a password and stays out of search engines. Matteo asked for it on 17 Dec 2026, for as long as the site is a draft.

It is a curtain, not a lock. It keeps ordinary visitors out, but the pages are still inside the files, and this repository is public, so anyone who looks at the code can read them. Nothing that has to stay secret should rely on it.

- The password is not written in this repository, only a check value. When typing it, capitals, spaces and hyphens do not matter.
- A browser that has given the right password is not asked again.
- To change it: run `python3 tools/set_password.py`, then `python3 build.py`, then push. Pick a password that is used nowhere else.
- To take the password page off: set `GATE = False` in `build.py`, run `python3 build.py`, push.
- The one-page preview (`index.html`) has no password page.

## How it is published

GitHub Pages, from the `main` branch, folder `/docs`, with the custom domain `prophetjavid.com` (the `docs/CNAME` file). The domain is registered at GoDaddy and its DNS stays there:

| Type | Name | Value |
|---|---|---|
| A | @ | 185.199.108.153 |
| A | @ | 185.199.109.153 |
| A | @ | 185.199.110.153 |
| A | @ | 185.199.111.153 |
| CNAME | www | matteokramer.github.io |

## Whose words and pictures

- The photos are the brothers' own: the tea photos and the notebook pages, the name "Javid" in blue biro lit through a glass of tea (the Instagram profile picture), and "The prophet himself" (an Instagram post). No stock photos and no AI pictures.
- The tea descriptions and brewing notes, "Who wants tea?" and "The prophet himself" are the brothers' own words, from their Instagram posts.
- The haiku is Bashō's, written in the 1600s, so it is free to use. The page shows it in Japanese with its reading and a plain line of English. The English in the Instagram bio ("A monk sips morning tea...") is Robert Hass's translation from 1994, which is still in copyright, so the site does not copy it. To use it, ask the publisher and credit the translator.
- Every other sentence is a plain draft for the brothers to rewrite in their own voice.

## Look

One paper colour, one ink (the blue of the biro in the notebook), and amber only where the tea light is. Each tea has one small colour dot, named after the folders the photos came from: black, blue, orange, pu'er. Two fonts, both open-licensed and served from `fonts/`, not from Google, so no visitor's address is passed to a third party: Shippori Mincho for words and Courier Prime for the small labels. Their licences are in `fonts/LICENSES.txt`. Handwriting only appears in the photos, never as a font.

## The earlier site

Until 17 Dec 2026 this was a larger catalogue site: one page per tea, a label guide, a Persian tea table, a page about the brothers. It is still in this repository's history, at commit `44705b7`.
