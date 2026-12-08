import re
from pathlib import Path
from datasets import load_dataset, Image


def load_aid(cache_dir):
    # AID (Xia et al., TGRS 2017): 10,000 Google Earth images, 30 classes, 600 x 600 px.
    # Hugging Face copy blanchon/AID: one folder per class under data/ (e.g. "StorageTanks" -> "storage tanks").
    # The repo also has a thumbnail at its top level, so the labels are not inferred automatically;
    # we take them from the folder names and drop every file outside data/<class>/.
    # AID has no official split; we use all images, and only for confirmation (nothing is chosen on AID).
    ds = load_dataset("blanchon/AID", split="train", cache_dir=cache_dir)
    paths = [Path(x["path"]) for x in ds.cast_column("image", Image(decode=False))["image"]]
    keep = [i for i, p in enumerate(paths) if p.parent.parent.name == "data"]
    folders = sorted({paths[i].parent.name for i in keep})
    ds = ds.select(keep).add_column("label", [folders.index(paths[i].parent.name) for i in keep])
    class_names = [re.sub(r"(?<!^)(?=[A-Z])", " ", name).lower() for name in folders]
    return ds, class_names
