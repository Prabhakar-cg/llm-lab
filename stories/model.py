"""The model: a small GPT-style transformer, written out in plain PyTorch.

notebooks/03-model.ipynb builds it one part at a time. The parts, in the order text goes through them:
token and position tables -> layers of (attention, MLP) -> scores for every token in the vocabulary.
"""
import math

import torch
import torch.nn.functional as F
from torch import nn


def attend(q, k, v):
    """Attention written out. q, k and v have the shape (batch, heads, tokens, numbers per head).

    Every token scores every token before it, turns the scores into shares that add up to 1, and takes that share of
    what each one offers.
    """
    tokens, size = q.shape[-2], q.shape[-1]
    scores = q @ k.transpose(-2, -1) / math.sqrt(size)          # (batch, heads, tokens, tokens)
    later = torch.ones(tokens, tokens, dtype=torch.bool, device=q.device).triu(1)
    scores = scores.masked_fill(later, float("-inf"))           # no looking ahead: a share of 0 for later tokens
    return scores.softmax(dim=-1) @ v


class Attention(nn.Module):
    def __init__(self, width, heads, how="by-hand"):
        super().__init__()
        self.heads, self.how = heads, how
        self.qkv = nn.Linear(width, 3 * width, bias=False)   # one matrix makes the query, key and value of each token
        self.out = nn.Linear(width, width, bias=False)       # mixes what the heads found

    def forward(self, x):
        batch, tokens, width = x.shape
        q, k, v = self.qkv(x).split(width, dim=-1)
        # Give each head its own share of the numbers: (batch, tokens, width) -> (batch, heads, tokens, width / heads)
        q, k, v = (t.view(batch, tokens, self.heads, width // self.heads).transpose(1, 2) for t in (q, k, v))
        if self.how == "fast":
            found = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        else:
            found = attend(q, k, v)
        return self.out(found.transpose(1, 2).reshape(batch, tokens, width))


class MLP(nn.Module):
    """Works on each token by itself: widen to 4 times, a smooth on-off rule (GELU), narrow again."""

    def __init__(self, width):
        super().__init__()
        self.up = nn.Linear(width, 4 * width, bias=False)
        self.down = nn.Linear(4 * width, width, bias=False)

    def forward(self, x):
        return self.down(F.gelu(self.up(x)))


class Layer(nn.Module):
    """Attention, then the MLP. Each adds its result to what came in, and each first scales its input (LayerNorm)."""

    def __init__(self, width, heads, how):
        super().__init__()
        self.norm1 = nn.LayerNorm(width, bias=False)
        self.attention = Attention(width, heads, how)
        self.norm2 = nn.LayerNorm(width, bias=False)
        self.mlp = MLP(width)

    def forward(self, x):
        x = x + self.attention(self.norm1(x))
        return x + self.mlp(self.norm2(x))


class StoryModel(nn.Module):
    def __init__(self, vocab_size=4096, width=256, layers=5, heads=8, context=512, attention="by-hand"):
        super().__init__()
        self.context = context
        self.tokens = nn.Embedding(vocab_size, width)      # the token table: one row of numbers for each token
        self.positions = nn.Embedding(context, width)      # one row for each place in the text
        self.layers = nn.ModuleList(Layer(width, heads, attention) for _ in range(layers))
        self.norm = nn.LayerNorm(width, bias=False)
        self.apply(self._start)
        for name, weight in self.named_parameters():
            if name.endswith(("out.weight", "down.weight")):
                # These add to the running total. Smaller at the start, so that the total doesn't grow with the depth
                nn.init.normal_(weight, std=0.02 / math.sqrt(2 * layers))

    @staticmethod
    def _start(part):
        if isinstance(part, (nn.Linear, nn.Embedding)):
            nn.init.normal_(part.weight, std=0.02)

    @classmethod
    def from_settings(cls, settings):
        return cls(settings.vocab_size, settings.width, settings.layers, settings.heads, settings.context,
                   settings.attention)

    def forward(self, ids, targets=None):
        """Scores for the next token at every place. With targets, also the loss: how surprised it was on average."""
        places = torch.arange(ids.shape[1], device=ids.device)
        x = self.tokens(ids) + self.positions(places)
        for layer in self.layers:
            x = layer(x)
        scores = self.norm(x) @ self.tokens.weight.T       # compared with every row of the token table
        if targets is None:
            return scores, None
        return scores, F.cross_entropy(scores.flatten(0, 1).float(), targets.flatten())

    @torch.no_grad()
    def write(self, ids, new_tokens, temperature=0.8, top_k=40, end=None, generator=None):
        """Guess, add, repeat. Stops after new_tokens, or at the end token."""
        for _ in range(new_tokens):
            scores, _ = self(ids[:, -self.context:])
            token = pick(scores[:, -1, :], temperature, top_k, generator)
            ids = torch.cat([ids, token], dim=1)
            if end is not None and (token == end).all():
                break
        return ids


def pick(scores, temperature=0.8, top_k=40, generator=None):
    """Choose the next token from the scores of the last place. Temperature 0 always takes the best."""
    if temperature == 0:
        return scores.argmax(dim=-1, keepdim=True)
    scores = scores.float() / temperature
    if top_k:
        cut = torch.topk(scores, min(top_k, scores.shape[-1])).values[:, -1:]
        scores = scores.masked_fill(scores < cut, float("-inf"))
    return torch.multinomial(scores.softmax(dim=-1), 1, generator=generator)


def count(model):
    """Parameters in each part, and the total."""
    parts = {"token table": model.tokens.weight.numel(), "position table": model.positions.weight.numel()}
    for name in ("attention", "mlp"):
        parts[name] = sum(p.numel() for layer in model.layers for p in getattr(layer, name).parameters())
    parts["scaling"] = sum(p.numel() for n, p in model.named_parameters() if "norm" in n)
    parts["total"] = sum(p.numel() for p in model.parameters())
    return parts
