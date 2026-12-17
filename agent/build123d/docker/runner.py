#!/usr/bin/env python3
"""Isolated subprocess runner for build123d scripts.

Executes a user/agent-supplied Python script inside the job directory,
extracts the resulting build123d shape, exports STEP / STL / 3MF / GLB,
computes geometric metrics, and renders a 4-view orthographic+isometric PNG
using headless software rendering (matplotlib Agg + Pillow).
"""

from __future__ import annotations

import io
import json
import math
import os
import sys
import time
import traceback
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from PIL import Image, ImageDraw, ImageFont

import build123d as b3d
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.OSD import OSD_ThreadPool
from OCP.StlAPI import StlAPI_Writer

# Prevent OCCT/TBB thread-pool deadlocks on high-core hosts inside --pids-limit containers
try:
    OSD_ThreadPool.DefaultPool_s().Init(1)
except Exception:
    pass


def _extract_shape(ns: dict[str, Any]) -> Any:
    """Resolve the output build123d object from script globals."""
    for key in ("result", "part", "assembly", "model", "shape"):
        if key in ns and ns[key] is not None:
            obj = ns[key]
            # Unwrap BuildPart / BuildSketch / BuildLine context managers if passed directly
            for attr in ("part", "sketch", "line"):
                if hasattr(obj, attr) and isinstance(obj, (b3d.BuildPart, b3d.BuildSketch, b3d.BuildLine)):
                    inner = getattr(obj, attr)
                    if inner is not None:
                        return inner
            return obj
    raise ValueError(
        "No output shape found. Assign your build123d Part/Compound/Solid to a variable named 'result' (or 'part'/'assembly'/'model'/'shape')."
    )


def _compute_metrics(shape: Any) -> dict[str, Any]:
    metrics: dict[str, Any] = {
        "type": type(shape).__name__,
    }
    try:
        bb = shape.bounding_box()
        metrics["bounding_box"] = {
            "min": [round(float(bb.min.X), 4), round(float(bb.min.Y), 4), round(float(bb.min.Z), 4)],
            "max": [round(float(bb.max.X), 4), round(float(bb.max.Y), 4), round(float(bb.max.Z), 4)],
            "size": [
                round(float(bb.size.X), 4),
                round(float(bb.size.Y), 4),
                round(float(bb.size.Z), 4),
            ],
        }
    except Exception as e:
        metrics["bounding_box_error"] = str(e)

    for prop in ("volume", "area"):
        try:
            val = getattr(shape, prop, None)
            if callable(val):
                val = val()
            if val is not None:
                metrics[prop] = round(float(val), 4)
        except Exception:
            pass

    try:
        solids = shape.solids() if hasattr(shape, "solids") else []
        metrics["solid_count"] = len(solids)
    except Exception:
        pass

    try:
        if hasattr(shape, "is_valid"):
            v = shape.is_valid
            metrics["is_valid"] = bool(v() if callable(v) else v)
    except Exception:
        pass

    return metrics


def _export_cad_files(shape: Any, job_dir: Path) -> tuple[list[str], list[str]]:
    exported: list[str] = []
    warnings: list[str] = []

    step_path = job_dir / "model.step"
    try:
        b3d.export_step(shape, str(step_path))
        if step_path.exists() and step_path.stat().st_size > 0:
            exported.append("model.step")
    except Exception as e:
        warnings.append(f"STEP export failed: {e}")

    stl_path = job_dir / "model.stl"
    try:
        # Use single-threaded OCCT meshing (theIsParallel=False) to avoid TBB/OCCT thread-pool
        # deadlocks inside resource-limited Docker containers (--pids-limit).
        BRepMesh_IncrementalMesh(shape.wrapped, 0.05, False, 0.1, False)
        writer = StlAPI_Writer()
        writer.ASCIIMode = False
        writer.Write(shape.wrapped, str(stl_path))
        if stl_path.exists() and stl_path.stat().st_size > 0:
            exported.append("model.stl")
    except Exception as e:
        warnings.append(f"STL export failed: {e}")

    # Convert STL -> GLB (and 3MF if supported) via trimesh for fast WebGL viewing & slicing
    glb_path = job_dir / "model.glb"
    mf_path = job_dir / "model.3mf"
    if stl_path.exists() and stl_path.stat().st_size > 0:
        try:
            mesh = trimesh.load(str(stl_path), force="mesh")
            if isinstance(mesh, trimesh.Trimesh) and len(mesh.faces) > 0:
                try:
                    mesh.export(str(mf_path))
                    if mf_path.exists() and mf_path.stat().st_size > 0:
                        exported.append("model.3mf")
                except Exception as e:
                    warnings.append(f"3MF export skipped: {e}")

                # Apply a clean neutral CAD material color for WebGL
                mesh.visual = trimesh.visual.ColorVisuals(
                    mesh=mesh,
                    face_colors=np.tile(np.array([150, 185, 220, 255], dtype=np.uint8), (len(mesh.faces), 1)),
                )
                mesh.export(str(glb_path))
                if glb_path.exists() and glb_path.stat().st_size > 0:
                    exported.append("model.glb")
        except Exception as e:
            warnings.append(f"GLB/3MF export failed: {e}")

    return exported, warnings


