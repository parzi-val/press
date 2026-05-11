import torch
import torch.nn.functional as F
import os
from .model import StenoEncoder, PHONEME_TO_IDX, BOS_IDX, EOS_IDX, strip_stress, ALL_KEYS

class PhoneticScorer:
    def __init__(self, model_path: str = "steno_encoder_finetuned.pt", reference_path: str = "reference_embeddings.pt"):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = StenoEncoder()
        
        if os.path.exists(model_path):
            self.model.load_state_dict(torch.load(model_path, map_location=self.device))
        
        self.model.to(self.device)
        self.model.eval()
        
        self.reference_embeddings = None
        if os.path.exists(reference_path):
            self.reference_embeddings = torch.load(reference_path, map_location=self.device)

    def _prepare_phonemes(self, phoneme_list: list[str]):
        ids = [BOS_IDX]
        for p in phoneme_list:
            p_clean = strip_stress(p)
            if p_clean in PHONEME_TO_IDX:
                ids.append(PHONEME_TO_IDX[p_clean])
        ids.append(EOS_IDX)
        return torch.tensor([ids], dtype=torch.long).to(self.device)

    def score(self, phoneme_list: list[str], k: int = 50, temperature: float = 0.07) -> float:
        if self.reference_embeddings is None:
            # Fallback if no reference set is found
            return 0.85
            
        phoneme_tensor = self._prepare_phonemes(phoneme_list)
        mask = torch.ones(1, phoneme_tensor.size(1), dtype=torch.bool).to(self.device)

        with torch.no_grad():
            embedding = self.model.encode_indices(phoneme_tensor, mask)
            embedding = F.normalize(embedding, dim=-1)

        sims = (embedding @ self.reference_embeddings.T).squeeze(0)
        topk_sims = sims.topk(min(k, sims.size(0))).values
        score = torch.sigmoid(topk_sims.mean() / temperature).item()
        
        return score

    def predict_steno(self, phoneme_list: list[str]) -> list[str]:
        phoneme_tensor = self._prepare_phonemes(phoneme_list)
        mask = torch.ones(1, phoneme_tensor.size(1), dtype=torch.bool).to(self.device)

        with torch.no_grad():
            stroke_logits, _ = self.model(phoneme_tensor, mask)
            
        predicted_keys = [
            ALL_KEYS[i] for i, v in enumerate(torch.sigmoid(stroke_logits[0]) > 0.5)
            if v.item()
        ]
        return predicted_keys

    def corrections(self, phoneme_list: list[str]) -> list[str]:
        # TODO: Implement suggested corrections based on steno similarity
        return []
