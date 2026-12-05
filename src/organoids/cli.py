"""Command-line entry point for local segmentation and morphometry."""

import argparse
from datetime import datetime, timezone
from importlib.metadata import version
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from xml.etree.ElementTree import ParseError

from .benchmark import benchmark
from .images import Field, IMAGE_SUFFIXES, read_field, read_labels
from .report import (FIELD_COLUMNS, OBJECT_COLUMNS, SAMPLE_COLUMNS, measurements, read_csv, save_images,
                     sha256, write_csv, write_json)
from .segment import BrightfieldSegmenter, Segmentation, default_model_path, fluorescence_3d, install_model


def _spacing(value: str) -> tuple[float, ...]:
    try:
        result = tuple(float(part) for part in value.split(","))
    except ValueError as error:
        raise ValueError("spacing must be X,Y or X,Y,Z in µm") from error
    if len(result) not in (2, 3) or any(not math.isfinite(item) or item <= 0 for item in result):
        raise ValueError("spacing must contain two or three finite positive values in X,Y[,Z] order")
    return result


def _float_at_least(value: str, low: float, high: float = math.inf) -> float:
    number = float(value)
    if not math.isfinite(number) or not low <= number <= high:
        raise argparse.ArgumentTypeError(f"expected a finite number between {low:g} and {high:g}")
    return number


def _nonnegative_int(value: str) -> int:
    number = int(value)
    if number < 0:
        raise argparse.ArgumentTypeError("expected a nonnegative integer")
    return number


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="organoids", description=__doc__)
    parser.add_argument("--version", action="version", version=version("organoidskills"))
    commands = parser.add_subparsers(dest="command", required=True)

    setup = commands.add_parser("setup-model", help="Install and verify the pinned OrganoID LiteRT model")
    setup.add_argument("--model", type=Path, default=default_model_path())

    analyze = commands.add_parser("analyze", help="Segment and measure local images or existing masks")
    analyze.add_argument("--input", type=Path, required=True, help="Image file or nonrecursive image directory")
    analyze.add_argument("--out", type=Path, required=True, help="New or empty run directory")
    analyze.add_argument("--mode", choices=("brightfield-2d", "fluorescence-3d"), required=True)
    analyze.add_argument("--samples", type=Path, help="CSV with paths, selectors and sample metadata")
    masks = analyze.add_mutually_exclusive_group()
    masks.add_argument("--mask", type=Path, help="Existing aligned mask for a single image")
    masks.add_argument("--mask-dir", type=Path, help="One same-stem TIFF or PNG mask per selected image")
    analyze.add_argument("--mask-kind", choices=("labels", "binary"), default="labels")
    analyze.add_argument("--model", type=Path, default=default_model_path())
    analyze.add_argument("--axes", help="Stored TIFF axes, e.g. ZYX for an untyped TIFF stack")
    for selector in ("series", "channel", "time"):
        analyze.add_argument(f"--{selector}", type=_nonnegative_int, help="Zero-based TIFF selector")
    analyze.add_argument("--spacing-um", type=_spacing, help="X,Y or X,Y,Z in µm")
    analyze.add_argument("--threshold", type=lambda value: _float_at_least(value, 0, 1),
                         help="Belief threshold in 2D or normalized fluorescence threshold in 3D")
    analyze.add_argument("--min-size", type=_nonnegative_int, help="Smallest candidate in native pixels or voxels")
    analyze.add_argument("--sigma-um", type=lambda value: _float_at_least(value, 0), default=1.0,
                         help="3D Gaussian standard deviation in µm (default: 1)")
    analyze.add_argument("--seed-prominence-um", type=lambda value: _float_at_least(value, 1e-12),
                         help="Enable 3D watershed splitting using this distance prominence in µm")
    analyze.add_argument("--min-focus", type=lambda value: _float_at_least(value, 0),
                         help="Flag 2D focus scores below a locally chosen cutoff")

    evaluate = commands.add_parser("benchmark", help="Compare predicted and reference instance masks")
    evaluate.add_argument("--pairs", type=Path, required=True, help="CSV of prediction and reference paths")
    evaluate.add_argument("--out", type=Path, required=True, help="New JSON results file")
    evaluate.add_argument("--iou", type=lambda value: _float_at_least(value, 1e-12, 1), default=0.5)
    return parser


def _jobs(args) -> tuple[Path, list[tuple[Path, dict]]]:
    source = args.input.resolve(strict=True)
    root = source if source.is_dir() else source.parent
    if source.is_dir():
        inputs = [path for path in sorted(source.iterdir())
                  if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES]
    elif source.suffix.lower() in IMAGE_SUFFIXES:
        inputs = [source]
    else:
        raise ValueError(f"unsupported input image: {source}")
    if args.mask and source.is_dir():
        raise ValueError("--mask requires one input file; use --mask-dir or the samples CSV for batches")
    if args.mask_dir and not args.mask_dir.is_dir():
        raise ValueError(f"mask directory does not exist: {args.mask_dir}")
    if args.samples:
        covered = {}
        for row in read_csv(args.samples, {"image"}):
            path = root / row["image"]
            if path not in inputs or path in covered:
                raise ValueError(f"unknown or duplicate image in samples CSV: {row['image']}")
            covered[path] = row
        inputs = [path for path in inputs if path in covered]
    else:
        covered = {}
    if not inputs:
        raise ValueError("no supported image files selected")
    return root, [(path, covered.get(path, {})) for path in inputs]


