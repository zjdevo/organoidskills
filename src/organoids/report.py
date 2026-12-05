"""Measure labeled objects and write reviewable image and table outputs."""

import csv
from hashlib import file_digest
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage import measure, segmentation
import tifffile

from .images import Field, normalize
from .segment import Segmentation


SAMPLE_COLUMNS = (
    "sample_id", "donor_id", "line_id", "batch_id", "well_id", "timepoint", "species", "source", "organ_hint",
)
OBJECT_COLUMNS = (
    "field_id", "image", *SAMPLE_COLUMNS, "label_id", "dimension", "pixel_count", "voxel_count",
    "centroid_x_px", "centroid_y_px", "centroid_z_vox", "area_um2", "equivalent_diameter_px",
    "equivalent_diameter_um", "circularity", "mask_volume_um3", "focus_score", "qc_flags",
)
FIELD_COLUMNS = (
    "field_id", "image", *SAMPLE_COLUMNS, "dimension", "method", "status", "object_count", "flagged_objects",
    "spacing_x_um", "spacing_y_um", "spacing_z_um", "focus_score", "qc_flags", "error",
)


def read_csv(path: Path, required: set[str]) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        fields = reader.fieldnames or []
        if len(set(fields)) != len(fields) or not required <= set(fields):
            raise ValueError(f"{path} must have unique columns including {', '.join(sorted(required))}")
        rows = []
        for row in reader:
            if None in row:
                raise ValueError(f"too many CSV values at {path}:{reader.line_num}")
            rows.append({key: (value or "").strip() for key, value in row.items()})
        return rows


