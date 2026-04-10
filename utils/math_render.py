"""Render LaTeX math ($...$) to images for embedding in Word/PDF."""
import io
import re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# Regex to find $...$ (non-greedy, single-line math)
MATH_RE = re.compile(r"\$(.+?)\$")


def has_math(text: str) -> bool:
    return bool(MATH_RE.search(text))


def render_math_line(text: str, fontsize: int = 13, dpi: int = 150) -> io.BytesIO:
    """Render a full line (mixed text + $...$) as a PNG image.

    matplotlib's mathtext engine handles inline LaTeX without a TeX install.
    """
    # Convert $...$ to matplotlib-style math
    # matplotlib expects raw $...$ which it already supports
    fig, ax = plt.subplots(figsize=(7.5, 0.6))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.text(
        0, 0.5, text,
        fontsize=fontsize,
        verticalalignment="center",
        wrap=True,
    )
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", dpi=dpi,
                transparent=False, facecolor="white", pad_inches=0.05)
    plt.close(fig)
    buf.seek(0)
    return buf


def split_paragraphs(text: str) -> list[str]:
    """Split text into paragraphs (by blank lines or newlines)."""
    lines = text.strip().split("\n")
    return [line.strip() for line in lines if line.strip()]
