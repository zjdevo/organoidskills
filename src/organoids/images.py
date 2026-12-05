"""Read calibrated image planes or volumes and aligned instance labels."""

from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import tifffile


TIFF_SUFFIXES = {".tif", ".tiff"}
IMAGE_SUFFIXES = TIFF_SUFFIXES | {".png", ".jpg", ".jpeg"}
UNIT_TO_UM = {
    "µm": 1.0, "μm": 1.0, "um": 1.0, "micron": 1.0, "microns": 1.0,
    "nm": 0.001, "mm": 1000.0, "cm": 10_000.0, "m": 1_000_000.0,
}


@dataclass(frozen=True)
class Field:
    data: np.ndarray
    axes: str
    spacing: tuple[float, ...] | None  # Array order, in micrometres.
    spacing_source: str | None
    input_axes: str
    series: int
    channel: int | None
    time: int | None


def to_gray(rgb: np.ndarray) -> np.ndarray:
    if rgb.shape[-1] not in (3, 4):
        raise ValueError("RGB images must have three color samples and optional alpha")
    return np.einsum("...c,c->...", rgb[..., :3], [0.299, 0.587, 0.114]).astype(np.float32)


def finite_range(data: np.ndarray) -> tuple[float, float]:
    low, high = float(data.min()), float(data.max())
    if not np.isfinite([low, high]).all():
        raise ValueError("image contains non-finite intensity values")
    return low, high


def normalize(data: np.ndarray) -> np.ndarray:
    low, high = finite_range(data)
    if low == high:
        return np.zeros(data.shape, dtype=np.float32)
    return (data.astype(np.float32) - low) / (high - low)


def _physical_metadata(tiff: tifffile.TiffFile, series_index: int) -> tuple[dict[str, float], str]:
    if tiff.ome_metadata:
        root = ElementTree.fromstring(tiff.ome_metadata)
        images = root.findall("{*}Image")
        pixels = images[series_index].find("{*}Pixels") if series_index < len(images) else None
        if pixels is None:
            return {}, "OME-TIFF"
        sizes = {}
        for axis in "XYZ":
            key = f"PhysicalSize{axis}"
            if key in pixels.attrib:
                unit = pixels.get(f"{key}Unit", "µm")
                if unit in UNIT_TO_UM:
                    sizes[axis] = float(pixels.attrib[key]) * UNIT_TO_UM[unit]
        return sizes, "OME-TIFF"

    imagej = tiff.imagej_metadata or {}
    unit = str(imagej.get("unit", "")).lower()
    page = tiff.series[series_index].pages[0]
    resolution_unit = page.tags.valueof("ResolutionUnit", 1)
    xy_conversion = {2: 25_400.0, 3: 10_000.0}.get(resolution_unit)
    if xy_conversion is None:
        xy_conversion = UNIT_TO_UM.get(unit)
    sizes = {}
    if xy_conversion is not None:
        for axis in "XY":
            resolution = page.tags.valueof(f"{axis}Resolution")
            if resolution and resolution[0] > 0 and resolution[1] > 0:
                sizes[axis] = xy_conversion * resolution[1] / resolution[0]
    if "spacing" in imagej and unit in UNIT_TO_UM:
        sizes["Z"] = float(imagej["spacing"]) * UNIT_TO_UM[unit]
    return sizes, "ImageJ TIFF" if imagej else "TIFF resolution"


def _resolved_spacing(target_axes, metadata, metadata_source, spacing_xyz):
    if spacing_xyz is not None:
        if len(spacing_xyz) != len(target_axes) or any(
            not np.isfinite(value) or value <= 0 for value in spacing_xyz
        ):
            raise ValueError(f"provide {len(target_axes)} finite positive spacings in X,Y[,Z] order")
        for axis, value in zip(reversed(target_axes), spacing_xyz):
            if axis in metadata and not np.isclose(value, metadata[axis], rtol=1e-3, atol=0):
                raise ValueError(f"supplied {axis} spacing {value:g} µm conflicts with image metadata {metadata[axis]:g} µm")
        return tuple(reversed(spacing_xyz)), "supplied"

    if all(axis in metadata for axis in target_axes):
        spacing = tuple(metadata[axis] for axis in target_axes)
        if any(not np.isfinite(value) or value <= 0 for value in spacing):
            raise ValueError("image metadata contains an invalid physical spacing")
        return spacing, metadata_source
    if len(target_axes) == 3:
        raise ValueError("3D analysis requires calibrated X, Y and Z spacings in metadata or --spacing-um X,Y,Z")
    return None, None


