import os
import torch
import torchaudio


class AudioDeepfakeDetector:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

    def _validate_format(self, audio_path: str):
        ext = os.path.splitext(audio_path)[1].lower()
        supported = [".wav", ".mp3", ".flac", ".ogg"]

        if ext == ".m4a":
            raise ValueError()

        if ext not in supported:
            raise ValueError(
                f"Unsupported audio format: {ext}. Please upload WAV, MP3, FLAC, or OGG."
            )

    def extract_features(self, audio_path: str):
        self._validate_format(audio_path)

        waveform, sample_rate = torchaudio.load(audio_path)

        if waveform.shape[0] > 1:
            waveform = torch.mean(waveform, dim=0, keepdim=True)

        target_sr = 16000
        if sample_rate != target_sr:
            resampler = torchaudio.transforms.Resample(sample_rate, target_sr)
            waveform = resampler(waveform)
            sample_rate = target_sr

        mfcc_transform = torchaudio.transforms.MFCC(
            sample_rate=sample_rate,
            n_mfcc=40,
            melkwargs={
                "n_fft": 1024,
                "hop_length": 512,
                "n_mels": 64,
            },
        )

        mfcc = mfcc_transform(waveform)

        mfcc_mean = mfcc.mean(dim=2).squeeze(0)
        mfcc_std = mfcc.std(dim=2).squeeze(0)

        return {
            "waveform": waveform,
            "sample_rate": sample_rate,
            "mfcc_mean": mfcc_mean,
            "mfcc_std": mfcc_std,
        }

    def predict(self, audio_path: str):
        features = self.extract_features(audio_path)

        waveform = features["waveform"]
        mfcc_mean = features["mfcc_mean"]
        mfcc_std = features["mfcc_std"]

        energy = torch.mean(torch.abs(waveform)).item()
        variation = torch.mean(torch.abs(mfcc_std)).item()
        spectral_score = torch.mean(torch.abs(mfcc_mean)).item()

        score = (
            0.35 * min(energy * 10, 1.0)
            + 0.35 * min(variation / 20, 1.0)
            + 0.30 * min(spectral_score / 100, 1.0)
        )

        score = max(0.0, min(score, 1.0))

        if score >= 0.5:
            prediction = "FAKE"
            confidence = score * 100
        else:
            prediction = "REAL"
            confidence = (1 - score) * 100

        return prediction, round(confidence, 2)