def _selection(args, row: dict) -> dict:
    options = {key: row.get(key) or getattr(args, key) for key in ("axes", "series", "channel", "time", "spacing_um")}
    for key in ("series", "channel", "time"):
        if isinstance(options[key], str):
            try:
                options[key] = _nonnegative_int(options[key])
            except (ValueError, argparse.ArgumentTypeError) as error:
                raise ValueError(f"invalid samples CSV selector {key}: {options[key]}") from error
    spacing = options.pop("spacing_um")
    options["spacing_xyz"] = _spacing(spacing) if isinstance(spacing, str) else spacing
    return options


def _mask_for(args, path: Path, row: dict) -> Path | None:
    if row.get("mask"):
        return args.samples.parent / row["mask"]
    if args.mask is not None:
        return args.mask
    if args.mask_dir is not None:
        stem = path.stem.casefold().removesuffix(".ome")
        choices = [candidate for candidate in args.mask_dir.iterdir() if candidate.is_file()
                   and candidate.suffix.lower() in {".tif", ".tiff", ".png"}
                   and candidate.stem.casefold().removesuffix(".ome") == stem]
        if len(choices) != 1:
            raise ValueError(f"expected one same-stem mask for {path.name}; found {len(choices)}")
        return choices[0]
    return None


def _measure_imported(mask: Path, kind: str, field: Field) -> Segmentation:
    if kind not in {"labels", "binary"}:
        raise ValueError(f"unknown mask_kind: {kind}")
    labels = read_labels(mask, binary=kind == "binary")
    if labels.shape != field.data.shape:
        raise ValueError(f"mask shape {labels.shape} differs from selected image geometry {field.data.shape}")
    return Segmentation(labels, f"imported-{kind}", {"mask_kind": kind, "holes": "as supplied"})


def analyze(args) -> int:
    dimension = 2 if args.mode == "brightfield-2d" else 3
    if dimension == 2 and (args.seed_prominence_um is not None or args.sigma_um != 1):
        raise ValueError("--seed-prominence-um and --sigma-um are 3D options")
    if dimension == 3 and args.min_focus is not None:
        raise ValueError("--min-focus is supported for 2D images")
    root, jobs = _jobs(args)
    output = args.out.resolve()
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise ValueError(f"run directory must be empty: {output}")

    objects, fields, records = [], [], []
    segmenter = None
    model_error = None
    for index, (path, row) in enumerate(jobs, 1):
        field_id = f"field-{index:04d}"
        sample = {"field_id": field_id, "image": path.relative_to(root).as_posix(),
                  **{key: row[key] for key in SAMPLE_COLUMNS if row.get(key)}}
        record = {**sample, "input_path": str(path.resolve())}
        try:
            mask = _mask_for(args, path, row)
            field = read_field(path, dimension, **_selection(args, row))
            record["input_sha256"] = sha256(path)
            if mask is not None:
                result = _measure_imported(mask, row.get("mask_kind") or args.mask_kind, field)
                record.update(mask_path=str(mask.resolve()), mask_sha256=sha256(mask))
            elif dimension == 2:
                if model_error is not None:
                    raise ValueError(model_error)
                if segmenter is None:
                    try:
                        segmenter = BrightfieldSegmenter(args.model)
                    except (OSError, ImportError, RuntimeError, ValueError) as error:
                        model_error = str(error)
                        raise ValueError(model_error) from error
                result = segmenter.run(field.data, args.threshold, args.min_size)
            else:
                result = fluorescence_3d(field.data, field.spacing, threshold=args.threshold, minimum_size=args.min_size,
                                         sigma_um=args.sigma_um, seed_prominence_um=args.seed_prominence_um)

            object_rows, field_row = measurements(field, result, sample, args.min_focus)
            with TemporaryDirectory(prefix=".field-", dir=output) as stage:
                staged_field = Path(stage) / field_id
                images = save_images(staged_field, field_id, field, result.labels)
                staged_field.replace(output / field_id)
            record.update(input_axes=field.input_axes, image_axes=field.axes,
                          image_shape=field.data.shape, series=field.series, channel=field.channel, time=field.time,
                          spacing_source=field.spacing_source, method_settings=result.settings, outputs=images)
            objects.extend(object_rows)
        except (ValueError, OSError, RuntimeError, ParseError, IndexError, KeyError) as error:
            field_row = {**sample, "dimension": dimension, "status": "error", "error": str(error)}
            print(f"{field_id} {sample['image']}: {error}", file=sys.stderr)
        record.update(field_row)
        fields.append(field_row)
        records.append(record)

    write_csv(output / "objects.csv", OBJECT_COLUMNS, objects)
    write_csv(output / "fields.csv", FIELD_COLUMNS, fields)
    dependencies = ("organoidskills", "ai-edge-litert", "numpy", "scipy", "scikit-image", "pillow", "tifffile", "imagecodecs")
    write_json(output / "run.json", {"schema_version": 1, "created_utc": datetime.now(timezone.utc).isoformat(),
                                     "mode": args.mode, "focus_min": args.min_focus,
                                     "software": {name: version(name) for name in dependencies}, "fields": records})
    errors = sum(row["status"] == "error" for row in fields)
    print(f"{len(fields) - errors}/{len(fields)} fields measured; {len(objects)} candidate objects. {output}")
    return int(errors != 0)


def main(argv=None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "analyze":
            return analyze(args)
        if args.command == "setup-model":
            install_model(args.model)
            print(f"Verified OrganoID model: {args.model}")
        else:
            benchmark(args.pairs, args.out, args.iou)
            print(f"Wrote benchmark: {args.out}")
    except (OSError, ValueError) as error:
        parser.exit(1, f"organoids: {error}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

