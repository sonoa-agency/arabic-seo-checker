# فحص SEO عربي · Arabic SEO Checker

![مخرج الأداة الحقيقي على sonoa.online](https://github.com/user-attachments/assets/1e90dfcb-1d2a-467b-870a-9b14da28551b)

**Arabic SEO Checker** — a one-page checker for the SEO basics that actually break on Arabic websites: RTL page direction, the `hreflang` / `x-default` pair that links the Arabic and English versions, and title and description length counted in characters. Eight checks, each reported as pass, warn or fail with the measured value.

Run it in the browser with no install: **https://sonoa-agency.github.io/arabic-seo-checker/** — paste a URL or the page source. Or from the command line with Python 3, no dependencies: `python3 seo_check.py https://example.com`

Free, open source, built in-house at Sonoa Agency (Egypt). It reports what is missing on a page; it does not promise rankings.

---

أداة صغيرة تفحص صفحة واحدة وتراجع أساسيات السيو عليها، ومعاها الحاجات اللي بتفرق فعلًا في المواقع العربية: اتجاه الصفحة RTL، وربط العربي بالإنجليزي بـ`hreflang`، وطول العنوان والوصف بالحرف.

فيها نسختين:

- **من المتصفح، بدون تركيب:** — تحط لينك، أو تلصق كود الصفحة، وتطلعلك النتيجة.
- **من سطر الأوامر:** `seo_check.py`، بايثون بدون أي مكتبة خارجية.

## بتفحص إيه

| الفحص | إيه اللي بتقوله |
| --- | --- |
| العنوان | موجود ولا لأ، وطوله بالحرف (المدى المعتاد 15–60) |
| الوصف | `meta description` موجود ولا لأ، وطوله (50–160 حرف) |
| عنوان H1 | واحد بس، ولا مفيش، ولا مكرر |
| الكانونيكال | موجود، لينك كامل، وبيشاور على الصفحة نفسها |
| hreflang | النسخ التانية موجودة، وفيها نسخة إنجليزي، وفيها `x-default` |
| اتجاه الصفحة | صفحة عربي لازم `dir="rtl"`، والإنجليزي `ltr` |
| لغة الصفحة | ` ` مكتوبة صح |
| الأرشفة | الصفحة `noindex` ولا متاحة للبحث |

كل بند بيطلع بنتيجة: **نجح** أو **تحذير** أو **فشل**، ومعه تفصيل بالرقم اللي اتقاس.

## من المتصفح

افتح الرابط، وحط لينك الصفحة، واضغط «افحص الصفحة». بيشتغل على الموبايل زي الكمبيوتر، وبدون تركيب أي حاجة.

**مهم:** معظم المواقع بتمنع المتصفح إنه يقرا صفحة من دومين تاني، وده قيد في المتصفح نفسه (CORS) مش عيب في الأداة. فخانة اللينك بتشتغل مع الصفحات اللي بتسمح بالقراءة بس، ومع الباقي فيه طريقين مضمونين:

- **الفحص الكامل من غير متصفح:** من صفحة [GitHub Actions](https://github.com/sonoa-agency/arabic-seo-checker/actions/workflows/seo-check.yml) اضغط Run workflow، وحط اللينك، والنتيجة بتظهر في صفحة التشغيل وبتتحفظ في `results/latest.json`، والصفحة هنا بتعرض آخر نتيجة محفوظة أول ما تفتح. مجاني، من غير سيرفر، وبيشتغل مع أي موقع.
- **لصق كود الصفحة:** افتح الصفحة، واعمل «عرض المصدر»، والصق الكود في الخانة تحت. بيشتغل مع أي صفحة، بدون وسيط وبدون إنترنت.

## من سطر الأوامر

```bash
python3 seo_check.py https://sonoa.online/
python3 seo_check.py https://sonoa.online/ --json
python3 seo_check.py https://sonoa.online/ --check-alternates
```

محتاج بايثون 3 بس. مفيش `pip install` ولا أي مكتبة خارجية.

| الخيار | بيعمل إيه |
| --- | --- |
| `--json` | المخرج JSON بدل الجدول |
| `--check-alternates` | بيفتح كل نسخة بلغة تانية ويتأكد إنها بتشاور على الصفحة الأصلية |
| `--timeout` | مهلة الطلب بالثواني (افتراضي 15) |
| `--version` | رقم النسخة |

أكواد الخروج: `0` مفيش فشل، `1` فيه فشل، `2` الصفحة ما اتجابتش.

## مثال مخرج حقيقي

صفحة عربي:

```
SEO check - https://sonoa.online/
Checked 2026-12-12 12:21 EET  |  lang=ar  dir=rtl

  PASS   HTTP                 200
  PASS   lang                 ar
  PASS   dir (RTL)            dir="rtl" on <html>
  PASS   title                48 chars - شركة تسويق إلكتروني في الزقازيق ومصر | وكالة صنع
  PASS   title length         48 chars, within 15-60
  PASS   meta description     148 chars
  PASS   description length   148 chars, within 50-160
  PASS   h1                   1 - نصنع حضورك الرقمي نحوّل الزوار لعملاء.
  PASS   canonical            self-referencing - https://sonoa.online/
  PASS   hreflang             3 alternates (ar, en, x-default)
  PASS   hreflang English     en alternate present
  PASS   hreflang x-default   x-default present
  PASS   robots               indexable

13 pass, 0 warn, 0 fail
```

نفس الصفحة بالنسخة الإنجليزية، وفيها تحذير حقيقي:

```
SEO check - https://sonoa.online/en/
Checked 2026-12-12 12:21 EET  |  lang=en  dir=ltr

  PASS   HTTP                 200
  PASS   lang                 en
  PASS   dir                  ltr
  PASS   title                51 chars - Digital Marketing Agency in Zagazig & Egypt | Sonoa
  PASS   title length         51 chars, within 15-60
  PASS   meta description     179 chars
  WARN   description length   179 chars, over 160
  PASS   h1                   1 - We build the digital presence that turns visitors into cu…
  PASS   canonical            self-referencing - https://sonoa.online/en/
  PASS   hreflang             3 alternates (ar, en, x-default)
  PASS   hreflang English     en alternate present
  PASS   hreflang x-default   x-default present
  PASS   robots               indexable

12 pass, 1 warn, 0 fail
```

## حدود الأداة

- بتفحص **صفحة واحدة** في المرة. مش بتزحف الموقع كله.
- مش بتقيس الترتيب في جوجل، ولا سرعة الصفحة، ولا الباك لينكس، ولا المحتوى نفسه.
- الحدود الرقمية (15–60 للعنوان، 50–160 للوصف) إرشادية ومبنية على اللي بتعرضه نتايج البحث، مش قاعدة صارمة.
- النتيجة بتقول إيه الناقص، مش إن الصفحة هتترتب أو مش هتترتب.

## عن صُنع

دي **أداة داخلية** بنيناها في وكالة صُنع وبنستخدمها في مراجعة صفحاتنا وصفحات العملاء قبل التسليم. هي **مش مشروع عميل**، ومفيش فيها أي بيانات عملاء. باقي شغلنا المفتوح على [github.com/sonoa-agency](https://github.com/sonoa-agency)، والموقع: [sonoa.online](https://sonoa.online).

---

# Arabic SEO Checker

![Real output on sonoa.online](https://github.com/user-attachments/assets/1e90dfcb-1d2a-467b-870a-9b14da28551b)

A small tool that checks one page for on-page SEO basics, with the parts that actually matter on Arabic sites: page direction (RTL), linking Arabic and English with `hreflang`, and title and description length counted in characters.

Two versions:

- **In the browser, nothing to install:** — paste a URL, or paste the page source, and read the result.
- **On the command line:** `seo_check.py`, Python with no third-party libraries.

## What it checks

| Check | What it tells you |
| --- | --- |
| Title | present, and its length in characters (15–60 is the usual range) |
| Description | `meta description` present, and its length (50–160 characters) |
| H1 | exactly one, none, or several |
| Canonical | present, absolute, and pointing at the page itself |
| hreflang | other-language versions exist, including English and `x-default` |
| Direction | an Arabic page needs `dir="rtl"`, an English page `ltr` |
| Language | ` ` is set correctly |
| Indexing | the page is not `noindex` |

Every check comes back as **PASS**, **WARN** or **FAIL**, with the number that was measured.

## In the browser

Open the link, paste a page URL, tap check. Works the same on a phone as on a desktop, with nothing to install.

**One thing to know:** most sites block a browser from reading a page on another domain. That is the browser's own rule (CORS), not a flaw in the tool. The URL box therefore only works for pages that allow it, and there are two paths that always work:

- **The full check without a browser:** open the [GitHub Actions](https://github.com/sonoa-agency/arabic-seo-checker/actions/workflows/seo-check.yml) page, press Run workflow, enter the URL. The result appears on the run page and is saved to `results/latest.json`, which this page shows at the top the next time you open it. Free, no server, works on any site.
- **Paste the page source:** open the page, view its source, paste it into the box below. Works on any page, with no proxy and no network.

## On the command line

```bash
python3 seo_check.py https://sonoa.online/
python3 seo_check.py https://sonoa.online/ --json
python3 seo_check.py https://sonoa.online/ --check-alternates
```

Python 3 only. No `pip install`, no dependencies.

| Option | What it does |
| --- | --- |
| `--json` | JSON instead of the table |
| `--check-alternates` | fetches every hreflang alternate and checks it links back to this page |
| `--timeout` | request timeout in seconds (default 15) |
| `--version` | version number |

Exit codes: `0` no failures, `1` at least one failure, `2` the page could not be fetched.

## Real output

An Arabic page:

```
SEO check - https://sonoa.online/
Checked 2026-12-12 12:21 EET  |  lang=ar  dir=rtl

  PASS   HTTP                 200
  PASS   lang                 ar
  PASS   dir (RTL)            dir="rtl" on <html>
  PASS   title                48 chars - شركة تسويق إلكتروني في الزقازيق ومصر | وكالة صنع
  PASS   title length         48 chars, within 15-60
  PASS   meta description     148 chars
  PASS   description length   148 chars, within 50-160
  PASS   h1                   1 - نصنع حضورك الرقمي نحوّل الزوار لعملاء.
  PASS   canonical            self-referencing - https://sonoa.online/
  PASS   hreflang             3 alternates (ar, en, x-default)
  PASS   hreflang English     en alternate present
  PASS   hreflang x-default   x-default present
  PASS   robots               indexable

13 pass, 0 warn, 0 fail
```

The English version of the same page, which has one real warning:

```
SEO check - https://sonoa.online/en/
Checked 2026-12-12 12:21 EET  |  lang=en  dir=ltr

  PASS   HTTP                 200
  PASS   lang                 en
  PASS   dir                  ltr
  PASS   title                51 chars - Digital Marketing Agency in Zagazig & Egypt | Sonoa
  PASS   title length         51 chars, within 15-60
  PASS   meta description     179 chars
  WARN   description length   179 chars, over 160
  PASS   h1                   1 - We build the digital presence that turns visitors into cu…
  PASS   canonical            self-referencing - https://sonoa.online/en/
  PASS   hreflang             3 alternates (ar, en, x-default)
  PASS   hreflang English     en alternate present
  PASS   hreflang x-default   x-default present
  PASS   robots               indexable

12 pass, 1 warn, 0 fail
```

## Limits

- One page per run. It does not crawl a site.
- It does not measure rankings, page speed, backlinks or content quality.
- The numeric ranges (15–60 for titles, 50–160 for descriptions) are guidance based on what search results display, not a hard rule.
- The result tells you what is missing. It does not promise that a page will or will not rank.

## About Sonoa

This is an **in-house tool** we built at Sonoa Agency and use when reviewing our own pages and client pages before delivery. It is **not a client project**, and it contains no client data. Our other public work is on [github.com/sonoa-agency](https://github.com/sonoa-agency); the agency site is [sonoa.online](https://sonoa.online).
