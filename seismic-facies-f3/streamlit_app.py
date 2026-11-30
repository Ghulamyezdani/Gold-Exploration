"""F3 Seismic Facies Classifier - interactive prototype.

    streamlit run streamlit_app.py
"""
from __future__ import annotations

import io
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from f3facies.data import CLASS_COLORS, CLASS_NAMES  # noqa: E402
from f3facies.inference import load_checkpoint, predict_sections  # noqa: E402
from f3facies.metrics import RunningConfusion  # noqa: E402
from f3facies.viz import section_panel  # noqa: E402

MODEL = ROOT / "models/final.pt"
DEMO = ROOT / "demo_data"
REPORTS = ROOT / "reports"

st.set_page_config(page_title="F3 Seismic Facies Classifier", page_icon="🪨", layout="wide")


@st.cache_resource(show_spinner="Loading CNN weights...")
def get_model():
    import torch

    torch.set_num_threads(2)
    return load_checkpoint(MODEL)


@st.cache_data
def demo_sections(split: str) -> dict:
    z = np.load(DEMO / f"{split}_sections.npz")
    return {k: z[k] for k in z.files}


@st.cache_data
def demo_volume(split: str) -> dict:
    z = np.load(DEMO / f"{split}_volume_pred.npz")
    return {k: z[k] for k in z.files}


@st.cache_data
def load_json(name: str):
    p = REPORTS / name
    return json.loads(p.read_text()) if p.exists() else None


def legend_html() -> str:
    chips = "".join(
        f'<span style="display:inline-flex;align-items:center;margin:0 14px 6px 0;font-size:0.85rem">'
        f'<span style="width:14px;height:14px;border-radius:3px;background:{c};margin-right:6px"></span>{n}</span>'
        for c, n in zip(CLASS_COLORS, CLASS_NAMES))
    return f"<div>{chips}</div>"


def scores_row(sc: dict) -> None:
    c = st.columns(4)
    c[0].metric("Pixel accuracy", f"{sc['pixel_acc']:.1%}")
    c[1].metric("Mean class accuracy", f"{sc['mean_class_acc']:.1%}")
    c[2].metric("Freq.-weighted IoU", f"{sc['fw_iou']:.3f}")
    c[3].metric("Mean IoU", f"{sc['mean_iou']:.3f}")


def fig_to_png(fig) -> bytes:
    import matplotlib.pyplot as plt

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=120, bbox_inches="tight")
    plt.close(fig)
    return buf.getvalue()


st.title("Seismic Facies Classification — Netherlands F3 Block")
st.caption("Deep-learning (U-Net CNN) interpretation of 6 lithostratigraphic facies from post-stack seismic. "
           "Trained on the F3 facies benchmark (Alaudah et al., 2019); every number below is on the unseen "
           "test volumes.")

if not MODEL.exists():
    st.error("models/final.pt is missing. Train a model first (see README).")
    st.stop()

tab_live, tab_vol, tab_perf, tab_about = st.tabs(
    ["Live inference", "3D volume explorer", "Model performance", "Method"])

