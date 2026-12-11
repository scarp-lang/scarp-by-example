"""One static numerical precision lesson, validated by its own compiler pin."""

from html import escape

from verify_v008_alpha2_precision import (
    PIN, PROGRAMS, RELEASE, VERSION, WORKSHOP, check_inventory, fixture_text,
)

INDEX = "workshops/v008-alpha2-precision/index.html"
SOURCES = "https://github.com/scarp-lang/scarp-by-example/blob/main"
TUTORIAL = "tutorials/v008-alpha2-precision"


def render_page(page_shell, rel, highlight_scarp):
    check_inventory()
    fixtures = []
    for title, name in zip(("Tiny midpoint ties", "Extremely large finite midpoints"), PROGRAMS,
                           strict=True):
        source = highlight_scarp(fixture_text(WORKSHOP / (name + ".srp")))
        output = escape(fixture_text(WORKSHOP / (name + ".stdout")))
        local = f"{TUTORIAL}/{name}"
        fixtures.append(f"""<section class="lesson-notes" id="{name}"><h2>{escape(title)}</h2>
<div class="code-grid"><section class="code-panel" aria-label="Scarp source">
<div class="panel-heading"><h3>{name}.srp</h3></div><pre><code>{source}</code></pre>
<div class="panel-footer"><a href="{SOURCES}/{local}.srp">Original source file</a></div></section>
<section class="code-panel output-panel" aria-label="Expected output">
<div class="panel-heading"><h3>{name}.stdout</h3></div><pre><code>{output}</code></pre>
<div class="panel-footer"><a href="{SOURCES}/{local}.stdout">Exact stdout file</a></div></section></div>
<div class="commands"><code tabindex="0">scarp verify {local}.srp</code>
<code tabindex="0">scarp exec {local}.srp</code></div></section>""")
    body = f"""<main id="main-content" class="container-wide chapter-page project-page">
<nav class="breadcrumbs" aria-label="Breadcrumb"><a href="{escape(rel(INDEX, "index.html"))}">Home</a>
<span>/</span><span aria-current="page">Median and quantile precision</span></nav>
<header class="page-heading"><p class="eyebrow">OPTIONAL WORKSHOP · PUBLISHED SCARP v{VERSION}</p>
<h1>Median and quantile precision</h1>
<p class="lead">Trace midpoint rounding at the smallest and largest finite scales.</p>
<p>Independent <a href="{RELEASE}">compiler prerelease</a> · pinned source <code>{PIN}</code>.
The numbered course keeps its own older compiler pin.</p>
<div class="guide-links"><a href="{SOURCES}/{TUTORIAL}/README.md">English guide</a>
<a lang="hi" href="{SOURCES}/docs/hi/v008-alpha2-precision.md">हिन्दी गाइड</a></div></header>
<section class="lesson-notes"><h2>Predict before running</h2>
<p>The positive binary64 subnormal unit is 2<sup>−1074</sup>. Its short print form
is <code>5e-324</code>, and two units print as <code>1e-323</code>. These
spellings round-trip; they are not exact decimal identities.</p>
<p>Between 1 and 2 units, the exact midpoint is 1.5 and the even answer is 2.
Between 2 and 3, it is 2.5 and the even answer is still 2.
Quantile rank is <code>fraction × (length − 1)</code> after sorting a copy:
0.25 on a three-value vector is a midpoint too. The original vector is unchanged.</p>
<p>At the opposite scale, averaging two huge finite values can be valid
even if adding them directly would overflow.</p></section>
{"".join(fixtures)}
<section class="run-panel"><h2>Run locally and compare</h2>
<p>The browser displays the verified fixtures; it does not run the language.</p>
<div class="commands"><code tabindex="0">python scripts/verify_v008_alpha2_precision.py --compiler /path/to/scarp --archive /path/to/release.tar.gz</code></div>
<p>The script checks exact stdout and run-time <code>E0034</code> diagnostics.
Try a fraction of 1.25 or an empty vector: static verification accepts the
types, but execution rejects the inputs without committing earlier stdout.</p></section>
<section class="lesson-notes" lang="hi"><h2>हिन्दी में अभ्यास</h2>
<p>1 और 2 subnormal इकाइयों का midpoint 1.5 है: सम विकल्प 2 चुना जाता है।
2 और 3 का midpoint 2.5 भी 2 देता है। पहले परिणाम का अनुमान लगाएँ, फिर
अपने कंप्यूटर पर दोनों उदाहरण चलाकर देखें।</p></section></main>"""
    return page_shell(INDEX, "Median and quantile precision",
                      "A compiler-pinned Scarp prerelease workshop on numerical midpoints.",
                      body, "project-layout")
