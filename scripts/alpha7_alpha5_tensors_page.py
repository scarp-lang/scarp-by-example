"""Static, compiler-proven Scarp alpha.5 tensor workshop pages.

All source and output are read from the same files verified by CI. This renderer
does not execute Scarp and never claims that a browser runs the compiler.
"""

from __future__ import annotations

from html import escape

from verify_alpha7_alpha5_tensors import (
    FOLDER, NATIVE, PIN, PROGRAMS, UPSTREAM, VERSION, check_inventory,
)

INDEX = "workshops/alpha7-alpha5-tensors/index.html"
NATIVE_PATH = "workshops/alpha7-alpha5-tensors/native-executable/index.html"
RELEASE = "https://github.com/scarp-lang/scarp/releases/tag/v" + VERSION
REPO = "https://github.com/scarp-lang/scarp-by-example"
ORIGIN = "https://github.com/scarp-lang/scarp/blob/" + PIN + "/examples/"
WORKSHOP_PATH = "tutorials/alpha7-alpha5-tensors/"
LESSONS = {
    "tensor_learning": (
        "Train with tensor gradients",
        "Matrix multiplication, exact shapes, squared loss and SGD.",
        "Compute both elements of the gradient by hand. Why is the loss 36.5?",
        "दोनों weights के gradients हाथ से निकालें। Loss 36.5 क्यों मिलता है?",
    ),
    "tensor_or_network": (
        "Train a two-layer OR network",
        "Tensor concatenation, nonlinear activations and backpropagation.",
        "Why must all gradients use the same parameters before an SGD step?",
        "SGD करने से पहले सभी gradients पुराने parameters से ही क्यों निकालते हैं?",
    ),
    "lifetime_windows": (
        "Snapshot views and lifetimes",
        "Empty and nonempty immutable views over numeric collections.",
        "Why does a zero-width window have length zero but remain valid?",
        "शून्य लंबाई वाला window सुरक्षित क्यों है?",
    ),
    "tensor_shapes": (
        "Tensor shape reasoning",
        "Rank zero, zero-sized axes, reshape, transpose and broadcast.",
        "Predict the four output lines, including every tensor shape.",
        "चारों output पंक्तियों और हर tensor के आकार का अनुमान लगाएँ।",
    ),
    "integer_widths": (
        "Fixed-width unsigned integers",
        "Explicit conversions, eight-bit shifts and a 64-bit boundary.",
        "Why does shifting 129 left by one bit in u8 produce 2?",
        "u8 में 129 को एक बिट बाएँ shift करने पर 2 क्यों मिलता है?",
    ),
}


def lesson_path(name: str) -> str:
    """Use an allowlist: user-controlled paths must not escape the workshop."""
    if name not in LESSONS:
        raise ValueError(f"unknown alpha.5 lesson: {name}")
    return f"workshops/alpha7-alpha5-tensors/{name.replace('_', '-')}/index.html"


def validate() -> None:
    check_inventory()
    if len(LESSONS) != len(PROGRAMS) or set(LESSONS) != set(PROGRAMS):
        raise ValueError("alpha.5 site and executable lesson inventories differ")
    if NATIVE != "native_linux_exit.srp":
        raise ValueError("unexpected standalone native example")


