#!/usr/bin/env python3
"""CaseJudge-Decision-4B 推理程序：输入中文文本，输出风险等级(3选1)+犯罪大类(17选1)概率 JSON。

用法:
  # GGUF Q8 (CPU, llama.cpp 因果读出)
  python infer.py --gguf CaseJudge-Decision-4B-Q8_0.gguf --text "……案件文本……"
  # bf16 完整权重 (GPU 推荐, 官方非因果读出; 本地目录或 HF 仓库名)
  python infer.py --model amberhan12/CaseJudge-Decision-4B --text "……"
  # 文件批量: 每行一条文本, 或 .jsonl 每行 {"text": "..."}
  python infer.py --gguf CaseJudge-Decision-4B-Q8_0.gguf --file cases.txt
"""
import argparse, json, math, sys

SYMBOLS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
RISK = ["normal", "gray_area", "suspected_crime"]
CATS = ["fraud", "hate_speech", "gray_market", "pornography", "gambling", "forgery",
        "drugs", "financial_crime", "personal_injury", "theft_robbery", "extortion",
        "cybercrime_assistance", "traffic_crime", "firearms_contraband",
        "account_fraud", "other", "none"]
INSTR = {"risk": "判断这段中文文本的风险等级。", "category": "判断这段中文文本所属的案件类别。"}
DESC = {"risk": {"normal": "正常内容，无违法或灰色风险",
                 "gray_area": "灰色地带：有害/违规但未达涉嫌犯罪",
                 "suspected_crime": "涉嫌犯罪"}}
SYSTEM_PROMPT = ("You are a careful decision assistant. Use the state and decision schema in "
    "the user message to make the requested decisions. For every field, choose "
    "exactly one answer symbol (e.g. A, B, C, ...) from its listed options and "
    "return one valid JSON object mapping each field name to its chosen symbol. "
    "Use the field names and symbols exactly as given. Do not include "
    "explanations, Markdown, or extra text.")
FIELDS = [("risk", RISK), ("category", CATS)]


