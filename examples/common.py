"""Shared downloads, reporting and plot defaults. Run with python -m from examples/."""
import hashlib
import io
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

SOURCES = {
    "credit": ("https://archive.ics.uci.edu/static/public/350/default+of+credit+card+clients.zip",
               "56c885f84457f6680f8438f02bfcdac9579323d8a94465ee5f26e32baa727602"),
    "retention": ("https://archive.ics.uci.edu/static/public/352/online+retail.zip",
                  "f5385cbb54bbebf7196389109c6b0621faab0c304e3702548165e71c84aede8b"),
    "product": ("https://www.kaggle.com/api/v1/datasets/download/yufengsui/mobile-games-ab-testing",
                "fb781c2b94c4e7f6a6aafef632807843888493360aea47de1d2eda1426441a43"),
}
ROOT = Path(__file__).parent
TEAL, BLUE, ORANGE = "#00796b", "#234766", "#c05021"
plt.rcParams.update({"svg.fonttype": "none", "svg.hashsalt": "portfolio",
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#abbcc8", "font.size": 11,
                     "axes.titleweight": "bold", "axes.titlepad": 14,
                     "axes.titlelocation": "left", "text.color": "#172f45",
                     "axes.labelcolor": BLUE, "xtick.color": BLUE, "ytick.color": BLUE})


def load(project):
    url, expected = SOURCES[project]
    path = ROOT / project / "data.zip"
    if path.exists():
        data = path.read_bytes()
    else:
        with urlopen(url, timeout=180) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Unexpected archive for {project}. Check the source and version before using it.")
    if not path.exists():
        path.write_bytes(data)
    with ZipFile(io.BytesIO(data)) as archive:
        member, = archive.namelist()
        raw = io.BytesIO(archive.read(member))
        if project == "product":
            return pd.read_csv(raw)
        return pd.read_excel(raw, header=int(project == "credit"))


def finish(project, fig, tables):
    folder = ROOT / project
    fig.savefig(folder / "figure.svg", bbox_inches="tight", metadata={"Date": None},
                facecolor="white")
    plt.close(fig)
    sections = []
    for title, frame in tables.items():
        sections.append(title + "\n" + frame.to_string(float_format=lambda x: f"{x:.6f}"))
    report = "\n\n".join(sections) + "\n"
    (folder / "results.txt").write_text(report, encoding="utf-8")
    print(report)


def save_plot(project, fig, name):
    """Save a supplementary chart beside the main figure."""
    fig.savefig(ROOT / project / name, bbox_inches="tight",
                metadata={"Date": None}, facecolor="white")
    plt.close(fig)


def plot_area(title, description, height=4.6):
    """One labelled plot per README image, with space for tick labels."""
    fig, ax = plt.subplots(figsize=(8, height))
    fig.subplots_adjust(left=.115, right=.94, bottom=.8/height, top=1-1/height)
    fig.text(.038, 1-.34/height, title, fontsize=17)
    fig.text(.038, 1-.68/height, description, fontsize=11.5, color="#485461")
    ax.set_axisbelow(True)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=7, colors="#384957", labelsize=11.5)
    ax.grid(axis="y", color="#dce2e7", linewidth=.8)
    ax.xaxis.labelpad = 10
    ax.xaxis.label.set_size(12)
    return fig, ax