def _render_single_view(
    verts: np.ndarray,
    faces: np.ndarray,
    face_colors: np.ndarray,
    center: np.ndarray,
    half_extent: float,
    elev: float,
    azim: float,
    title: str,
) -> Image.Image:
    fig = plt.figure(figsize=(5.2, 5.2), dpi=130)
    fig.patch.set_facecolor("#141922")
    ax = fig.add_subplot(111, projection="3d")
    ax.set_facecolor("#141922")

    # Render all faces cleanly (only cap extreme high-poly models to avoid slow z-sort)
    max_faces = 25000
    if len(faces) > max_faces:
        idx = np.linspace(0, len(faces) - 1, max_faces, dtype=int)
        tris = verts[faces[idx]]
        cols = face_colors[idx]
    else:
        tris = verts[faces]
        cols = face_colors

    poly = Poly3DCollection(
        tris,
        facecolors=cols,
        edgecolors=(0.12, 0.16, 0.22, 0.18),
        linewidths=0.18,
    )
    ax.add_collection3d(poly)

    pad = half_extent * 1.15
    ax.set_xlim(center[0] - pad, center[0] + pad)
    ax.set_ylim(center[1] - pad, center[1] + pad)
    ax.set_zlim(center[2] - pad, center[2] + pad)
    try:
        ax.set_box_aspect((1, 1, 1))
    except Exception:
        pass

    ax.view_init(elev=elev, azim=azim)
    ax.set_title(title, color="#e6edf3", fontsize=11, pad=6, fontweight="bold")
    ax.set_xlabel("X (mm)", color="#9fb0c3", fontsize=8, labelpad=2)
    ax.set_ylabel("Y (mm)", color="#9fb0c3", fontsize=8, labelpad=2)
    ax.set_zlabel("Z (mm)", color="#9fb0c3", fontsize=8, labelpad=2)
    ax.tick_params(colors="#7c8ea3", labelsize=7)
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        try:
            axis.pane.set_facecolor((0.10, 0.13, 0.18, 0.55))
            axis.pane.set_edgecolor((0.25, 0.32, 0.42, 0.4))
        except Exception:
            pass

    buf = io.BytesIO()
    fig.savefig(buf, format="png", facecolor=fig.get_facecolor(), bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)
    buf.seek(0)
    return Image.open(buf).convert("RGB")