# ----------------------------------------------------------------------------------------------------------
with tab_live:
    model, norm, ck = get_model()
    left, right = st.columns([1, 3])
    with left:
        source = st.radio("Seismic section", ["F3 test section", "Upload .npy"], horizontal=True)
        gt = None
        if source == "F3 test section":
            split = st.selectbox("Test volume", ["test1", "test2"],
                                 format_func=lambda s: {"test1": "Test 1 (south of training block)",
                                                        "test2": "Test 2 (east of training block)"}[s])
            secs = demo_sections(split)
            names = [k for k in secs if not k.startswith("label_")]
            name = st.selectbox("Section", names, format_func=lambda k: k.replace("_", " ").title())
            raw, gt = secs[name].astype(np.float32), secs[f"label_{name}"]
        else:
            st.caption("A 2D array (time samples × traces) of post-stack amplitudes, ideally F3-like "
                       "(~255 samples at 4 ms). Amplitudes are rescaled to the training range.")
            up = st.file_uploader("Section .npy", type=["npy"])
            if up is None:
                st.info("Upload a file, or switch to an F3 test section.")
                st.stop()
            raw = np.load(up, allow_pickle=False).astype(np.float32)
            if raw.ndim != 2:
                st.error(f"Expected a 2D array, got shape {raw.shape}.")
                st.stop()
            if st.checkbox("Array is traces × samples (transpose)", value=raw.shape[0] > raw.shape[1]):
                raw = raw.T
            raw = raw / (np.abs(raw).max() + 1e-9)  # the F3 benchmark volumes are scaled to [-1, 1]
        tta = st.checkbox("Test-time augmentation (flip averaging)", value=True)
        show_conf = st.checkbox("Show confidence map", value=True)

    x = norm(raw)
    with st.spinner("Running the CNN..."):
        prob = predict_sections(model, x[None], tta=tta)[0]
    pred, conf = prob.argmax(0), prob.max(0)
    with right:
        if gt is not None:
            cm = RunningConfusion(6)
            cm.update(gt, pred)
            scores_row(cm.scores())
            st.image(fig_to_png(section_panel(x, gt, pred, f"{split} · {name.replace('_', ' ')}",
                                              conf if show_conf else None)), width="stretch")
        else:
            import matplotlib.pyplot as plt

            from f3facies.viz import FACIES_CMAP, facies_legend
            n = 3 if show_conf else 2
            fig, ax = plt.subplots(1, n, figsize=(4 * n, 3.6), sharey=True)
            v = np.percentile(np.abs(x), 99)
            ax[0].imshow(x, cmap="gray", vmin=-v, vmax=v, aspect="auto")
            ax[0].set_title("Seismic amplitude")
            ax[1].imshow(pred, cmap=FACIES_CMAP, vmin=0, vmax=5, aspect="auto", interpolation="nearest")
            ax[1].set_title("CNN facies prediction")
            if show_conf:
                ax[2].imshow(conf, cmap="Blues", vmin=0.3, vmax=1, aspect="auto")
                ax[2].set_title("Confidence")
            facies_legend(fig, bbox_to_anchor=(0.5, -0.06))
            fig.tight_layout(rect=(0, 0.06, 1, 1))
            st.image(fig_to_png(fig), width="stretch")
        frac = np.bincount(pred.ravel(), minlength=6) / pred.size
        df = pd.DataFrame({"Facies": CLASS_NAMES, "Predicted share": frac,
                           "Mean confidence": [float(conf[pred == k].mean()) if (pred == k).any() else np.nan
                                               for k in range(6)]})
        if gt is not None:
            df["True share"] = np.bincount(gt.ravel(), minlength=6) / gt.size
        st.dataframe(df.style.format({c: "{:.1%}" for c in df.columns if c != "Facies"}),
                     hide_index=True, width="stretch")
        st.download_button("Download prediction (.npy)", data=(lambda b: (np.save(b, pred.astype(np.uint8)),
                                                                          b.getvalue())[1])(io.BytesIO()),
                           file_name="facies_prediction.npy")

