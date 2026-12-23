import hashlib
import json
from datetime import datetime
import os


class BlockchainVerifier:
    def __init__(self, use_local=True):
        self.use_local = use_local
        self.chain_file = "blockchain/local_chain.json"

        os.makedirs("blockchain", exist_ok=True)

        if use_local and not os.path.exists(self.chain_file):
            with open(self.chain_file, "w") as f:
                json.dump({"blocks": []}, f)
        print("✅ Blockchain Verifier Ready")

    def generate_hash(self, video_path):
        sha256_hash = hashlib.sha256()

        try:
            with open(video_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(chunk)
            return sha256_hash.hexdigest()
        except Exception as e:
            print(f"Error generating hash: {e}")
            return None

    def store_hash(self, video_hash, metadata=None):
        try:
            block = {
                "hash": video_hash,
                "metadata": metadata,
                "timestamp": datetime.now().isoformat(),
                "previous_hash": self.get_last_hash(),
            }

            with open(self.chain_file, "r+") as f:
                chain = json.load(f)
                chain["blocks"].append(block)
                f.seek(0)
                json.dump(chain, f, indent=2)

            print(f"✅ Hash stored in blockchain: {video_hash[:16]}...")
            return block
        except Exception as e:
            print(f"Error storing hash: {e}")
            return None

    def verify_hash(self, video_path, stored_hash):
        current_hash = self.generate_hash(video_path)
        is_valid = current_hash == stored_hash
        print(f"✅ Hash verified: {is_valid}")
        return is_valid

    def get_last_hash(self):
        try:
            if os.path.exists(self.chain_file):
                with open(self.chain_file, "r") as f:
                    chain = json.load(f)
                    if chain["blocks"]:
                        return chain["blocks"][-1]["hash"]
        except:
            pass
        return "0" * 64
