"""FA2 kernel check on this GPU (Blackwell sm_120): one causal flash_attn_func call against SDPA. GPU-only.
    python -u scripts/gpu_box/fa2_check.py   # from the training venv on the box
"""
import torch
import torch.nn.functional as F
from flash_attn import flash_attn_func

print("device capability:", torch.cuda.get_device_capability(), torch.cuda.get_device_name())
q, k, v = (torch.randn(2, 256, 8, 64, device="cuda", dtype=torch.bfloat16) for _ in range(3))
out = flash_attn_func(q, k, v, causal=True)
ref = F.scaled_dot_product_attention(q.transpose(1, 2), k.transpose(1, 2), v.transpose(1, 2), is_causal=True).transpose(1, 2)
print("FA2 OK, max abs diff vs SDPA:", (out - ref).abs().max().item())
