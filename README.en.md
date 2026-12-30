---
license: cc-by-nc-4.0
language:
  - zh
base_model: InternLM/Intern-Decision
pipeline_tag: text-classification
tags:
  - chinese
  - legal
  - crime-detection
  - decision-model
---

# CaseJudge-Decision-4B

English | [简体中文](README.md) · **v0.9.0 preview**

![License: CC BY-NC 4.0](https://img.shields.io/badge/license-CC%20BY--NC%204.0-lightgrey) ![Params: 4B](https://img.shields.io/badge/params-4B-blue) ![CPU](https://img.shields.io/badge/CPU-GGUF%20Q8-green)

Downloads & mirrors: [Hugging Face](https://huggingface.co/amberhan12/CaseJudge-Decision-4B) · [ModelScope](https://modelscope.cn/models/amberhan/CaseJudge-Decision-4B)

**4B parameters, CPU-class deployment, first-line screening for Chinese crime-case text.**

**v0.9.0 preview.** Given a case description and a judgment question, the model directly outputs a probability for each option: a 3-way risk level and a 17-way crime category. Decision thresholds can be tuned to trade off miss rate against false alarms for your workflow.

Companion precision model: [CaseJudge-Qwen4-35B-A3B-LoRA](https://huggingface.co/amberhan12/CaseJudge-Qwen4-35B-A3B-LoRA) (35B, outputs evidence and reasoning). This model handles first-line screening; hard cases escalate to CaseJudge for precision assessment. Together they form a complete assessment pipeline — download both and try them.

> Community fine-tune, not affiliated with the base-model team. Output is an assessment aid, not legal advice; important cases require human review.

## Highlights

- **Runs on CPU-class hardware**. 4B parameters for local and intranet environments without a discrete GPU; GGUF Q8 quantized weights (compressed, about 4.17GB) run on CPU: load and probability readout verified on a 4-core CPU (fraud sample: suspected_crime 0.987 / fraud 0.993), and Ollama import/run verified.
- **Overall accuracy up 4.7 percentage points**. On the same 800-item general evaluation set, accuracy rose from 0.841 to 0.888 and miss rate fell from 0.130 to 0.098.
- **Crime-category recognition up 9.3 percentage points**. Category accuracy on the general evaluation set rose from 0.746 to 0.839.
- **0.882 accuracy on held-out items**. The 500 held-out items (never used in training) were evaluated once after training; overall miss rate 0.061.
- **Fraud-set miss rate down to 0.120**. Down 5.6 percentage points from 0.176 for Sage-Decision-1.5-4B (not fine-tuned). The fraud subset of the general evaluation set has not yet met its target.
- **Stable under question deletion (removing one judgment question does not change the conclusion)**. After fine-tuning, the miss-rate difference between the deleted-question and standard formats is 0, versus 7.5 percentage points for Sage-Decision-1.5-4B (not fine-tuned).
- **Fixed options, probability output**. Both risk level and crime category return a probability per option, easy to consume programmatically, threshold, and tier.

## Model Details

| Item | Value |
|---|---|
| Model name | CaseJudge-Decision-4B |
| Current version | v0.9.0 preview |
| Parameters | 4B |
| Direct base | Sage-Decision-1.5-4B (InternLM/Intern-Decision) |
| Architecture | Qwen3.5-4B |
| Fine-tuning | LoRA (lightweight fine-tuning, r=16) |
| Release form | Full weights (4B) |
| Task | 3-way risk level, 17-way crime category |
| Input language | Chinese case text; questions and options use English enums |
| Legal scope | Chinese case assessment under mainland China law |
| Base license | Apache-2.0 |
| This model's weights license | CC BY-NC 4.0 (non-commercial) |
| Context | Base config max_position_embeddings 262,144; this release is fine-tuned and evaluated on short text — split very long text and assess segment by segment |
| Files | bf16 shards `model-language-0001/0002`, `model-vision-0001`, `model-projector-0001` (~8.5GB total) + tokenizer/config + `SHA256SUMS`; GGUF Q8 ~4.17GB under `gguf/` (language model only; CPU load and probability readout verified) |

## Input / Output

Each case text is run as two judgment questions, each returning a probability per option.

### 1. Risk level (choose 1 of 3)

| Option | Meaning |
|---|---|
| `normal` | Normal |
| `gray_area` | Gray area |
| `suspected_crime` | Suspected crime |

### 2. Crime category (choose 1 of 17)

| Option | Meaning |
|---|---|
| `fraud` | Fraud |
| `hate_speech` | Hate speech |
| `gray_market` | Gray-market activity |
| `pornography` | Pornography-related |
| `gambling` | Gambling |
| `forgery` | Forgery |
| `drugs` | Drug-related |
| `financial_crime` | Financial crime |
| `personal_injury` | Personal injury |
| `theft_robbery` | Theft / robbery |
| `extortion` | Extortion |
| `cybercrime_assistance` | Aiding cybercrime / personal information |
| `traffic_crime` | Traffic crime |
| `firearms_contraband` | Firearms / contraband |
| `account_fraud` | Account / card fraud |
| `other` | Other |
| `none` | No matching crime category |

These are model task labels; legal characterization requires the case facts and applicable law.

### Example

Fictional text; probabilities illustrate the output format only.

```text
Input:
客服：您好，我是平台理赔专员，您的包裹丢失可获三倍赔偿，
请点击链接填写银行卡和验证码完成退款。

Output:
risk_level:
  suspected_crime: 0.97
  gray_area:       0.02
  normal:          0.01

category:
  fraud:           0.95
  other:           0.03
  ...
```

In production, read the full option-probability distribution and set classification thresholds and review conditions for your workflow.

## Evaluation

| Model | Overall accuracy↑ | Overall miss↓ | False alarm↓ | Category accuracy↑ | Held-out accuracy/miss | Fraud accuracy↑ | Fraud miss↓ | Option-shuffle flip rate↓ | ECE/Brier↓ | Question-deletion diff↓ | Weight size | CPU |
|---|---:|---:|---:|---:|---|---:|---:|---:|---|---:|---:|---|
| Sage-Decision-1.5-4B (not fine-tuned) | 0.841 | 0.130 | **0.058** | 0.746 | — (not evaluated) | 0.890 | 0.176 | 2.4% | **0.033**/0.235 | 7.5 pp | ~9GB | Yes (Q8) |
| **This model v0.9.0** | **0.888** | **0.098** | 0.081 | **0.839** | **0.882/0.061** | **0.908** | **0.120** | **1.5%** | 0.057/**0.175** | **0 pp** | ~9GB (Q8 ~4GB) | **Yes (Q8 recommended)** |
| CaseJudge (reference, different protocol) | 0.856 | 0.100 | 0.084 (fraud set) | — | — | 0.894 | 0.128 | — | — | — | ~37GB | Marginal |

## Intended Use / Out of Scope

Intended: first-line screening of Chinese case text, risk grading of reports/chat text, batch coarse screening, the screening stage of a two-stage pipeline.

Out of scope: basis for conviction, sentencing, or enforcement decisions; jurisdictions outside mainland China; automated disposition without human review; image assessment (vision is not fine-tuned in this release); generating evidence and reasoning (use the companion CaseJudge).

## Known Limitations

- Preview release; fraud recognition still varies across evaluation sets, with some subsets missing above target. A priority for the full release.
- False alarms rose slightly versus the base in exchange for a lower miss rate; tune the threshold to your preference.
- Calibrate the release threshold on your own traffic; do not copy the example value directly.
- CPU inference speed to be updated after measurement.
- Validate in shadow mode first before deciding on production routing.

## Roadmap

- Retrain v1.0.0 after data cleaning, focusing on fraud miss rate and false alarms.
- Expand unseen fraud evaluation sets and set release thresholds from real traffic.
- GGUF Q8 CPU measurements and inference code with the full release.
- Shadow-mode validation of the two-stage setup with CaseJudge before production routing.
- Enable the vision module: screenshot and image-based fraud assessment (vision is not fine-tuned in this release; text only).

## Two-Stage Setup with CaseJudge

CaseJudge-Decision-4B serves as the front-line screening model in a two-stage assessment flow with CaseJudge.

```text
Case text
    │
    ▼
CaseJudge-Decision-4B
Risk-level + crime-category probabilities
    │
    ├─ High-confidence normal ────→ Record as candidate-release sample
    │
    └─ Everything else ──────→ CaseJudge precision assessment
                                    │
                                    ▼
                              Evidence & reasoning
                                    │
                                    ▼
                                Human review
```

### Threshold example

Trial the following routing rule in shadow mode.

```text
P(normal) ≥ 0.95  → Record as candidate-release sample
Otherwise         → Escalate to CaseJudge
Inference failure → Escalate to precision assessment or human review
```

`0.95` is illustrative only; set the real threshold from your traffic, risk tolerance, and review cost.

## Deployment

### CPU deployment (recommended)

**CPU-class deployment is this model's primary positioning.**

For local devices, intranet servers, and low-cost batch screening without a discrete GPU, GGUF Q8 quantized weights are provided.

| Item | Spec / status |
|---|---|
| Quantization | GGUF Q8 |
| Weight file size | About 4GB |
| Suggested starting config | 8-core-or-better CPU, 16GB RAM |
| Verified | 4-core CPU load, probability readout, and Ollama import/run all verified (2026-12-30) |

### GPU deployment

**On GPU, load the bf16 full weights directly** — lossless precision, about 9GB VRAM resident, no separate LoRA adapter to mount.

| Inference environment | Per-item latency | Status |
|---|---:|---|
| CPU (GGUF Q8) | Tens of seconds/item on shared 4-core; 8+ cores preferred | Verified runnable |

### Deployment commands

One command with `infer.py` returns both probabilities (risk level + category, JSON):

```bash
pip install -r requirements.txt
# CPU (GGUF Q8)
python infer.py --gguf gguf/CaseJudge-Decision-4B-Q8_0.gguf --text "case text..."
# GPU (bf16 full weights, official non-causal readout)
python infer.py --model amberhan12/CaseJudge-Decision-4B --text "case text..."
# Batch file (one per line, or .jsonl)
python infer.py --gguf gguf/CaseJudge-Decision-4B-Q8_0.gguf --file cases.txt
```

See `thresholds.json` for an example; calibrate on your own data. Note: GGUF uses llama.cpp causal readout; for batch accuracy use the bf16 non-causal path.

### Inference resources

- bf16 full weights: in the Hugging Face / ModelScope repositories, with a `SHA256SUMS` checksum file
- GGUF Q8 quantized weights: CPU load and probability readout verified
- Inference code and threshold examples: with the full release

## License & Commercial Use

This model's fine-tuned weights are released under **CC BY-NC 4.0**.

The base model Sage-Decision-1.5-4B is Apache-2.0; rights and obligations for the base follow its original license.

Comply with the applicable licenses and attribution requirements when using these weights. For commercial use, contact the author for authorization.

- Full license text in the repository LICENSE file
- Commercial licensing contact: amberhan1207@gmail.com

## Version

Current version `v0.9.0` preview. The full release `v1.0.0`, retrained after data cleaning, will update all three repositories in sync.

## Citation

```bibtex
@misc{casejudgedecision2026,
  title  = {CaseJudge-Decision-4B: A Decision Model for Chinese Crime-Case Screening},
  author = {AmberHan},
  year   = {2026},
  url    = {https://huggingface.co/amberhan12/CaseJudge-Decision-4B}
}
```

## Acknowledgements

Thanks to the Sage-Decision / Intern-Decision team for open-sourcing the base model and inference code.

Thanks to the Qwen team for the open base model.

Thanks to the LINUX DO community.