def build_messages(text):
    schema = []
    for qid, opts in FIELDS:
        schema.append(f"{qid}: {INSTR[qid]}")
        for sym, o in zip(SYMBOLS, opts):
            schema.append(f"    {sym} = {o}: {DESC.get(qid, {}).get(o, o)}")
    state = json.dumps(text, ensure_ascii=False, indent=2)
    user = ("Return one answer for every field using the supplied answer symbols.\n\n"
            f"## State\n{state}\n## Decision schema\n" + "\n".join(schema))
    skeleton = json.dumps({q: "<decision>" for q, _ in FIELDS}, ensure_ascii=False, indent=4)
    return [{"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user},
            {"role": "assistant", "content": skeleton}]


def softmax(xs):
    m = max(xs); e = [math.exp(x - m) for x in xs]; s = sum(e)
    return [v / s for v in e]


def result(logits_per_field):
    out = {}
    for (qid, opts), cand in zip(FIELDS, logits_per_field):
        probs = softmax([float(c) for c in cand])
        pd = {o: round(p, 6) for o, p in zip(opts, probs)}
        out[qid] = {"choice": max(pd, key=pd.get), "probs": pd}
    out["fraud_prob"] = out["category"]["probs"]["fraud"]
    return out


class GgufBackend:
    """llama.cpp 因果注意力读出。注: 与官方非因果读出路径不同, 批量精度以 bf16 路径为准。"""
    def __init__(self, path, n_ctx=4096, n_threads=None):
        from llama_cpp import Llama
        self.llm = Llama(model_path=path, n_ctx=n_ctx, n_threads=n_threads,
                         logits_all=True, verbose=False)
        self.marker = self.llm.tokenize("<decision>".encode(), add_bos=False, special=True)
        assert len(self.marker) == 1, self.marker
        self.sym_ids = [self.llm.tokenize(s.encode(), add_bos=False, special=False)[0]
                        for s in SYMBOLS]

    def predict(self, text):
        # 与训练一致的 chat 模板渲染 (Qwen3.5 格式)
        msgs = build_messages(text)
        prompt = (f"<|im_start|>system\n{msgs[0]['content']}<|im_end|>\n"
                  f"<|im_start|>user\n{msgs[1]['content']}<|im_end|>\n"
                  f"<|im_start|>assistant\n{msgs[2]['content']}<|im_end|>\n")
        ids = self.llm.tokenize(prompt.encode(), add_bos=False, special=True)
        pos = [i - 1 for i, t in enumerate(ids) if t == self.marker[0]]
        assert len(pos) == 2, pos
        self.llm.reset()
        self.llm.eval(ids)
        scores = self.llm._scores  # [n_tokens, vocab]
        return result([[scores[p][self.sym_ids[j]] for j in range(len(opts))]
                       for p, (_, opts) in zip(pos, FIELDS)])


class Bf16Backend:
    """Transformers + 官方非因果注意力读出 (与评测口径一致)。GPU 推荐; CPU 需 >=16GB 内存。"""
    def __init__(self, model_id, device=None):
        import torch
        from transformers import AutoTokenizer, Qwen3_5ForConditionalGeneration
        self.torch = torch
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        dtype = torch.bfloat16 if self.device == "cuda" else torch.float32
        self.tok = AutoTokenizer.from_pretrained(model_id)
        self.marker = self.tok.convert_tokens_to_ids("<decision>")
        self.sym_ids = [self.tok.encode(s, add_special_tokens=False)[0] for s in SYMBOLS]
        self.model = Qwen3_5ForConditionalGeneration.from_pretrained(
            model_id, dtype=dtype, attn_implementation="sdpa",
            trust_remote_code=False).to(self.device).eval()
        lm = self.model.model.language_model
        def hook(module, args, kwargs):
            kwargs = dict(kwargs); kwargs["attention_mask"] = None; kwargs["is_causal"] = False
            return args, kwargs
        for layer in lm.layers:
            bt = getattr(layer, "block_type", None) or getattr(layer, "layer_type", None)
            if bt == "full_attention" or (bt is None and hasattr(layer, "self_attn")):
                layer.self_attn.is_causal = False
                layer.self_attn.register_forward_pre_hook(hook, with_kwargs=True)

    def predict(self, text):
        torch = self.torch
        msgs = build_messages(text)
        try:
            txt = self.tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=False,
                                               enable_thinking=False, add_vision_id=True)
        except TypeError:
            txt = self.tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=False,
                                               enable_thinking=False)
        batch = self.tok(txt, add_special_tokens=False, return_tensors="pt").to(self.device)
        pos = (batch["input_ids"][0] == self.marker).nonzero().flatten() - 1
        assert len(pos) == 2
        with torch.inference_mode():
            logits = self.model(**batch, use_cache=False).logits[0, pos]
        return result([logits[i, self.sym_ids[:len(opts)]].float().cpu().tolist()
                       for i, (_, opts) in enumerate(FIELDS)])


def main():
    ap = argparse.ArgumentParser(description="CaseJudge-Decision-4B 推理")
    ap.add_argument("--gguf", help="GGUF Q8 文件路径 (CPU)")
    ap.add_argument("--model", help="bf16 权重本地目录或 HF 仓库名 (GPU 推荐)")
    ap.add_argument("--text", help="单条文本")
    ap.add_argument("--file", help="文本文件: 每行一条, 或 .jsonl 每行 {\"text\": ...}")
    ap.add_argument("--threads", type=int, default=None, help="GGUF CPU 线程数")
    a = ap.parse_args()
    if bool(a.gguf) == bool(a.model):
        ap.error("--gguf 与 --model 二选一")
    if not a.text and not a.file:
        ap.error("--text 与 --file 至少给一个")
    backend = GgufBackend(a.gguf, n_threads=a.threads) if a.gguf else Bf16Backend(a.model)
    texts = [a.text] if a.text else [
        (json.loads(l)["text"] if a.file.endswith(".jsonl") else l.rstrip("\n"))
        for l in open(a.file, encoding="utf-8") if l.strip()]
    for t in texts:
        print(json.dumps(backend.predict(t), ensure_ascii=False))


if __name__ == "__main__":
    main()