def _index_axis(data, axes, letter, index, flag):
    if letter not in axes:
        if index is not None:
            raise ValueError(f"{flag} was supplied but the image has no {letter} axis")
        return data, axes, None
    axis = axes.index(letter)
    size = data.shape[axis]
    if index is None:
        if size != 1:
            raise ValueError(f"the {letter} axis has {size} entries; choose one with {flag} (zero-based)")
        index = 0
    if not 0 <= index < size:
        raise ValueError(f"{flag} {index} is out of range for axis {letter} of size {size}")
    selection = [slice(None)] * data.ndim
    selection[axis] = index
    return data[tuple(selection)], axes.replace(letter, ""), index


def _layout(recorded, override, ndim):
    if override is None:
        return recorded
    override = override.upper()
    if len(override) != ndim or set(override) - set("TCZYXS") or len(set(override)) != ndim:
        raise ValueError("--axes must give one distinct T,C,Z,Y,X,S label for each stored axis")
    if any(old in "TCZYXS" and old != new for old, new in zip(recorded, override, strict=True)):
        raise ValueError(f"--axes {override} conflicts with file axes {recorded}")
    return override


def read_field(path: Path, dimension: int, *, axes=None, series=None, channel=None, time=None,
               spacing_xyz=None) -> Field:
    target_axes = "YX" if dimension == 2 else "ZYX"
    if path.suffix.lower() in TIFF_SUFFIXES:
        with tifffile.TiffFile(path) as tiff:
            if series is None and len(tiff.series) != 1:
                raise ValueError("TIFF contains multiple series; choose --series (zero-based)")
            series = 0 if series is None else series
            if not 0 <= series < len(tiff.series):
                raise ValueError(f"--series {series} is out of range")
            image = tiff.series[series]
            input_axes = _layout(image.axes, axes, len(image.shape))
            metadata, source = _physical_metadata(tiff, series)
            spacing, source = _resolved_spacing(target_axes, metadata, source, spacing_xyz)
            data = image.asarray()
    else:
        if dimension != 2 or any(value is not None for value in (series, channel, time, axes)):
            raise ValueError("PNG and JPEG support only a single 2D image without axis selectors")
        with Image.open(path) as image:
            if getattr(image, "n_frames", 1) != 1:
                raise ValueError("expected a single image plane")
            if image.mode in {"P", "CMYK", "LA", "YCbCr"}:
                image = image.convert("RGB")
            data = np.asarray(image)
        input_axes = "YXS" if data.ndim == 3 else "YX"
        spacing, source = _resolved_spacing(target_axes, {}, None, spacing_xyz)
        series = 0

    data, selected_axes, time = _index_axis(data, input_axes, "T", time, "--time")
    data, selected_axes, channel = _index_axis(data, selected_axes, "C", channel, "--channel")
    if "S" in selected_axes and dimension == 2:
        data = to_gray(np.moveaxis(data, selected_axes.index("S"), -1))
        selected_axes = selected_axes.replace("S", "")
    if sorted(selected_axes) != sorted(target_axes):
        raise ValueError(f"expected {target_axes} after series, channel and time selection; found {selected_axes}; "
                         "declare ambiguous TIFF axes with --axes or supply a single-plane image")
    data = np.transpose(data, [selected_axes.index(axis) for axis in target_axes])
    if not data.size or (dimension == 3 and data.shape[0] < 2):
        raise ValueError(f"expected a nonempty {target_axes} image with at least two Z slices for 3D")
    finite_range(data)
    return Field(data, target_axes, spacing, source, input_axes, series, channel, time)


def read_labels(path: Path, *, binary: bool = False) -> np.ndarray:
    if path.suffix.lower() in TIFF_SUFFIXES:
        with tifffile.TiffFile(path) as tiff:
            if len(tiff.series) != 1:
                raise ValueError("label TIFF must contain a single series")
            series = tiff.series[0]
            allowed_axes = {"YX", "ZYX", "QYX", "IYX"}
            if series.axes not in allowed_axes:
                raise ValueError(f"label TIFF must be a YX plane or an ordered ZYX stack; found {series.axes}")
            data = series.asarray()
    elif path.suffix.lower() == ".png":
        with Image.open(path) as image:
            if getattr(image, "n_frames", 1) != 1:
                raise ValueError("label PNG must contain a single image")
            data = np.asarray(image)
    else:
        raise ValueError("label files must be integer TIFF or grayscale PNG")

    if data.ndim not in (2, 3) or not data.size or data.dtype.kind not in "uib" or data.min() < 0:
        raise ValueError("labels must be a nonempty 2D/3D array of nonnegative integers with background 0")
    if binary:
        values = np.unique(data)
        if np.count_nonzero(values) > 1:
            raise ValueError("binary mask has more than one nonzero value")
        return ndi.label(data != 0, ndi.generate_binary_structure(data.ndim, data.ndim))[0]
    if data.max() > np.iinfo(np.uint32).max:
        raise ValueError("label IDs must fit uint32")
    return data.astype(np.uint32, copy=False)