def _render_4view_png(stl_path: Path, out_png: Path, metrics: dict[str, Any], job_id: str) -> bool:
    if not stl_path.exists() or stl_path.stat().st_size == 0:
        return False

    mesh = trimesh.load(str(stl_path), force="mesh")
    if not isinstance(mesh, trimesh.Trimesh) or len(mesh.faces) == 0:
        return False

    verts = np.asarray(mesh.vertices, dtype=np.float64)
    faces = np.asarray(mesh.faces, dtype=np.int64)
    normals = np.asarray(mesh.face_normals, dtype=np.float64)

    # Simple directional + ambient Lambert shading for clear CAD readability
    light1 = np.array([0.45, -0.55, 0.70])
    light1 /= np.linalg.norm(light1)
    light2 = np.array([-0.50, 0.45, 0.35])
    light2 /= np.linalg.norm(light2)

    i1 = np.clip(normals @ light1, 0.0, 1.0)
    i2 = np.clip(normals @ light2, 0.0, 1.0)
    shade = np.clip(0.32 + 0.55 * i1 + 0.23 * i2, 0.18, 1.0)

    base = np.array([0.42, 0.68, 0.92])
    rgb = np.clip(shade[:, None] * base[None, :], 0.0, 1.0)
    rgba = np.concatenate([rgb, np.ones((len(faces), 1))], axis=1)

    vmin = verts.min(axis=0)
    vmax = verts.max(axis=0)
    center = 0.5 * (vmin + vmax)
    half_extent = float(max(np.max(vmax - vmin) * 0.5, 1e-3))

    views = [
        (28, -52, "ISO (3D)"),
        (90, -90, "TOP (+Z / XY)"),
        (0, -90, "FRONT (-Y / XZ)"),
        (0, 0, "RIGHT (+X / YZ)"),
    ]
    imgs = [
        _render_single_view(verts, faces, rgba, center, half_extent, elev, azim, title)
        for elev, azim, title in views
    ]

    w = max(im.width for im in imgs)
    h = max(im.height for im in imgs)
    header_h = 54
    canvas = Image.new("RGB", (w * 2, h * 2 + header_h), color=(15, 20, 28))

    positions = [(0, header_h), (w, header_h), (0, header_h + h), (w, header_h + h)]
    for im, (px, py) in zip(imgs, positions):
        canvas.paste(im, (px, py))

    draw = ImageDraw.Draw(canvas)
    bb = metrics.get("bounding_box", {})
    size = bb.get("size")
    vol = metrics.get("volume")
    dim_str = f"Size: {size[0]} x {size[1]} x {size[2]} mm" if size else "Size: N/A"
    vol_str = f"Volume: {vol} mm^3" if vol is not None else ""
    header_text = f"build123d preview  |  job={job_id}  |  {dim_str}  |  {vol_str}"

    font = ImageFont.load_default()
    draw.text((16, 18), header_text, fill=(230, 237, 243), font=font)
    draw.line([(0, header_h - 1), (w * 2, header_h - 1)], fill=(48, 60, 78), width=2)
    draw.line([(w, header_h), (w, header_h + h * 2)], fill=(48, 60, 78), width=1)
    draw.line([(0, header_h + h), (w * 2, header_h + h)], fill=(48, 60, 78), width=1)

    canvas.save(str(out_png), format="PNG", optimize=True)
    return out_png.exists() and out_png.stat().st_size > 0


def main() -> int:
    if len(sys.argv) < 4:
        print("Usage: runner.py <script_path> <job_dir> <input_dir>", file=sys.stderr)
        return 2

    script_path = Path(sys.argv[1]).resolve()
    job_dir = Path(sys.argv[2]).resolve()
    input_dir = Path(sys.argv[3]).resolve()
    job_id = job_dir.name

    t0 = time.perf_counter()
    result_meta: dict[str, Any] = {
        "ok": False,
        "job_id": job_id,
        "build123d_version": getattr(b3d, "__version__", "unknown"),
        "exported_files": [],
        "warnings": [],
        "metrics": {},
        "stdout": "",
        "error": None,
        "traceback": None,
        "elapsed_sec": 0.0,
    }

    stdout_buf = io.StringIO()
    orig_stdout = sys.stdout
    try:
        code = script_path.read_text(encoding="utf-8")
        compiled = compile(code, str(script_path), "exec")

        ns: dict[str, Any] = {
            "__name__": "__main__",
            "__file__": str(script_path),
            "INPUT_DIR": input_dir,
            "JOB_DIR": job_dir,
            "math": math,
            "b3d": b3d,
        }
        os.chdir(str(job_dir))

        sys.stdout = stdout_buf
        exec(compiled, ns, ns)
        sys.stdout = orig_stdout

        shape = _extract_shape(ns)
        metrics = _compute_metrics(shape)
        exported, warnings = _export_cad_files(shape, job_dir)

        png_path = job_dir / "preview_4view.png"
        stl_path = job_dir / "model.stl"
        try:
            if _render_4view_png(stl_path, png_path, metrics, job_id):
                exported.append("preview_4view.png")
        except Exception as e:
            warnings.append(f"4-view PNG render failed: {e}")

        result_meta["ok"] = True
        result_meta["metrics"] = metrics
        result_meta["exported_files"] = exported
        result_meta["warnings"] = warnings
    except Exception as e:
        sys.stdout = orig_stdout
        result_meta["ok"] = False
        result_meta["error"] = f"{type(e).__name__}: {e}"
        result_meta["traceback"] = traceback.format_exc()
    finally:
        sys.stdout = orig_stdout
        result_meta["stdout"] = stdout_buf.getvalue()[:8000]
        result_meta["elapsed_sec"] = round(time.perf_counter() - t0, 3)
        (job_dir / "meta.json").write_text(
            json.dumps(result_meta, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    return 0 if result_meta["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
