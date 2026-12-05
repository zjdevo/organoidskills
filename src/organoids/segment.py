"""Segment whole-organoid candidates on the native image grid."""

from dataclasses import dataclass, field
from hashlib import file_digest
import os
from pathlib import Path
from shutil import copyfileobj
from tempfile import NamedTemporaryFile
from urllib.request import Request, urlopen

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage import filters, morphology, segmentation

from .images import finite_range, normalize


MODEL_REVISION = "deb7aeaac08107d3d462c936cd8d085228108d37"
MODEL_URL = f"https://raw.githubusercontent.com/jono-m/OrganoID/{MODEL_REVISION}/OptimizedModel"
MODEL_SHA256 = "d21c7975b321102acb2003edc4dac9ca730046b4829a93bc441e4d8a6f017c3d"


def default_model_path() -> Path:
    cache_root = Path(os.environ.get("LOCALAPPDATA", Path.home() / ".cache"))
    return cache_root / "organoidskills" / MODEL_REVISION / "OptimizedModel.tflite"


def check_model(path: Path) -> None:
    if not path.is_file():
        raise ValueError(f"model missing at {path}; run organoids setup-model first")
    with path.open("rb") as model:
        actual = file_digest(model, "sha256").hexdigest()
    if actual != MODEL_SHA256:
        raise ValueError(f"SHA-256 mismatch for {path}; expected the pinned OrganoID OptimizedModel")


def install_model(path: Path) -> None:
    if path.exists():
        check_model(path)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    request = Request(MODEL_URL, headers={"User-Agent": "organoidskills/0.1"})
    with NamedTemporaryFile(dir=path.parent, prefix="model-", suffix=".tmp", delete=False) as download:
        staging = Path(download.name)
    try:
        with urlopen(request, timeout=30) as response, staging.open("wb") as output:
            copyfileobj(response, output)
        check_model(staging)
        if path.exists():
            check_model(path)
        else:
            staging.replace(path)
    finally:
        staging.unlink(missing_ok=True)


@dataclass
class Segmentation:
    labels: np.ndarray
    method: str
    settings: dict
    field_flags: list[str] = field(default_factory=list)
    contact_ids: set[int] = field(default_factory=set)


def _foreground_labels(mask: np.ndarray) -> np.ndarray:
    return ndi.label(mask, ndi.generate_binary_structure(mask.ndim, mask.ndim))[0]


def _remove_small(labels: np.ndarray, minimum_size: int) -> np.ndarray:
    if minimum_size > 1:
        sizes = np.bincount(labels.ravel())
        keep = sizes >= minimum_size
        keep[0] = True
        labels[~keep[labels]] = 0
    return labels


