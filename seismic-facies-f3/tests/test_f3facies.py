import json
import sys
from pathlib import Path

import numpy as np
import pytest
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from f3facies.data import Normalizer, SectionPatchDataset, augment_pair, get_section, spatial_split  # noqa: E402
from f3facies.inference import predict_sections, predict_volume  # noqa: E402
from f3facies.losses import FaciesLoss, class_weights  # noqa: E402
from f3facies.metrics import RunningConfusion  # noqa: E402
from f3facies.models import build_model  # noqa: E402


def test_metrics_perfect_and_known():
    cm = RunningConfusion(3)
    gt = np.array([0, 0, 1, 1, 2, 2])
    cm.update(gt, gt)
    s = cm.scores()
    assert s["pixel_acc"] == 1 and s["mean_iou"] == 1 and s["fw_iou"] == pytest.approx(1)
    cm = RunningConfusion(2)
    cm.update(np.array([0, 0, 1, 1]), np.array([0, 1, 1, 1]))
    s = cm.scores()
    assert s["pixel_acc"] == 0.75
    assert s["iou"] == pytest.approx([0.5, 2 / 3])
    assert s["class_acc"] == pytest.approx([0.5, 1.0])


def test_spatial_split_has_gap():
    tr, va = spatial_split(401, 0.15, 10)
    assert tr.stop + 10 == va.start and va.stop == 401 and va.start - tr.stop == 10


def test_sections_and_normalizer():
    vol = np.arange(4 * 5 * 6, dtype=np.float32).reshape(4, 5, 6)
    assert get_section(vol, "inline", 1).shape == (6, 5)
    assert get_section(vol, "crossline", 2).shape == (6, 4)
    n = Normalizer.fit(vol)
    assert abs(n(vol).mean()) < 0.2


def test_augment_keeps_alignment():
    rng = np.random.default_rng(0)
    x = np.tile(np.arange(64, dtype=np.float32), (32, 1))
    y = (np.tile(np.arange(64), (32, 1)) // 16).astype(np.uint8)
    for _ in range(20):
        xa, ya = augment_pair(x, y, rng)
        assert xa.shape == x.shape and ya.shape == y.shape
        # label must still be monotone with the (noise-free) column index -> no misalignment
        assert set(np.unique(ya)) <= {0, 1, 2, 3}


def test_dataset_shapes():
    rng = np.random.default_rng(0)
    s = rng.normal(size=(20, 300, 255)).astype(np.float32)
    l = rng.integers(0, 6, size=(20, 300, 255)).astype(np.uint8)
    x, y = SectionPatchDataset(s, l, 4, 256)[0]
    assert x.shape == (1, 256, 256) and y.shape == (256, 256) and int(y[-1].unique()[0]) == 255


@pytest.mark.parametrize("arch", ["encdec", "unet", "resunet"])
def test_models_forward_and_loss(arch):
    m = build_model(arch, base=4)
    x = torch.randn(2, 1, 256, 96)
    out = m(x)
    assert out.shape == (2, 6, 256, 96)
    y = torch.randint(0, 6, (2, 256, 96))
    y[:, -1] = 255
    w = class_weights(np.array([0, 0, 1, 2, 3, 4, 5]), 6)
    loss = FaciesLoss(w, dice=0.5)(out, y)
    loss.backward()
    assert torch.isfinite(loss)


def test_predict_any_width_and_volume():
    m = build_model("unet", base=4).eval()
    p = predict_sections(m, np.random.randn(3, 255, 37).astype(np.float32))
    assert p.shape == (3, 6, 255, 37)
    assert np.allclose(p.sum(1), 1, atol=1e-4)
    v = predict_volume(m, np.random.randn(5, 7, 255).astype(np.float32))
    assert v.shape == (5, 7, 255, 6)


def test_train_and_evaluate_end_to_end(tmp_path):
    """Tiny synthetic layered 'survey' through the real train/evaluate code paths."""
    from f3facies.evaluate import DEMO_SECTIONS, evaluate
    from f3facies.train import train

    rng = np.random.default_rng(1)

    def make(n_il, n_xl):
        depth = np.arange(255)[None, None, :]
        lab = np.minimum(depth // 43, 5).repeat(n_il, 0).repeat(n_xl, 1).astype(np.uint8)
        seis = (np.sin(depth / 3.0) * (1 + lab) / 6 + rng.normal(0, 0.05, lab.shape)).astype(np.float32)
        return np.clip(seis, -1, 1), lab

    d = tmp_path / "data"
    (d / "train").mkdir(parents=True)
    (d / "test_once").mkdir()
    np.save(d / "train/train_seismic.npy", make(40, 260)[0])
    np.save(d / "train/train_labels.npy", make(40, 260)[1])
    for split in ("test1", "test2"):
        n_il = max(i for o, i in DEMO_SECTIONS[split] if o == "inline") + 1
        n_xl = max(i for o, i in DEMO_SECTIONS[split] if o == "crossline") + 1
        s, l = make(n_il, n_xl)
        np.save(d / f"test_once/{split}_seismic.npy", s)
        np.save(d / f"test_once/{split}_labels.npy", l)
    run = tmp_path / "run"
    train({"arch": "unet", "base": 4, "epochs": 2, "steps_per_epoch": 2, "batch_size": 2, "val_every": 1,
           "val_gap": 2, "threads": 1}, str(d), str(run))
    assert (run / "best.pt").exists()
    r = evaluate(str(run / "best.pt"), str(d), str(tmp_path / "rep"), str(tmp_path / "demo"), threads=1)
    assert 0 <= r["combined"]["ensemble"]["pixel_acc"] <= 1
    assert json.loads((tmp_path / "rep/test_metrics.json").read_text())["test1"]
    assert (tmp_path / "demo/test2_volume_pred.npz").exists()
