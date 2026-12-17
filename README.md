# Prophet Javid: the website

The site for [prophetjavid.com](https://prophetjavid.com). Chinese tea, chosen by Javid in China and posted by Matteo from France. Orders happen on Instagram, [@prophetjavid](https://www.instagram.com/prophetjavid/).

## What is in here

- `build.py`: the whole site in one script. The teas, prices and every sentence are near the top.
- `docs/`: the real site, written by `build.py`. One page per tea, plus the list, the label guide, the Persian tea table, the brothers, how to order and the mentions légales. GitHub Pages publishes this folder.
- `index.html`: a one-page preview of the same content, for looking at a change before it goes out.
- `css/`, `js/`, `img/`, `fonts/`: what both of them use. `build.py` copies them into `docs/`.
- `tools/make_brand_images.py`: draws the browser-tab icon and the link-preview picture. Only needed if the name or colours change.
- `tools/set_password.py`: sets or changes the password of the password page (see below).

## Changing something

1. Edit `build.py` (a price, a tea, a sentence).
2. Run `python3 build.py`. It needs nothing installed beyond Python 3.
3. Commit and push. GitHub Pages republishes `docs/` within a minute or two.

Never edit files inside `docs/` by hand: the next run of `build.py` replaces the folder.

## Draft or final

`build.py` prints a list of what is still open: anything in [brackets], notes to the brothers, draft prices, the portrait. While that list is not empty, every page of the real site carries the "draft" sticker and asks search engines not to list it. When the list is empty, both go away by themselves.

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

## Photos and fonts

The photos are the brothers' own. The three fonts (Instrument Serif, Courier Prime, Reenie Beanie) are open-licensed and served from `fonts/`, not from Google, so no visitor's address is passed to a third party. Their licence is in `fonts/LICENSES.txt`.