class BrightfieldSegmenter:
    def __init__(self, model_path: Path):
        check_model(model_path)
        from ai_edge_litert.interpreter import Interpreter

        self.interpreter = Interpreter(model_path=str(model_path), num_threads=2)
        self.interpreter.allocate_tensors()
        self.input = self.interpreter.get_input_details()[0]
        self.output = self.interpreter.get_output_details()[0]
        batch, self.height, self.width, channels = self.input["shape"]
        if (batch, channels) != (1, 1) or self.input["dtype"] != np.float32:
            raise ValueError("unexpected OrganoID model input signature")

    def run(self, image: np.ndarray, threshold: float | None, minimum_size: int | None) -> Segmentation:
        threshold = 0.5 if threshold is None else threshold
        if minimum_size is None:
            minimum_size = max(1, round(100 * image.size / (self.height * self.width)))
        settings = {"threshold": threshold, "minimum_size_px": minimum_size,
                    "model_revision": MODEL_REVISION, "model_sha256": MODEL_SHA256,
                    "model_input_yx": [int(self.height), int(self.width)], "holes": "preserved"}
        prepared = Image.fromarray((normalize(image) * 255).astype(np.uint8))
        prepared = np.asarray(prepared.resize((self.width, self.height), Image.Resampling.BICUBIC))
        if prepared.min() == prepared.max():
            return Segmentation(np.zeros(image.shape, np.uint32), "organoid-litert", settings, ["no_contrast"])

        model_input = (normalize(prepared) * 255).astype(np.uint8).astype(np.float32)
        self.interpreter.set_tensor(self.input["index"], model_input[None, ..., None])
        self.interpreter.invoke()
        probability = self.interpreter.get_tensor(self.output["index"])[0, ..., 0]

        # Edge-seeded watershed follows the approach described by Matthews et al.
        foreground = ndi.binary_opening(probability >= threshold)
        gradient = filters.gaussian(filters.sobel(probability), 2)
        edges = filters.apply_hysteresis_threshold(gradient, 0.005, 0.05)
        seeds = _foreground_labels(foreground & ~edges)
        labels = segmentation.watershed(-filters.gaussian(probability, 2), seeds, mask=foreground)
        remaining = _foreground_labels(foreground & (labels == 0))
        labels[remaining > 0] = labels.max() + remaining[remaining > 0]
        native = np.array(Image.fromarray(labels.astype(np.int32)).resize(
            (image.shape[1], image.shape[0]), Image.Resampling.NEAREST,
        ), dtype=np.uint32)
        return Segmentation(_remove_small(native, minimum_size), "organoid-litert", settings)


def fluorescence_3d(image: np.ndarray, spacing: tuple[float, ...], *, threshold: float | None,
                    minimum_size: int | None, sigma_um: float,
                    seed_prominence_um: float | None) -> Segmentation:
    minimum_size = 1 if minimum_size is None else minimum_size
    settings = {"threshold_method": "otsu" if threshold is None else "fixed",
                "threshold": threshold, "sigma_um": sigma_um, "minimum_size_voxels": minimum_size,
                "seed_prominence_um": seed_prominence_um, "holes": "preserved",
                "intensity_range": "global min-max scaled to [0, 1]"}
    low, high = finite_range(image)
    result = Segmentation(np.zeros(image.shape, np.uint32), "fluorescence-volume", settings)
    if low == high:
        result.field_flags.append("no_contrast")
        return result

    smoothed = ndi.gaussian_filter(normalize(image), sigma=sigma_um / np.asarray(spacing))
    cutoff = float(filters.threshold_otsu(smoothed)) if threshold is None else threshold
    result.settings["threshold"] = cutoff
    foreground = smoothed > cutoff
    if foreground.all():
        result.field_flags.append("all_foreground")
    components = _remove_small(_foreground_labels(foreground), minimum_size)
    connectivity = ndi.generate_binary_structure(3, 3)
    # A prominent second distance peak is a review cue, not evidence of a second organoid.
    prominence = max(spacing) if seed_prominence_um is None else seed_prominence_um
    result.settings["contact_prominence_um"] = prominence
    next_id = 1
    for component_id, selection in enumerate(ndi.find_objects(components), 1):
        if selection is None:
            continue
        component = components[selection] == component_id
        # Use the outer envelope for contact cues so a closed lumen does not create artificial seeds.
        padded = ndi.binary_fill_holes(np.pad(component, 1))
        inside = (slice(1, -1),) * 3
        envelope = padded[inside]
        distance = ndi.distance_transform_edt(padded, sampling=spacing)[inside]
        peaks, peak_count = ndi.label(morphology.h_maxima(distance, prominence) & envelope, connectivity)
        output = result.labels[selection]
        if seed_prominence_um is None or peak_count <= 1:
            output[component] = next_id
            if peak_count > 1:
                result.contact_ids.add(next_id)
            next_id += 1
        else:
            parts = segmentation.watershed(-distance, peaks, mask=envelope, connectivity=connectivity)
            for region in range(1, peak_count + 1):
                selected = (parts == region) & component
                if not selected.any():
                    continue
                output[selected] = next_id
                result.contact_ids.add(next_id)
                next_id += 1
    return result