def render_index(page_shell, rel):
    """Bilingual hub that leads to real code rather than generated pseudocode."""
    validate()
    cards = "".join(
        f'<a class="lab-card" href="{escape(rel(INDEX, lesson_path(name)))}">'
        f'<span class="eyebrow">SCARP ALPHA.5</span>'
        f'<h2>{escape(LESSONS[name][0])}</h2><p>{escape(LESSONS[name][1])}</p>'
        '<span class="lab-open">Read and predict →</span></a>'
        for name in PROGRAMS
    )
    native = escape(rel(INDEX, NATIVE_PATH))
    main = f"""<main id="main-content" class="container-wide chapter-page project-page">
<nav class="breadcrumbs" aria-label="Breadcrumb">
<a href="{escape(rel(INDEX, 'index.html'))}">Home</a><span>/</span>
<span aria-current="page">Tensor and gradient workshop</span></nav>
<header class="page-heading"><p class="eyebrow">PUBLISHED SCARP v{VERSION}</p>
<h1>Tensors, gradients, and native entrypoints</h1>
<p class="lead">Five runnable interpreter examples, one Linux native executable,
exact checked outputs, and guided exercises in English and Hindi.</p>
<p>Compiler source: <code>{PIN}</code> ·
<a href="{RELEASE}">Official published prerelease</a></p>
<div class="guide-links">
<a href="{REPO}/blob/main/{WORKSHOP_PATH}README.md">English guide</a>
<a lang="hi" href="{REPO}/blob/main/docs/hi/alpha7-alpha5-tensors.md">हिन्दी गाइड</a>
</div></header>
<section class="run-panel"><h2>How to run the source</h2>
<p>These are static source-backed pages. The website does not execute code in your browser.
Use the published Scarp alpha.5 compiler on your machine.</p>
<pre><code>scarp version
scarp exec tutorials/alpha7-alpha5-tensors/tensor_learning.srp</code></pre>
<p>A successful static verification does not imply correct output; use the
checked-in <code>.stdout</code> fixture to compare every line.</p>
</section>
<section aria-labelledby="lesson-choices"><h2 id="lesson-choices">Five interpreter exercises</h2>
<div class="lab-grid">{cards}</div></section>
<section class="run-panel"><h2>Compile a pure Linux entrypoint</h2>
<p><a href="{native}">Standalone x86-64 example</a> uses a bounded scalar
subset and returns status 45; it does not print a fabricated result.</p>
</section>
<section class="lesson-notes" lang="hi"><h2>हिन्दी में अभ्यास</h2>
<p>पहले उत्तर का अनुमान लगाएँ, फिर प्रकाशित compiler से चलाएँ और
वास्तविक stdout फ़ाइल से मिलाएँ। Tensor को native scalar subset न समझें।</p>
</section></main>"""
    return page_shell(INDEX, "Scarp alpha.5 tensor and gradient workshop",
                      "Published compiler examples with checked outputs and bilingual guidance.",
                      main, "project-layout")


def _nav_links(name, page, rel):
    index = PROGRAMS.index(name)

    def adjacent(delta, label):
        other = index + delta
        if not 0 <= other < len(PROGRAMS):
            return ""
        target = PROGRAMS[other]
        return (f'<a href="{escape(rel(page, lesson_path(target)))}">'
                f'{label}: {escape(LESSONS[target][0])}</a>')

    return (f'<nav class="step-nav" aria-label="Workshop lesson navigation">'
            f'{adjacent(-1, "Previous")}'
            f'<a href="{escape(rel(page, INDEX))}">Workshop overview</a>'
            f'{adjacent(1, "Next")}</nav>')


def render_example(name, page_shell, rel, highlight_scarp):
    """Expose exact checked-in bytes with separate source/output panels."""
    page = lesson_path(name)
    validate()
    title, summary, exercise, hindi = LESSONS[name]
    source = (FOLDER / (name + ".srp")).read_bytes().decode("utf-8")
    output = (FOLDER / (name + ".stdout")).read_bytes().decode("utf-8")
    base = WORKSHOP_PATH + name
    if name + ".srp" in UPSTREAM:
        provenance = (
            f'<p>Unchanged published upstream source: '
            f'<a href="{ORIGIN}{name}.srp">original source</a> · '
            f'<a href="{ORIGIN}{name}.stdout">original output</a> (Apache-2.0).</p>'
        )
    else:
        provenance = (
            '<p>Original Scarp by Example teaching exercise (MIT), '
            'verified by the published compiler.</p>'
        )
    main = f"""<main id="main-content" class="container-wide chapter-page project-page">
<nav class="breadcrumbs" aria-label="Breadcrumb">
<a href="{escape(rel(page, 'index.html'))}">Home</a><span>/</span>
<a href="{escape(rel(page, INDEX))}">Tensor workshop</a><span>/</span>
<span aria-current="page">{escape(title)}</span></nav>
<header class="page-heading"><p class="eyebrow">SCARP v{VERSION}</p>
<h1>{escape(title)}</h1><p class="lead">{escape(summary)}</p>
<p>Published compiler: <a href="{RELEASE}">v{VERSION}</a> · <code>{PIN}</code></p>
{provenance}</header>
<section class="lesson-notes" lang="en"><h2>Predict before running</h2>
<p>{escape(exercise)}</p></section>
<div class="code-grid">
<section class="code-panel" aria-label="Scarp source"><div class="panel-heading">
<h2>{escape(name)}.srp</h2></div>
<pre><code id="scarp-code">{highlight_scarp(source)}</code></pre>
<div class="panel-footer"><a href="{REPO}/blob/main/{base}.srp">Source file</a></div></section>
<section class="code-panel output-panel" aria-label="Expected output">
<div class="panel-heading"><h2>{escape(name)}.stdout</h2></div>
<pre><code id="scarp-output">{escape(output)}</code></pre>
<div class="panel-footer"><a href="{REPO}/blob/main/{base}.stdout">Exact output file</a></div>
</section></div>
<section class="run-panel"><h2>Run locally</h2>
<pre><code>scarp verify {base}.srp
scarp exec {base}.srp</code></pre>
<p>The website does not execute code in your browser. Compare the
interpreter's exact stdout to the fixture above.</p></section>
<section class="lesson-notes" lang="hi"><h2>हिन्दी में अभ्यास</h2>
<p>{escape(hindi)}</p></section>
{_nav_links(name, page, rel)}</main>"""
    return page_shell(page, title, summary, main, "project-layout")


