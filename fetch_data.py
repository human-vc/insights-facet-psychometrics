import os
import urllib.request

BASE = "https://huggingface.co/datasets/Anthropic/enabling-independent-research/resolve/main"
FILES = ["oxford_clusters.csv", "stanford_clusters.csv", "metr_clusters.csv"]

os.makedirs("data", exist_ok=True)
for f in FILES:
    dest = os.path.join("data", f)
    if os.path.exists(dest):
        print(f"have {dest}")
        continue
    print(f"fetching {f}")
    urllib.request.urlretrieve(f"{BASE}/{f}", dest)
print("done")