def write_csv(path: Path, columns: tuple[str, ...], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as output:
        writer = csv.DictWriter(output, columns)
        writer.writeheader()
        writer.writerows(rows)


def write_json(path: Path, data: dict) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as output:
        json.dump(data, output, ensure_ascii=False, indent=2, allow_nan=False)
        output.write("\n")


def sha256(path: Path) -> str:
    with path.open("rb") as source:
        return file_digest(source, "sha256").hexdigest()


def _circularity(mask: np.ndarray, spacing) -> float:
    contours = measure.find_contours(np.pad(mask, 1), 0.5, fully_connected="high")
    perimeter = 0.0
    signed_area = 0.0
    for contour in contours:
        points = contour * spacing
        perimeter += np.linalg.norm(np.diff(points, axis=0), axis=1).sum()
        y, x = points.T
        signed_area += np.sum(x[1:] * y[:-1] - x[:-1] * y[1:]) / 2
    return min(1.0, float(4 * math.pi * abs(signed_area) / perimeter**2))


def _flags_string(flags: list[str]) -> str:
    return "|".join(flags)


def measurements(field: Field, result: Segmentation, sample: dict, focus_min: float | None):
    labels = result.labels
    dense, _, source_ids = segmentation.relabel_sequential(labels)
    dimension = labels.ndim
    spacing = field.spacing
    field_qc = list(result.field_flags)
    if not np.any(labels):
        field_qc.append("no_objects")
    if spacing is None:
        field_qc.append("uncalibrated_xy")

    focus = None
    focus_image = None
    if dimension == 2:
        focus_image = ndi.laplace(normalize(field.data))
        focus = float(np.var(focus_image))
        if focus_min is not None and focus < focus_min:
            field_qc.append("low_focus")

    rows = []
    for dense_id, box in enumerate(ndi.find_objects(dense), 1):
        # A one-sample margin retains adjacent labels for the contact check.
        crop = tuple(slice(max(axis.start - 1, 0), min(axis.stop + 1, size))
                     for axis, size in zip(box, labels.shape, strict=True))
        local = dense[crop]
        mask = local == dense_id
        coordinates = np.nonzero(mask)
        centroid = [float(values.mean()) + axis.start for values, axis in zip(coordinates, crop, strict=True)]
        count = int(coordinates[0].size)
        label_id = int(source_ids[dense_id])
        flags = []
        if any(axis.start == 0 or axis.stop == size for axis, size in zip(box, labels.shape, strict=True)):
            flags.append("touches_border")
        adjacent = (local > 0) & ~mask
        if label_id in result.contact_ids or np.any(ndi.binary_dilation(mask) & adjacent):
            flags.append("possible_contact")
        if result.method == "imported-labels" and ndi.label(mask, ndi.generate_binary_structure(dimension, dimension))[1] > 1:
            flags.append("disconnected_label")

        row = {**sample, "label_id": label_id, "dimension": dimension,
               "centroid_x_px": centroid[-1], "centroid_y_px": centroid[-2]}
        if dimension == 2:
            area = count * math.prod(spacing) if spacing is not None else None
            object_focus = float(np.var(focus_image[crop][mask]))
            if focus_min is not None and object_focus < focus_min:
                flags.append("low_focus")
            row.update(pixel_count=count, area_um2=area,
                       equivalent_diameter_px=math.sqrt(4 * count / math.pi),
                       equivalent_diameter_um=math.sqrt(4 * area / math.pi) if area is not None else None,
                       circularity=_circularity(mask, spacing if spacing is not None else (1, 1)),
                       focus_score=object_focus)
        else:
            row.update(voxel_count=count, centroid_z_vox=centroid[0], mask_volume_um3=count * math.prod(spacing))
        rows.append({**row, "qc_flags": _flags_string(flags)})

    scale_values = {} if spacing is None else dict(zip(
        (f"spacing_{axis.lower()}_um" for axis in field.axes), spacing, strict=True,
    ))
    field_row = {**sample, **scale_values, "dimension": dimension, "method": result.method,
                 "status": "review" if field_qc or any(row["qc_flags"] for row in rows) else "measured",
                 "object_count": len(rows), "flagged_objects": sum(bool(row["qc_flags"]) for row in rows),
                 "focus_score": focus, "qc_flags": _flags_string(field_qc)}
    return rows, field_row


def _overlay(image: np.ndarray, labels: np.ndarray, target: Path, spacing=None) -> tuple[int, int]:
    gray = (normalize(image) * 255).astype(np.uint8)
    rgb = np.repeat(gray[..., None], 3, axis=-1)
    boundary = segmentation.find_boundaries(np.pad(labels, 1), mode="inner")[1:-1, 1:-1]
    palette = np.array([[255, 163, 44], [72, 206, 223], [238, 105, 160], [148, 216, 112]], dtype=np.uint8)
    rgb[boundary] = palette[(labels[boundary] - 1) % len(palette)]
    preview = Image.fromarray(rgb)
    if spacing is not None:
        height_um, width_um = np.asarray(labels.shape) * spacing
        display_um = max(min(spacing), max(height_um, width_um) / 2048)
        size = (max(1, round(width_um / display_um)), max(1, round(height_um / display_um)))
        if size != preview.size:
            preview = preview.resize(size, Image.Resampling.NEAREST)
    preview.save(target)
    return preview.size


def save_images(directory: Path, field_id: str, field: Field, labels: np.ndarray) -> dict:
    directory.mkdir(parents=True, exist_ok=False)
    metadata = {"axes": field.axes, "Name": field_id}
    if field.spacing is not None:
        for axis, size in zip(field.axes, field.spacing, strict=True):
            metadata[f"PhysicalSize{axis}"] = size
            metadata[f"PhysicalSize{axis}Unit"] = "µm"
    mask_path = directory / "labels.ome.tif"
    tifffile.imwrite(mask_path, labels.astype(np.uint32, copy=False), ome=True, photometric="minisblack",
                     compression="deflate", metadata=metadata)
    overlays = {}
    if field.data.ndim == 2:
        target = directory / "overlay.png"
        size = _overlay(field.data, labels, target)
        overlays["YX"] = {"path": target.name, "preview_size_xy_px": size}
    else:
        foreground = labels > 0
        for axis, plane in enumerate(("YX", "ZX", "ZY")):
            counts = foreground.sum(axis=tuple(i for i in range(3) if i != axis))
            index = int(counts.argmax()) if counts.any() else labels.shape[axis] // 2
            target = directory / f"overlay-{plane}.png"
            plane_spacing = tuple(value for i, value in enumerate(field.spacing) if i != axis)
            size = _overlay(np.take(field.data, index, axis=axis), np.take(labels, index, axis=axis), target,
                            plane_spacing)
            overlays[plane] = {"path": target.name, "slice_index": index, "fixed_axis": field.axes[axis],
                               "preview_size_xy_px": size}
    return {"directory": directory.name, "labels": mask_path.name, "overlays": overlays}