def render_native(page_shell, rel, highlight_scarp):
    """Separate stdout from the process exit contract for a Linux executable."""
    validate()
    page = NATIVE_PATH
    source = (FOLDER / NATIVE).read_bytes().decode("utf-8")
    source_url = REPO + "/blob/main/" + WORKSHOP_PATH + NATIVE
    origin = ORIGIN + NATIVE
    main = f"""<main id="main-content" class="container-wide chapter-page project-page">
<nav class="breadcrumbs" aria-label="Breadcrumb">
<a href="{escape(rel(page, 'index.html'))}">Home</a><span>/</span>
<a href="{escape(rel(page, INDEX))}">Tensor workshop</a><span>/</span>
<span aria-current="page">Native executable</span></nav>
<header class="page-heading"><p class="eyebrow">SCARP v{VERSION} · LINUX x86-64</p>
<h1>Pure functions to a standalone executable</h1>
<p class="lead">The bounded scalar backend emits an ELF64 executable,
not a tensor runtime or an interpreter that prints a result.</p>
<p>Release <a href="{RELEASE}">v{VERSION}</a> · <code>{PIN}</code></p>
<p>Unchanged compiler source: <a href="{origin}">native_linux_exit.srp</a>
(Apache-2.0).</p></header>
<div class="code-grid"><section class="code-panel" aria-label="Scarp source">
<div class="panel-heading"><h2>{NATIVE}</h2></div>
<pre><code id="scarp-code">{highlight_scarp(source)}</code></pre>
<div class="panel-footer"><a href="{source_url}">Source file</a></div></section>
<section class="code-panel output-panel" aria-label="Process exit contract">
<div class="panel-heading"><h2>Process exit status, not stdout</h2></div>
<pre><code id="process-exit">45</code></pre>
<p>Indices 0 through 9 sum to 45. This executable writes no stdout.</p>
</section></div>
<section class="run-panel"><h2>Linux x86-64 only</h2>
<pre><code>scarp native-exe linux-x86_64 1000 4096 \
  tutorials/alpha7-alpha5-tensors/native_linux_exit.srp -o scarp-exit
./scarp-exit
echo $?</code></pre>
<p>The native emitter accepts a bounded pure scalar subset; tensor programs are
not accepted as native programs. The exit status is 45.</p></section>
<section class="lesson-notes" lang="hi"><h2>हिन्दी में अभ्यास</h2>
<p>यह प्रोग्राम stdout नहीं छापता। <code>main</code> का परिणाम process exit status 45 है।
यह सुविधा Linux x86-64 पर उपलब्ध है, अन्य प्लेटफ़ॉर्म पर नहीं।</p></section>
<nav class="step-nav" aria-label="Workshop navigation">
<a href="{escape(rel(page, INDEX))}">Workshop overview</a></nav></main>"""
    return page_shell(page, "Native executable in Scarp alpha.5",
                      "Released compiler's bounded Linux ELF64 scalar entrypoint.",
                      main, "project-layout")
