### Data
**Netherlands F3 block, North Sea** — the open facies benchmark of Alaudah et al. (2019): a 3D post-stack
seismic volume with every voxel labelled into six lithostratigraphic units interpreted from the seismic and
26 wells. Volumes are stored as *inline × crossline × time* (255 samples at 4 ms).

| Volume | Inlines × crosslines × samples | Role |
|---|---|---|
| Train | 401 × 701 × 255 | model fitting (inlines 0–330) and validation (inlines 341–400) |
| Test 1 | 200 × 701 × 255 | blind test, south of the training block |
| Test 2 | 601 × 200 × 255 | blind test, east of the training block |

Classes are strongly imbalanced: Lower North Sea makes up ~49% of training voxels, Scruff ~3% and
Zechstein ~1.5%.

### Preprocessing
* **Normalisation** – z-score with mean/std computed on the *training* inlines only, then clipped at ±4σ
  (no test statistics leak into the model).
* **Leak-free validation split** – a contiguous block of inlines (341–400) is held out, separated from the
  training inlines by a 10-inline gap. Neighbouring seismic sections are nearly identical, so the usual random
  section split overstates accuracy.
* **Patch extraction** – random full-depth 256 × 256 windows from both inline and crossline sections
  (depth is padded 255 → 256 and the pad row is ignored by the loss). Full depth is kept because facies are
  depth-ordered and the network needs that vertical context.
* **Augmentation (geologically plausible only)** – left–right flips, amplitude gain (±20%), additive noise and
  horizontal stretching. No vertical flips, because they would invert the stratigraphic order.

### Models (section-based semantic segmentation)
* **Encoder–decoder (no skips)** — the same encoder and decoder as the U-Net, but without skip connections. It
  is similar in spirit to the benchmark's section-based deconvnet. The decoder has to rebuild boundaries from
  the bottleneck alone.
* **U-Net** — the encoder–decoder plus skip connections. Thin layers and sharp contacts survive.
* **Residual U-Net + dilated context** — residual blocks, plus parallel dilated convolutions at the
  bottleneck for a wider lateral receptive field.

### Training and hyperparameter tuning
* AdamW, a 1-epoch linear warm-up, then cosine decay, with gradient clipping.
* Loss = class-weighted cross-entropy (inverse square-root frequency) + 0.5 × soft Dice, to counter the
  class imbalance.
* Every sweep candidate (architecture, loss, learning rate, augmentation on or off) gets the *same*
  budget. Candidates are ranked by validation mIoU, and the winner is retrained for longer. The checkpoint
  is chosen on validation mIoU, never on the test sets.

### Inference
* Fully convolutional: any section width works (it is reflect-padded to a multiple of 16).
* **Test-time augmentation**: softmax averaged with the prediction on the left–right flipped section.
* **3D ensemble**: each voxel appears in one inline and one crossline section. Averaging their probabilities
  removes section-to-section flicker at no training cost.
* The max-probability **confidence map** shows where an interpreter should look twice.

### Metrics (benchmark definitions)
PA (pixel accuracy), class accuracy per facies, MCA (mean class accuracy), FWIU (frequency-weighted
IoU) and mIoU (mean IoU). They are reported for the benchmark's *single-section* protocol (every inline and
crossline section predicted independently) and for the 3D ensemble.

### Limitations
* The labels are an interpretation (wells + seismic), not ground truth. Boundary pixels carry label noise,
  and a ceiling of roughly 95–97% PA is realistic.
* Test 2 contains very little Scruff (0.8% of voxels), so its Scruff scores are noisy.
* Trained on CPU with a small (≈2 M-parameter) network. Wider networks and longer training on a GPU
  would likely add a few more points.
* Single survey: transfer to another basin needs fine-tuning on a few labelled sections.
