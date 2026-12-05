"""Evaluate instance masks with one-to-one overlap matching."""

from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

from .images import read_labels
from .report import read_csv, write_json


def compare(prediction: np.ndarray, reference: np.ndarray, threshold: float) -> dict:
    if prediction.shape != reference.shape:
        raise ValueError(f"prediction shape {prediction.shape} differs from reference {reference.shape}")
    pred_ids, pred_sizes = np.unique(prediction[prediction > 0], return_counts=True)
    ref_ids, ref_sizes = np.unique(reference[reference > 0], return_counts=True)
    tp = 0
    ious, dice, relative_errors = [], [], []
    overlap = (prediction > 0) & (reference > 0)
    if overlap.any():
        pred_index = np.searchsorted(pred_ids, prediction[overlap])
        ref_index = np.searchsorted(ref_ids, reference[overlap])
        pair_id = pred_index * len(ref_ids) + ref_index
        pair_ids, counts = np.unique(pair_id, return_counts=True)
        row, col = np.divmod(pair_ids, len(ref_ids))
        intersection = np.zeros((len(pred_ids), len(ref_ids)), dtype=float)
        intersection[row, col] = counts
        size_sum = pred_sizes[:, None] + ref_sizes[None, :]
        iou = intersection / (size_sum - intersection)
        eligible = iou >= threshold
        # A valid additional match outweighs the full possible IoU tie-break sum.
        scores = np.where(eligible, min(iou.shape) + 1 + iou, 0)
        row, col = linear_sum_assignment(scores, maximize=True)
        valid = eligible[row, col]
        row, col = row[valid], col[valid]
        tp = len(row)
        ious = iou[row, col].tolist()
        dice = (2 * intersection[row, col] / size_sum[row, col]).tolist()
        relative_errors = (np.abs(pred_sizes[row] - ref_sizes[col]) / ref_sizes[col]).tolist()
    return {"dimension": prediction.ndim, "predicted_objects": len(pred_ids), "reference_objects": len(ref_ids),
            "true_positives": tp, "false_positives": len(pred_ids) - tp, "false_negatives": len(ref_ids) - tp,
            "signed_count_error": len(pred_ids) - len(ref_ids), "matched_iou": ious, "matched_dice": dice,
            "matched_relative_size_error": relative_errors}


def _aggregate(rows: list[dict]) -> dict:
    tp, fp, fn = (sum(row[key] for row in rows) for key in ("true_positives", "false_positives", "false_negatives"))
    denominator = 2 * tp + fp + fn
    ious = [value for row in rows for value in row["matched_iou"]]
    dice = [value for row in rows for value in row["matched_dice"]]
    relative_errors = [value for row in rows for value in row["matched_relative_size_error"]]
    return {"fields": len(rows), "true_positives": tp, "false_positives": fp, "false_negatives": fn,
            "object_f1": 2 * tp / denominator if denominator else None,
            "matched_mean_iou": float(np.mean(ious)) if ious else None,
            "matched_median_iou": float(np.median(ious)) if ious else None,
            "matched_median_dice": float(np.median(dice)) if dice else None,
            "matched_median_relative_size_error": float(np.median(relative_errors)) if relative_errors else None,
            "count_mae": float(np.mean([abs(row["signed_count_error"]) for row in rows])),
            "signed_count_error": sum(row["signed_count_error"] for row in rows)}


def benchmark(pairs: Path, output: Path, threshold: float) -> None:
    entries = read_csv(pairs, {"prediction", "reference"})
    if not entries:
        raise ValueError("benchmark requires at least one prediction/reference pair")
    if output.exists():
        raise ValueError(f"benchmark output already exists: {output}")

    fields = []
    groups = defaultdict(list)
    for entry in entries:
        prediction = read_labels(pairs.parent / entry["prediction"])
        reference_kind = entry.get("reference_kind", "") or "labels"
        if reference_kind not in {"labels", "binary"}:
            raise ValueError(f"unknown reference_kind: {reference_kind}")
        reference = read_labels(pairs.parent / entry["reference"], binary=reference_kind == "binary")
        metrics = compare(prediction, reference, threshold)
        domain = entry.get("domain", "") or "unspecified"
        record = {"domain": domain, "prediction": entry["prediction"], "reference": entry["reference"],
                  "reference_kind": reference_kind, **metrics}
        groups[(domain, metrics["dimension"])].append(record)
        fields.append(record)

    summaries = [{"domain": domain, "dimension": dimension, **_aggregate(rows)}
                 for (domain, dimension), rows in sorted(groups.items())]
    output.parent.mkdir(parents=True, exist_ok=True)
    write_json(output, {"iou_threshold": threshold, "groups": summaries, "fields": fields})

