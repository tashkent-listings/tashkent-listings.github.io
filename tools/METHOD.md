# Tashkent Expat Listings: how the weekly refresh works

Owner: Louis Train (GitHub account `tashkent-listings`). The site is Google Sites. Each category page there embeds one of these GitHub Pages files by URL, so pushing to `main` updates the live site:

- https://tashkent-listings.github.io/art.html
- https://tashkent-listings.github.io/music.html
- https://tashkent-listings.github.io/theatre.html (Theatre & Film)
- https://tashkent-listings.github.io/dance.html
- https://tashkent-listings.github.io/sport.html
- https://tashkent-listings.github.io/calendar.html (all five categories, day by day)

## The audience rule (most important)

These are expat listings. Every listing must be in English or not depend on language:

- Allowed: ballet and dance, visual art, photography, sport, circus and other visual shows, films in English, and films with no dialogue.
- Music: include instrumental music (classical, organ, jazz, orchestral film-music and tribute concerts), opera (the words aren't meant to be followed), and music sung in English. International acts singing in other languages are fine (e.g. Cheb Mami).
- Music to leave out: Uzbek and Russian-language pop, estrada, rap and rock, including CIS acts singing in Russian. It depends too much on cultural context. Also leave out shows built around a regional celebrity (e.g. a Turkish TV-series actor with an orchestra).
- Plays, comedy, operetta, talks and kids' shows in Russian or Uzbek are excluded unless they have English surtitles.
- Do not list events outside Tashkent. ShowGo carries many regional concerts in Samarkand, Bukhara, Qarshi and Jizzakh, so check the venue.

## Coverage window

- List only events within 30 days of the run date (run date to run date + 30). `build.py` enforces this: set `RUN_DATE` and it drops dates outside the window. Exhibitions are listed while they are open, even if they close after the window.
- Page titles show the window, e.g. "Music · 31 Oct – 30 Nov 2026". The build writes these automatically.
- **Stays on until it has passed (general rule, Louis, 24 Nov 2026).** Once an event is listed, keep it until it has passed: its last date, the end of its run, or an exhibition's closing day. Don't drop it earlier because it sold out (mark it "Sold out"; for one sold-out date of several, write the time as `"19:00 (sold out)"` in `times` and say so in the meta), because fewer dates are on sale for now (keep the run's advertised dates and say in the meta which are on sale), or because a source no longer shows it. Remove it early only if it is cancelled or Louis asks.
- Drop anything that has already happened. Drop exhibitions that have closed. `build.py` does this from `RUN_DATE`, and the calendar hides past days by itself.

## Tickets rule

- Add a new event only if tickets are on sale or an entry price is published. Free entry counts. (Events already listed stay on until they have passed; see above.)
- Leave out anything with tickets TBA, TBC, "coming soon" or no published price.
- Exception: Cinematica's English-language films are listed from their announced start date even before showtimes go on sale (see Cinematica below). `build.py` refuses to build if a price contains TBA, TBC, "soon" or similar.
- Re-check each run whether held-back events have gone on sale, and add them when they have.

## Listings Louis sends

- When Louis sends event details himself (for example a pasted programme), add them even if no ticket site or Afisha lists them. Free entry counts as a published price.
- Keep each one listed until its own date has passed. Don't drop it at a later refresh because the usual sources don't carry it; remove it early only if it is cancelled or Louis asks. The build drops past dates by itself.
- List each event in a programme as its own dated item, so each appears on the calendar on its day.
- If there is no event page to link to, link the card to the venue on Google Maps with `btn="Map"`.
- Current: the festival of contemporary Uzbek composers at the State Conservatory, 24 Nov – 18 Dec 2026, nine free concerts (sent 24 Nov 2026; the `fest(...)` entries in `build.py`).

## Tone

- Describe each listing neutrally. The pages inform; they don't sell.
- State what it is, who performs or made it, the programme, length and age rating, and any practical conditions (language, ticket rules, closures).
- No superlatives or hype ("must-see", "unmissable", "legendary", "don't miss", "world-class"), no exclamation marks, no urging people to book.
- Badges are factual only: language access, "Free", "Few seats left", "Sold out", "Closes …", "New production", age ratings. No promotional badges such as "Big match".
- No subtitle under the page title and no footer note ("Listings checked on…").

## Sources and how to read them

The shell can reach these domains: iticket.uz, *.iticket.uz, showgo.uz, *.afisha.uz, ilkhom.com, cinematica.uz, ccat.uz and t.me (public Telegram channels, added 16 Nov 2026). Use curl or Python for them. Instagram and Facebook can't be reached.

- **iTicket** (Navoi Theatre opera and ballet, the Conservatory, Humo Arena, the Palace of Friendship of Peoples, Turkiston, Panorama, sport):
  - The API moved from v5 to v6 on about 20 Nov 2026; v5 now returns 404.
  - list: `https://api.iticket.uz/en/v6/events?client=web&category_slug={concerts|theaters-tashkent|cultural-events|sport|kids|other-events}&page=N` (events are under `response.events.data`; follow `response.events.next_page_url`)
  - detail: `https://api.iticket.uz/en/v6/events/{category_slug}/{slug}?client=web`. Gives sessions (`session_starts_at` is UTC, add 5 hours for Tashkent), venue coordinates, min/max price, tickets left (`available_tickets_count`; 0 with `public_state` 5 means sold out) and images.
  - Public link: `https://iticket.uz/en/events/{category_slug}/{slug}`. Since the redesign the website returns 200 even for fake slugs, so check each iTicket link through the v6 detail API instead (fake slugs return 404 there).
  - Image: `horizontal_card_url` (800×448). If that is the generic `no-horizontal-card-light.jpg`, use `cover_url` (1400×524). The old `event/facebook/` images now return 403.
- **ShowGo** (arena pop, touring shows, the circus, kinoxona films, flamenco):
  - Event data sits in the server-rendered HTML of `https://showgo.uz/ru` and the category pages `/ru/category/{koserts|detyam|teatrs|razvitie|orkestr-bravo}`. Parse it, or use WebFetch. Since early December 2026 the category pages return the same ~30 "popular" sessions as the homepage, and some live sessions (e.g. the flamenco show) appear on neither; check already-listed ShowGo sessions directly by URL, and use Telegram or Afisha for kinoxona leads.
  - Links: `https://showgo.uz/en/session/{id-slug}`
  - Images: `https://showgo.uz/_next/image?url={urlencoded https://api.showgo.uz/storage/images/<path>}&w=640&q=75`. Never use the originals, which can be 5000px or more.
- **Afisha.uz (RU)**: exhibitions (`/ru/exhibitions`), extra Navoi operas (venue schedule at `/ru/places/teatr-alishera-navoi`), small gigs (`/ru/concerts`) and cinema (`/ru/cinema`). Image is the article's og:image (`…_m.webp`).
  - The listing pages only show the first few cards. For the full window use Afisha's JSON API (found 7 Dec 2026; send `Accept: application/ld+json`): `https://www.afisha.uz/api/event_schedules?startedAt[after]=YYYY-MM-DD&startedAt[before]=YYYY-MM-DD&page=N` for dated events, plus `endedAt[after]=…` for running exhibitions. Each schedule links to `/api/materials/{id}` (title, `content` with prices) and `/api/places/{id}` (address, coordinates). A material's `permalink` is base64; the public URL is `https://www.afisha.uz/ru/{section}{permalink}`, where section is e.g. `concerts`, `exhibitions`, `standup` or `sport`.
  - English-language stand-up appears under `/ru/standup/` (SAHNA club: "Шоу идет на английском языке").
- **Ilkhom Theatre**: the full month is at `https://ilkhom.com/wp-admin/admin-ajax.php?action=wcs_get_events_json&start=YYYY-MM-DD&end=YYYY-MM-DD`. Times are labelled +00:00 but are actually local. Include only shows whose title contains "eng. subs" (English surtitles). Ilkhom concerts, such as IlkhomJazzClub, count as music.
- **Cinematica English-language films** (Tashkent City Mall): Cinematica shows selected films in English. The titles and start dates are posted monthly on Instagram @englishmovieclubuz. Each title then usually plays nightly (19:30 or 20:30) for a week or more, in 2D with no subtitles.
  - Cinematica's API lists the English version as a separate film whose title ends in "(ENG)" or "(ENGLISH)" (found 24 Nov 2026), or under its original English title with "Language: English" in `details` (e.g. *Focker In-Law*, id 1109, next to the Russian-titled dubbed version, 7 Dec 2026). So Instagram isn't needed to find them: check `https://cinematica.uz/api/v1/movies` (now showing) and `https://cinematica.uz/api/v1/movies/soon`. Each film's `date_start` and `date_end` are in `/api/v1/movies/{id}`, and its showtimes and prices in `/api/v1/repertory/movie/{id}/grouped`.
  - List each as an ordinary film at Cinematica. Don't label it "English Movie Club" anywhere (title, badge or placeholder); use the "In English" badge.
  - Use `opens="YYYY-MM-DD"` and `runs_to="YYYY-MM-DD"` (the film's `date_end`) in build.py. The card shows "From [day]" before the opening and "Until [day]" after it, and stays listed until the run ends (a week from opening if `runs_to` is missing). Meta: "English-language screenings in 2D, no subtitles. Showtimes are published a few days before."
  - Link to `https://cinematica.uz/movies/{id}` (the English version's id). The website returns 200 for any id, so check the id through `/api/v1/movies/{id}` (a fake id returns `"result":404`). If Cinematica hasn't listed the film yet, link to the Instagram account.
  - Posters: `file_poster` (horizontal) from `/api/v1/movies/{id}`.
  - Price: the standard-hall range from current sessions (`/api/v1/repertory/movie/{id}/grouped`; ignore the VIP hall). On 31 Oct 2026 this was 35,000–70,000 UZS.
  - If Instagram can't be read, keep the existing cards and flag it in the summary.
- **kinoxona art cinema** (17 Chimkent St): films are shown in the original language with Russian subtitles. Include only English-language films, plus films with no dialogue. The weekly programme is posted on Telegram at t.me/s/kinoxona_tfs ("Программа на неделю", usually Monday); tickets then appear on ShowGo (venue "Кинозал Чимкент, 17"). If ShowGo has nothing yet, check the Telegram post.
- **CCA Tashkent**: `https://ccat.uz/en/programme/...`. Check the homepage for closure notices.
- **Sport**: Pakhtakor, Uzbekistan national team, big tournaments in Tashkent. Use web search; iTicket's sport category has tickets once they're on sale. Pakhtakor's Telegram (t.me/s/pakhtakor_fc, Uzbek Cyrillic) posts fixtures, kick-off times and "чипталар сотувга чиқарилди" (tickets on sale). The Super League runs into late November. Check whether home or away games are in Tashkent: Pakhtakor, Lokomotiv and Bunyodkor all play in the city.

### Telegram channels

Read a public channel at `https://t.me/s/{handle}`; add `?q={word}` to search it (e.g. `?q=English`). Each post has a date. Telegram is a source of leads: confirm the date, time and price on the ticket seller or Afisha, and link there. Use images from the ticket seller or Afisha, not Telegram (its image links may expire). Found on 16 Nov 2026:

- **Film:**
  - `kinoxona_tfs`: kinoxona's weekly programme.
  - `tashkentfimschool`: Tashkent Film School, which runs kinoxona; festivals and special screenings.
  - `moc24`: moc hub, 77 Buyuk Turon; talks and screenings.
  - `nomsizfestival`: experimental film festival at moc hub, in November.
  - `ohtndocumentarycenter`: 139 Documentary Center; screenings and events.
  - `cinemaplexuz`: "English Movies at Cinemaplex", Chigatay mall; occasional English-language screenings, last post April 2026.
  - `Milliy_kino_sanati_saroyi`: Panorama; the daily film schedule states each film's language.
  - `premiercinemauz`: Premier Cinema; weekly schedule.
- **Music and stage:**
  - `gabtuzb`: Navoi Theatre, in Uzbek; announces small-stage concerts a few days ahead.
  - `filarmoniyauz`: State Philharmonic; mostly news.
  - `ilkhomtheatre`: Ilkhom; plays, foyer exhibitions, music evenings.
  - `vmbar`: VM bar gigs; some sung in English.
  - `hangaruz`: Hangar; concerts, screenings, markets.
  - `humanhouse_event`: Human House; weekly programme.
  - `bravo_orchestra`: Bravo Orchestra; tour dates.
- **Art:**
  - `cca_tashkent`: CCA; posts in English.
  - `acdfuz`: Art and Culture Development Foundation.
  - `haqiqiyproject`: Haqiqiy gallery and painting markets.
  - `regenerationartfest`: RE/GENERATION, young artists.
  - `ichkari_tashkent`: ICHKARI museum.
  - `artacademyuz`: Academy of Arts.
  - `acdflibrary_official`: Republican Children's Library.
  - `tamyrart`: Tamyr Art Lab.
  - `tashkent_modernism`: modernism walking tours.
- **Cultural centres:**
  - `ACTashkent`: American Center, in English.
  - `AFtachkent`: Alliance Française.
  - `goetheinstituttaschkent`: Goethe-Institut.
- **Aggregators:**
  - `afishauz` (RU) and `afishauzb` (UZ): Afisha.uz.
  - `iticket_tg`: iTicket new releases.
- **Language-dependent theatres** (only useful for spotting surtitled shows):
  - `gardtuzbekistana`: Russian Drama Theatre.
  - `Muqimiyteatruz`: Muqimiy musical theatre.
  - `drugiezveri`: Drugie Zveri independent theatre.
  - `Uzntk`: puppet theatre.
- **Not on Telegram, or no usable channel:**
  - Cinematica and the English Movie Club: Instagram and Facebook only.
  - Turkiston Palace, State Circus, Conservatory concerts, Tynda Music, Humo Arena and the Operetta Theatre (its channel has been dead since 2021).

## Building

All listing data lives in `tools/build.py` (the ART, MUSIC, THEATRE, DANCE and SPORT lists). Edit the data there. Items can carry dates beyond the window; the build keeps only the dates inside it. When an event's time differs from day to day, give `times={"YYYY-MM-DD": "19:30", ...}` alongside `dates`; the card and the calendar then show each day's own time.

- Write descriptions in plain English, in your own words, and don't copy source text.
- Badges: "In English", "English surtitles", "No dialogue", "Visual show", "Free", "Few seats left" (under about 60 tickets left), "Closes …", "New production".
- An exhibition that is open with no announced closing date (e.g. the Bukhari exhibition at Tashkent City Mall, added 14 Dec 2026): give `ongoing=True` and `from` instead of `until`. The card shows "Open now · closing date not announced", sorts after the dated exhibitions and stays off the calendar. Switch it to `until` once a closing date is published.
- Set `RUN_DATE` to the run date.
- If a category has nothing on sale in the window, leave its list empty: the page then shows a one-line note ("No events with tickets on sale for these dates yet.") instead of an empty grid.
- The calendar page is generated from the same five lists; it needs no data of its own. It shows dated events only: single dates and runs of under a week appear on each day. Exhibitions, longer runs (such as the circus) and Cinematica film runs are left off the calendar on purpose and stay on their own pages. If a long run ever has to be listed by separate `dates`, add `cal=False` to keep it off the calendar.
- Don't use photos of well-known people (e.g. a famous artist on a tribute-concert poster, a band, a film's star); leave `img=None` so the card shows a title card. The page hides days that have passed, so it stays correct between refreshes.
- `python3 tools/build.py live` writes the pages to the repo root, which is what the site shows.
- `python3 tools/build.py preview` writes them to `/preview/` for review.

## Checks before publishing

1. Every event URL returns 200. Fake slugs return 404 on ShowGo and Afisha, so the check is meaningful there; for iTicket, check the slug through the v6 detail API (see above).
2. Every image loads, and none is a generic placeholder. iTicket sometimes replaces an event's images, which makes the old URL return 403, so re-pull the image URLs from the detail API each run.
3. Every listing obeys the audience rule, the 30-day window, the tickets rule and the tone rule.
4. Every date and weekday is correct, with times in Tashkent time.

## Publishing workflow

- **Review period (until 30 Nov 2026):** build to `/preview/`, commit and push, then message Louis with:
  - a short summary of what was added, removed or changed;
  - the preview URLs (`https://tashkent-listings.github.io/preview/music.html` etc., including `preview/calendar.html`).

  Wait for him to reply "publish". Then rebuild with `live`, commit and push.
- **From 1 Dec 2026:** build straight to `live`, commit and push, and send Louis the summary afterwards.
