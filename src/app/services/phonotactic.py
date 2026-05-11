from ml.steno_encoder.scorer import PhoneticScorer
import os

# Initialize scorer (singleton or inside service)
# In production, you might want to load this once at startup
SCORER = PhoneticScorer(
    model_path=os.getenv("STENO_MODEL_PATH", "steno_encoder_finetuned.pt"),
    reference_path=os.getenv("REFERENCE_EMBEDDINGS_PATH", "reference_embeddings.pt")
)

async def get_phonotactic_score(word: str) -> tuple[float, list[str]]:
    """
    Converts word to phonemes and calculates validity score.
    """
    if not word:
        return 0.0, []

    # TODO: Use a real G2P model here (e.g. g2p-en) to convert graphemes to ARPABET
    # For now, we'll use a very naive mock or assume input might be pre-processed
    # In a real app, you'd do: phonemes = g2p(word)
    
    # Mock phoneme conversion (fallback to some phonemes for testing)
    # This is a temporary placeholder
    phonemes = ["F", "R", "AH", "S", "T", "R", "EY", "SH", "AH", "N"] 
    
    score = SCORER.score(phonemes)
    corrections = SCORER.corrections(phonemes)
    
    # We can also return predicted steno keys if needed
    # steno = SCORER.predict_steno(phonemes)
    
    return score, corrections
