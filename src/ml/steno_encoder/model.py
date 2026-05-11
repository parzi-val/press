import torch
import torch.nn as nn
import torch.nn.functional as F
import re

# Constants from notebook
LEFT_KEYS  = ['S-', 'T-', 'K-', 'P-', 'W-', 'H-', 'R-']
VOWEL_KEYS = ['A', 'O', '*', 'E', 'U']
RIGHT_KEYS = ['-F', '-R', '-P', '-B', '-L', '-G', '-T', '-S', '-D', '-Z']
ALL_KEYS = LEFT_KEYS + VOWEL_KEYS + RIGHT_KEYS  # 22 keys total
STENO_VOCAB_SIZE = len(ALL_KEYS)

ARPABET_PHONEMES = ['AA', 'AE', 'AH', 'AO', 'AW', 'AY', 'B', 'CH', 'D', 'DH', 'EH', 'ER', 'EY', 'F', 'G', 'HH', 'IH', 'IY', 'JH', 'K', 'L', 'M', 'N', 'NG', 'OW', 'OY', 'P', 'R', 'S', 'SH', 'T', 'TH', 'UH', 'UW', 'V', 'W', 'Y', 'Z', 'ZH']
PHONEME_VOCAB = ['<PAD>', '<BOS>', '<EOS>'] + ARPABET_PHONEMES
PHONEME_TO_IDX = {p: i for i, p in enumerate(PHONEME_VOCAB)}
PHONEME_VOCAB_SIZE = len(PHONEME_VOCAB)

PAD_IDX = PHONEME_TO_IDX['<PAD>']
BOS_IDX = PHONEME_TO_IDX['<BOS>']
EOS_IDX = PHONEME_TO_IDX['<EOS>']

MAX_PHONEME_LEN = 30

def strip_stress(phoneme: str) -> str:
    return re.sub(r'\d', '', phoneme)

class StenoEncoder(nn.Module):
    def __init__(
        self,
        phoneme_vocab_size: int = PHONEME_VOCAB_SIZE,
        steno_vocab_size: int = STENO_VOCAB_SIZE,
        d_model: int = 128,
        nhead: int = 4,
        num_layers: int = 3,
        dim_feedforward: int = 512,
        dropout: float = 0.1,
    ):
        super().__init__()

        self.d_model = d_model
        self.phoneme_emb = nn.Embedding(phoneme_vocab_size, d_model, padding_idx=PAD_IDX)
        self.pos_emb = nn.Embedding(MAX_PHONEME_LEN + 1, d_model)
        self.emb_drop = nn.Dropout(dropout)

        encoder_layer = nn.TransformerEncoderLayer(
            d_model=d_model,
            nhead=nhead,
            dim_feedforward=dim_feedforward,
            dropout=dropout,
            batch_first=True,
            norm_first=True,
        )
        self.transformer = nn.TransformerEncoder(encoder_layer, num_layers=num_layers)

        self.stroke_head = nn.Sequential(
            nn.Linear(d_model, d_model),
            nn.GELU(),
            nn.Linear(d_model, steno_vocab_size),
        )

        self._init_weights()

    def _init_weights(self):
        nn.init.normal_(self.phoneme_emb.weight, std=0.02)
        nn.init.normal_(self.pos_emb.weight, std=0.02)

    def encode_indices(self, phoneme_ids, attention_mask):
        B, L = phoneme_ids.shape
        positions = torch.arange(L, device=phoneme_ids.device).unsqueeze(0)
        x = self.phoneme_emb(phoneme_ids) + self.pos_emb(positions)
        x = self.emb_drop(x)
        pad_mask = ~attention_mask
        x = self.transformer(x, src_key_padding_mask=pad_mask)
        mask_expanded = attention_mask.unsqueeze(-1).float()
        pooled = (x * mask_expanded).sum(dim=1) / mask_expanded.sum(dim=1).clamp(min=1)
        return pooled

    def forward(self, phoneme_ids, attention_mask):
        embedding = self.encode_indices(phoneme_ids, attention_mask)
        stroke_logits = self.stroke_head(embedding)
        return stroke_logits, embedding