# ----------------------------------------------------------------------------------------------------------
with tab_vol:
    st.markdown("Pre-computed **3D ensemble** predictions for the complete test volumes: every voxel is "
                "the average of its inline and crossline section predictions (plus flipped copies).")
    c1, c2 = st.columns([1, 3])
    with c1:
        split = st.selectbox("Volume", ["test1", "test2"], key="vol_split")
        vol = demo_volume(split)
        n_il, n_xl, n_t = vol["pred"].shape
        view = st.radio("Slice", ["Inline", "Crossline", "Time slice"])
        if view == "Inline":
            k = st.slider("Inline index", 0, n_il - 1, n_il // 2)
            sl = (k, slice(None), slice(None))
        elif view == "Crossline":
            k = st.slider("Crossline index", 0, n_xl - 1, n_xl // 2)
            sl = (slice(None), k, slice(None))
        else:
            k = st.slider("Time sample", 0, n_t - 1, 150)
            sl = (slice(None), slice(None), k)
    p, g, cf = vol["pred"][sl], vol["labels"][sl], vol["conf"][sl] / 255.0
    if view != "Time slice":
        p, g, cf = p.T, g.T, cf.T
    with c2:
        import matplotlib.pyplot as plt

        from f3facies.viz import ERR, FACIES_CMAP, facies_legend
        from matplotlib.colors import ListedColormap
        fig, ax = plt.subplots(1, 4, figsize=(14, 3.8))
        for a, img, t in [(ax[0], g, "Interpreted facies (label)"), (ax[1], p, "CNN prediction")]:
            a.imshow(img, cmap=FACIES_CMAP, vmin=0, vmax=5, aspect="auto", interpolation="nearest")
            a.set_title(t)
        ax[2].imshow(np.ma.masked_where(g == p, np.ones_like(g)), cmap=ListedColormap([ERR]), aspect="auto",
                     interpolation="nearest")
        ax[2].set_facecolor("#f2f2f2")
        ax[2].set_title(f"Errors ({np.mean(g != p):.1%} of pixels)")
        im = ax[3].imshow(cf, cmap="Blues", vmin=0.3, vmax=1, aspect="auto")
        ax[3].set_title("Confidence")
        fig.colorbar(im, ax=ax[3], fraction=0.046)
        facies_legend(fig, bbox_to_anchor=(0.5, -0.06))
        fig.tight_layout(rect=(0, 0.07, 1, 1))
        st.image(fig_to_png(fig), width="stretch")
        cm = RunningConfusion(6)
        cm.update(g, p)
        scores_row(cm.scores())
        st.caption("Low-confidence zones line up with the errors (mostly facies boundaries and the thin Scruff "
                   "layer), so the confidence map tells an interpreter where to look twice.")

# ----------------------------------------------------------------------------------------------------------
with tab_perf:
    tm = load_json("test_metrics.json")
    if tm is None:
        st.info("reports/test_metrics.json not found.")
    else:
        st.subheader("Test-set results")
        rows = []
        for split in ("test1", "test2", "combined"):
            for proto in ("single", "ensemble"):
                s = tm[split][proto]
                rows.append({"Test set": split, "Protocol": {"single": "Single section (benchmark)",
                                                             "ensemble": "3D ensemble + TTA"}[proto],
                             "PA": s["pixel_acc"], "MCA": s["mean_class_acc"], "FWIU": s["fw_iou"],
                             "mIoU": s["mean_iou"], **{n: a for n, a in zip(CLASS_NAMES, s["class_acc"])}})
        df = pd.DataFrame(rows)
        st.dataframe(df.style.format({c: "{:.3f}" for c in df.columns[2:]}), hide_index=True,
                     width="stretch")
        bench = load_json("benchmark_reference.json")
        if bench:
            st.subheader("Against published baselines (Alaudah et al., 2019; test1 + test2)")
            b = pd.DataFrame(bench["rows"])
            st.dataframe(b.style.format({c: "{:.3f}" for c in ["PA", "MCA", "FWIU"]}, na_rep="—"),
                         hide_index=True, width="stretch")
            st.caption(bench["note"])
        figs = sorted((REPORTS / "figures").glob("*.png"))
        cols = st.columns(2)
        for i, f in enumerate([f for f in figs if not f.name.startswith("section_")]):
            cols[i % 2].image(str(f), width="stretch")
        sw = load_json("sweep_results.json")
        if sw:
            st.subheader("Hyperparameter / architecture sweep (validation block, equal budget)")
            sdf = pd.DataFrame([{"Run": k, "Changes": json.dumps(v["overrides"]), "Params": v["params"],
                                 "Val PA": v["val_pa"], "Val MCA": v["val_mca"], "Val mIoU": v["val_miou"]}
                                for k, v in sw.items()]).sort_values("Val mIoU", ascending=False)
            st.dataframe(sdf.style.format({"Val PA": "{:.3f}", "Val MCA": "{:.3f}", "Val mIoU": "{:.3f}",
                                           "Params": "{:,}"}), hide_index=True, width="stretch")

# ----------------------------------------------------------------------------------------------------------
with tab_about:
    st.markdown(legend_html(), unsafe_allow_html=True)
    st.markdown((ROOT / "docs/method.md").read_text() if (ROOT / "docs/method.md").exists() else "")
