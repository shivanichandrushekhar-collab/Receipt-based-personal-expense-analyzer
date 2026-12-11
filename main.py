#pip install huggingface_hub
from huggingface_hub import snapshot_download

path = snapshot_download(
    repo_id="Voxel51/scanned_receipts",
    repo_type="dataset",
    local_dir="sroie",
)
print(path)