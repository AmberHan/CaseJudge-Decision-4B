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

# CaseJudge-Decision-4B（案件研判决策模型）

[English](README.en.md) | 简体中文 · **v0.9.0 预览版**

![License: CC BY-NC 4.0](https://img.shields.io/badge/license-CC%20BY--NC%204.0-lightgrey) ![Params: 4B](https://img.shields.io/badge/params-4B-blue) ![CPU](https://img.shields.io/badge/CPU-GGUF%20Q8-green)

[Hugging Face](https://huggingface.co/amberhan12/CaseJudge-Decision-4B) · [ModelScope](https://modelscope.cn/models/amberhan/CaseJudge-Decision-4B)

**4B 参数，CPU 级别可跑，面向中文犯罪案件文本的一线辅助筛查。**

输入案件描述与判断问题，模型直接输出各选项的概率，完成风险等级三分类和犯罪大类 17 分类。支持按业务需求设置判定阈值，调节漏判与误报之间的权衡。

配套精判模型：[CaseJudge-Qwen4-35B-A3B-LoRA](https://huggingface.co/amberhan12/CaseJudge-Qwen4-35B-A3B-LoRA)（35B，输出证据与理由）。本模型负责一线初筛，疑难样本升级 CaseJudge 精判，两者组成完整研判流水线，欢迎一并下载试用。

> 本项目为社区微调作品，与底座团队无关。模型输出仅供辅助研判，不构成法律意见，重要案件请人工复核。

## 亮点

- **CPU 级别可跑**。4B 参数，面向无独立 GPU 的本地及内网环境，GGUF Q8 量化权重（压缩版）约 4.17GB，CPU 即可运行：已在 4 核 CPU 实测加载与概率读出（诈骗样本判 suspected_crime 0.987 / fraud 0.993），Ollama 导入运行实测通过。
- **综合准确率提升 4.7 个百分点**。综合评测集（800 条）同题评测中，准确率由 0.841 提升至 0.888，漏判率由 0.130 降至 0.098。
- **犯罪大类识别提升 9.3 个百分点**。综合评测集类别准确率由 0.746 提升至 0.839。
- **封存新题准确率 0.882**。封存新题（500 条，训练时未使用）仅在训练结束后评测一次，综合漏判率为 0.061。
- **诈骗独立集漏判率降至 0.120**。相比Sage-Decision-1.5-4B（未微调）的 0.176，下降 5.6 个百分点。综合评测卷中的诈骗子集仍未达到目标。
- **删题测试表现更稳定（删掉一道判断题，结论不变）**。训后删题与规范题面的漏判率差为 0，Sage-Decision-1.5-4B（未微调）相差 7.5 个百分点。
- **固定选项，概率输出**。风险等级和犯罪大类均提供各选项概率，便于程序读取、阈值配置和分级处理。

## 模型信息

| 项目 | 内容 |
|---|---|
| 模型名称 | CaseJudge-Decision-4B |
| 当前版本 | v0.9.0 预览版 |
| 参数规模 | 4B |
| 直接底座 | Sage-Decision-1.5-4B（InternLM/Intern-Decision） |
| 基础架构 | Qwen3.5-4B |
| 微调方式 | LoRA（轻量微调，r=16） |
| 发布形式 | 完整权重（4B） |
| 任务 | 风险等级三分类、犯罪大类 17 分类 |
| 输入语言 | 中文案件文本，问题与选项采用英文枚举 |
| 适用语境 | 中国大陆法律语境下的中文案件研判 |
| 底座许可证 | Apache-2.0 |
| 本项目权重许可证 | CC BY-NC 4.0（非商用） |
| 上下文 | 底座配置 max_position_embeddings 262,144；本版在短文本上微调与评测，超长文本建议切分后逐段研判 |
| 文件清单 | bf16 分片 `model-language-0001/0002`、`model-vision-0001`、`model-projector-0001`（共约 8.5GB）+ tokenizer/config + `SHA256SUMS` 校验清单；`gguf/` 下 GGUF Q8 约 4.17GB（仅语言模型，CPU 加载与概率读出已实测） |

## 输入与输出

每条案件文本按两道判断题进行推理，分别返回各选项的概率。

### 1. 风险等级（3 选 1）

| 选项 | 含义 |
|---|---|
| `normal` | 正常 |
| `gray_area` | 灰色地带 |
| `suspected_crime` | 涉嫌犯罪 |

### 2. 犯罪大类（17 选 1）

| 选项 | 含义 |
|---|---|
| `fraud` | 诈骗 |
| `hate_speech` | 仇恨言论 |
| `gray_market` | 灰产 |
| `pornography` | 色情相关 |
| `gambling` | 赌博 |
| `forgery` | 造假 |
| `drugs` | 毒品相关 |
| `financial_crime` | 金融犯罪 |
| `personal_injury` | 人身伤害 |
| `theft_robbery` | 盗窃抢劫 |
| `extortion` | 敲诈勒索 |
| `cybercrime_assistance` | 帮信与个人信息 |
| `traffic_crime` | 交通犯罪 |
| `firearms_contraband` | 枪支及违禁品 |
| `account_fraud` | 账号办卡 |
| `other` | 其他 |
| `none` | 无对应犯罪类别 |

以上为模型任务标签，具体法律定性需结合案件事实和适用法律另行判断。

### 输入输出示例

以下为虚构文本，概率仅用于展示输出格式。

```text
输入：
客服：您好，我是平台理赔专员，您的包裹丢失可获三倍赔偿，
请点击链接填写银行卡和验证码完成退款。

输出：
risk_level:
  suspected_crime: 0.97
  gray_area:       0.02
  normal:          0.01

category:
  fraud:           0.95
  other:           0.03
  ...
```

实际使用时可读取完整的选项概率分布，根据业务需求设置分类阈值和复核条件。

## 评测结果

| 模型 | 综合准确率↑ | 综合漏判↓ | 误报↓ | 类别准确率↑ | 封存新题准确率/漏判 | 诈骗准确率↑ | 诈骗漏判↓ | 选项乱序翻转率↓ | ECE/Brier↓ | 删题测试差↓ | 权重体积 | CPU可跑 |
|---|---:|---:|---:|---:|---|---:|---:|---:|---|---:|---:|---|
| Sage-Decision-1.5-4B（未微调） | 0.841 | 0.130 | **0.058** | 0.746 | —（未考） | 0.890 | 0.176 | 2.4% | **0.033**/0.235 | 7.5个百分点 | 约9GB | 可（Q8） |
| **本模型 v0.9.0** | **0.888** | **0.098** | 0.081 | **0.839** | **0.882/0.061** | **0.908** | **0.120** | **1.5%** | 0.057/**0.175** | **0个百分点** | 约9GB（Q8约4GB） | **可（Q8主推）** |
| CaseJudge（参考，口径不同） | 0.856 | 0.100 | 0.084（诈骗卷） | — | — | 0.894 | 0.128 | — | — | — | 约37GB | 勉强 |

## 适用与不适用

适用：中文案件文本一线初筛、举报/对话文本风险分级、批量文本粗筛、两段式流水线的初筛环节。

不适用：作为定罪量刑或执法决定依据；中国大陆以外法域；未经人工复核的自动化处置；图片研判（本版视觉模块未微调）；生成证据与理由（请用配套 CaseJudge 精判）。

## 已知局限

- 预览版，诈骗识别在不同评测集上仍有波动，个别子集漏判高于目标，正式版重点改进。
- 误报较底座略有上升，换取漏判下降，可按阈值自行权衡。
- 放行阈值需按自身业务流量校准，不建议直接照搬示例值。
- CPU 推理速度随核数与内存带宽差异大，4 核共享环境单条约数十秒，建议 8 核以上部署。
- 建议先影子运行验证，再决定是否正式分流。

## 未来展望

- 数据清洗完成后重训 v1.0.0，重点压诈骗漏判与误报。
- 扩充未见过的诈骗评测集，按真实流量定放行阈值。
- 推理程序与阈值配置随正式版发布。
- 与 CaseJudge 两段式影子运行验证后，再评估正式分流。
- 启用视觉模块：截图、图片类诈骗研判（本版视觉模块未微调，仅文本）。

## 与 CaseJudge 两段式配合

CaseJudge-Decision-4B 可作为前置筛查模型，与 CaseJudge 组成两段式研判流程。

```text
案件文本
    │
    ▼
CaseJudge-Decision-4B
风险等级概率 + 犯罪大类概率
    │
    ├─ 高置信正常 ────→ 记录为候选放行样本
    │
    └─ 其余样本 ──────→ CaseJudge 精判
                              │
                              ▼
                        证据与理由
                              │
                              ▼
                          人工复核
```

### 阈值示例

可在影子运行中试验以下分流条件。

```text
P(normal) ≥ 0.95  → 记录为候选放行样本
其他情况          → 升级 CaseJudge 精判
推理失败或异常    → 升级精判或人工复核
```

`0.95` 仅为示意阈值，实际阈值需根据业务流量、风险容忍度和复核成本确定。

## 部署

### CPU 部署（主推）

**CPU 级别可跑是本模型的主要部署定位。**

面向无独立 GPU 的本地设备、内网服务器和低成本批量筛查环境，提供 GGUF Q8 量化权重。

| 项目 | 规格与进度 |
|---|---|
| 量化格式 | GGUF Q8 |
| 权重文件大小 | 约 4.17GB |
| 建议起测配置 | 8 核以上 CPU、16GB 内存 |
| 实测状态 | 4 核 CPU 加载、概率读出、Ollama 导入运行均已实测通过（2026-12-30） |


### GPU 部署

**GPU 推荐直接加载 bf16 完整权重**，精度无损，约 9GB 显存常驻，无需额外挂载 LoRA 适配器。



### 部署命令

推理程序 `infer.py` 一条命令出两题概率（风险等级 + 犯罪大类，JSON 输出）：

```bash
pip install -r requirements.txt
# CPU (GGUF Q8)
python infer.py --gguf gguf/CaseJudge-Decision-4B-Q8_0.gguf --text "案件文本……"
# GPU (bf16 完整权重, 官方非因果读出)
python infer.py --model amberhan12/CaseJudge-Decision-4B --text "案件文本……"
# 批量文件 (每行一条, 或 .jsonl)
python infer.py --gguf gguf/CaseJudge-Decision-4B-Q8_0.gguf --file cases.txt
```

阈值示例见 `thresholds.json`，须在自有数据上标定。注：GGUF 为 llama.cpp 因果读出，批量精度以 bf16 非因果读出为准。

### 推理资源

| 文件 | 格式 | 大小 | 适用 | 下载 |
|---|---|---:|---|---|
| `model-language-0001/0002` 等分片 | bf16 完整权重 | 约 8.5GB | GPU，精度无损 | [Hugging Face](https://huggingface.co/amberhan12/CaseJudge-Decision-4B/tree/main) · [ModelScope](https://modelscope.cn/models/amberhan/CaseJudge-Decision-4B/files) |
| `gguf/CaseJudge-Decision-4B-Q8_0.gguf` | GGUF Q8 量化 | 约 4.17GB | CPU，llama.cpp / Ollama | [Hugging Face](https://huggingface.co/amberhan12/CaseJudge-Decision-4B/blob/main/gguf/CaseJudge-Decision-4B-Q8_0.gguf) · [ModelScope](https://modelscope.cn/models/amberhan/CaseJudge-Decision-4B/files) |

校验：仓库内 `SHA256SUMS`。

下载指令：

```bash
# bf16 完整权重（GPU）
hf download amberhan12/CaseJudge-Decision-4B --local-dir CaseJudge-Decision-4B

# 只下 GGUF Q8（CPU）
hf download amberhan12/CaseJudge-Decision-4B gguf/CaseJudge-Decision-4B-Q8_0.gguf --local-dir .

# ModelScope
modelscope download --model amberhan/CaseJudge-Decision-4B
```

- 推理程序 `infer.py`、依赖 `requirements.txt`、阈值示例 `thresholds.json`：仓库根目录

## 许可证与商用

本项目微调权重采用 **CC BY-NC 4.0** 许可证发布。

底座 Sage-Decision-1.5-4B 采用 Apache-2.0 许可证，底座相关权利和义务遵循其原始许可证。

使用本项目权重时，请遵守相应许可证及署名要求。商业使用请联系作者获取授权。

- 许可证全文见仓库 LICENSE 文件
- 商用授权联系：amberhan1207@gmail.com

## 版本

当前版本 `v0.9.0` 预览版。数据清洗完成后重训的正式版为 `v1.0.0`，发布时三处仓库同步更新。

## 引用

```bibtex
@misc{casejudgedecision2026,
  title  = {CaseJudge-Decision-4B: A Decision Model for Chinese Crime-Case Screening},
  author = {AmberHan},
  year   = {2026},
  url    = {https://huggingface.co/amberhan12/CaseJudge-Decision-4B}
}
```

## 致谢

感谢 Sage-Decision / Intern-Decision 团队开源底座模型与推理代码。

感谢 Qwen 团队开源基础模型。

感谢 LINUX DO 社区。
