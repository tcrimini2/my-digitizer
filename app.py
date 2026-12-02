import base64
import colorsys
import csv
import hashlib
import io
import math
from typing import Any, TypedDict

import pandas as pd
import streamlit as st
from PIL import Image, ImageDraw, ImageFont, ImageOps, UnidentifiedImageError
from streamlit.components.v2 import component


class Calibration(TypedDict):
    origin: tuple[float, float] | None
    x_reference: tuple[float, float] | None
    y_reference: tuple[float, float] | None


class CompleteCalibration(TypedDict):
    origin: tuple[float, float]
    x_reference: tuple[float, float]
    y_reference: tuple[float, float]


COLORS = [
    "#E4572E",
    "#3977C5",
    "#2A9D70",
    "#8B5CF6",
    "#D18B00",
    "#D14D8B",
    "#168C9B",
    "#697386",
]

THEME_PALETTES: dict[str, dict[str, dict[str, str]]] = {
    "Cloud": {
        "light": {
            "page-bg": "#E1F0FF",
            "page-tint": "#D5EBF2",
            "accent": "#2878B8",
            "accent-hover": "#1D5F96",
            "accent-contrast": "#FFFFFF",
            "accent-hover-contrast": "#FFFFFF",
        },
        "dark": {
            "page-bg": "#192D42",
            "page-tint": "#244052",
            "accent": "#68B5EA",
            "accent-hover": "#91CCF3",
            "accent-contrast": "#10252A",
            "accent-hover-contrast": "#10252A",
        },
    },
    "Ocean": {
        "light": {
            "page-bg": "#C9E4FA",
            "page-tint": "#B8D8F2",
            "accent": "#1674B5",
            "accent-hover": "#105A90",
            "accent-contrast": "#FFFFFF",
            "accent-hover-contrast": "#FFFFFF",
        },
        "dark": {
            "page-bg": "#102D4A",
            "page-tint": "#194568",
            "accent": "#5CA9E8",
            "accent-hover": "#87C5F5",
            "accent-contrast": "#10252A",
            "accent-hover-contrast": "#10252A",
        },
    },
    "Mint": {
        "light": {
            "page-bg": "#D0F0DF",
            "page-tint": "#BCE8D0",
            "accent": "#21865A",
            "accent-hover": "#176B46",
            "accent-contrast": "#FFFFFF",
            "accent-hover-contrast": "#FFFFFF",
        },
        "dark": {
            "page-bg": "#123B2A",
            "page-tint": "#1D5039",
            "accent": "#55C88A",
            "accent-hover": "#83DDAA",
            "accent-contrast": "#10252A",
            "accent-hover-contrast": "#10252A",
        },
    },
    "Lavender": {
        "light": {
            "page-bg": "#E5D5FA",
            "page-tint": "#D8C5F0",
            "accent": "#7953B8",
            "accent-hover": "#624092",
            "accent-contrast": "#FFFFFF",
            "accent-hover-contrast": "#FFFFFF",
        },
        "dark": {
            "page-bg": "#302044",
            "page-tint": "#49305F",
            "accent": "#B18AE8",
            "accent-hover": "#C7A9F0",
            "accent-contrast": "#211832",
            "accent-hover-contrast": "#211832",
        },
    },
    "Sand": {
        "light": {
            "page-bg": "#F8DFC0",
            "page-tint": "#F0D0A5",
            "accent": "#A86A20",
            "accent-hover": "#855218",
            "accent-contrast": "#000000",
            "accent-hover-contrast": "#FFFFFF",
        },
        "dark": {
            "page-bg": "#3D2B19",
            "page-tint": "#594027",
            "accent": "#E4A95F",
            "accent-hover": "#F0C17E",
            "accent-contrast": "#2B1D0D",
            "accent-hover-contrast": "#2B1D0D",
        },
    },
}

BASE_THEME_COLORS: dict[str, dict[str, str]] = {
    "light": {
        "surface": "#FFFFFF",
        "surface-soft": "#F7FAFC",
        "text": "#193047",
        "heading": "#123047",
        "muted": "#526A7F",
        "border": "#D7E2EB",
        "info-bg": "#EAF5F5",
        "info-border": "#C9E4E3",
        "info-text": "#245563",
        "warning-bg": "#FFF5DF",
        "warning-border": "#E9D5A5",
        "warning-text": "#75520D",
        "success-bg": "#E8F6EE",
        "success-border": "#BFE3CC",
        "success-text": "#195A35",
        "error-bg": "#FDECEC",
        "error-border": "#F0C3C3",
        "error-text": "#7D2929",
        "table-bg": "#FFFFFF",
        "table-alt": "#F9FBFC",
        "table-header": "#F1F5F8",
        "table-selected": "#E7F2F3",
        "table-light": "#75899A",
    },
    "dark": {
        "surface": "#1C2936",
        "surface-soft": "#243443",
        "text": "#E8EEF4",
        "heading": "#F3F7FA",
        "muted": "#B2C0CE",
        "border": "#3A4B5B",
        "info-bg": "#1D3840",
        "info-border": "#315761",
        "info-text": "#C9E6E9",
        "warning-bg": "#3A301D",
        "warning-border": "#61512A",
        "warning-text": "#F3DF9D",
        "success-bg": "#1E382B",
        "success-border": "#335840",
        "success-text": "#C6E9D1",
        "error-bg": "#3B2528",
        "error-border": "#684046",
        "error-text": "#F0C4C9",
        "table-bg": "#182530",
        "table-alt": "#1D2D3A",
        "table-header": "#263846",
        "table-selected": "#324A58",
        "table-light": "#92A5B5",
    },
}

THEME_STYLES = """
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(145deg, var(--page-bg) 0%, var(--surface) 58%, var(--page-tint) 100%);
        color: var(--text);
    }
    [data-testid="stHeader"] {
        background: var(--surface);
    }
    [data-testid="stSidebar"] {
        background: var(--surface);
        border-right: 1px solid var(--border);
    }
    .block-container {
        max-width: 1500px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }
    h1 {
        color: var(--heading) !important;
        font-size: clamp(2rem, 4vw, 2.8rem) !important;
        font-weight: 750 !important;
        letter-spacing: -0.045em !important;
        margin-bottom: 0.15rem !important;
    }
    h2, h3 {
        color: var(--heading) !important;
        font-weight: 680 !important;
        letter-spacing: -0.02em;
    }
    [data-testid="stAppViewContainer"] p,
    [data-testid="stSidebar"] p,
    [data-testid="stAppViewContainer"] label,
    [data-testid="stSidebar"] label {
        color: var(--text);
    }
    [data-testid="stCheckbox"] label {
        color: var(--text) !important;
    }
    [data-testid="stCheckbox"] label:has(input[role="switch"]) > div:first-of-type {
        background: var(--surface-soft) !important;
    }
    [data-testid="stCheckbox"] label:has(input[role="switch"]) > div:first-of-type > div {
        background: var(--muted) !important;
    }
    [data-testid="stCheckbox"] label:has(input[role="switch"]:checked) > div:first-of-type {
        background: var(--accent) !important;
    }
    [data-testid="stCheckbox"] label:has(input[role="switch"]:checked) > div:first-of-type > div {
        background: var(--accent-contrast) !important;
    }
    button[aria-label^="Help for"] {
        color: var(--muted) !important;
    }
    button[aria-label^="Help for"] svg {
        color: var(--muted) !important;
        stroke: var(--muted) !important;
    }
    button[aria-label^="Help for"]:hover,
    button[aria-label^="Help for"]:hover svg {
        color: var(--accent) !important;
        stroke: var(--accent) !important;
    }
    [data-testid="stCaptionContainer"] p,
    [data-testid="stWidgetLabel"] p,
    [data-testid="stSlider"] p {
        color: var(--muted) !important;
    }
    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input,
    [data-testid="stSelectbox"] [role="combobox"],
    [data-baseweb="input"] input {
        color: var(--text) !important;
        background: var(--surface) !important;
        border-color: var(--border) !important;
        border-radius: 0.65rem !important;
    }
    [data-testid="stSelectbox"] [role="combobox"] * {
        color: var(--text) !important;
    }
    [data-baseweb="popover"],
    [data-baseweb="menu"],
    [data-baseweb="popover"] [role="option"] {
        background: var(--surface) !important;
        color: var(--text) !important;
    }
    [data-baseweb="popover"] [role="option"]:hover {
        background: var(--surface-soft) !important;
    }
    [data-testid="stFileUploaderDropzone"] {
        background: var(--surface-soft) !important;
        border: 1px dashed var(--border) !important;
        border-radius: 0.9rem;
    }
    [data-testid="stFileUploaderDropzone"] button {
        min-height: 2.65rem;
        border: 1px solid var(--accent) !important;
        border-radius: 0.75rem !important;
        background: var(--accent) !important;
        color: var(--accent-contrast) !important;
        transition: border-color 120ms ease, box-shadow 120ms ease, transform 120ms ease;
    }
    [data-testid="stFileUploaderDropzone"] button p,
    [data-testid="stFileUploaderDropzone"] button [data-testid="stIconMaterial"] {
        color: var(--accent-contrast) !important;
    }
    [data-testid="stFileUploaderDropzone"] button:hover {
        border-color: var(--accent-hover) !important;
        background: var(--accent-hover) !important;
        color: var(--accent-hover-contrast) !important;
        box-shadow: 0 4px 14px var(--accent-shadow);
    }
    [data-testid="stFileUploaderDropzone"] button:hover p,
    [data-testid="stFileUploaderDropzone"] button:hover [data-testid="stIconMaterial"] {
        color: var(--accent-hover-contrast) !important;
    }
    [data-testid="stFileUploaderDropzoneInstructions"],
    [data-testid="stFileUploaderDropzoneInstructions"] * {
        color: var(--muted) !important;
    }
    .stButton > button,
    [data-testid="stDownloadButton"] > button {
        min-height: 2.65rem;
        border: 1px solid var(--border);
        border-radius: 0.75rem;
        background: var(--surface);
        color: var(--text);
        font-weight: 600;
        transition: border-color 120ms ease, box-shadow 120ms ease, transform 120ms ease;
    }
    .stButton > button:hover,
    [data-testid="stDownloadButton"] > button:hover {
        border-color: var(--accent) !important;
        background: var(--surface-soft);
        color: var(--accent-hover) !important;
        box-shadow: 0 4px 14px var(--accent-shadow);
        transform: translateY(-1px);
    }
    .stButton > button[kind="primary"],
    [data-testid="stDownloadButton"] > button {
        background: var(--accent);
        border-color: var(--accent);
        color: var(--accent-contrast);
    }
    .stButton > button[kind="primary"]:hover,
    [data-testid="stDownloadButton"] > button:hover {
        background: var(--accent-hover) !important;
        border-color: var(--accent-hover) !important;
        color: var(--accent-hover-contrast) !important;
    }
    [data-testid="stDownloadButton"] > button p {
        color: inherit !important;
    }
    [data-testid="stHeader"] [data-testid^="stBaseButton-"],
    [data-testid="stMainMenuButton"],
    [data-testid="stAppDeployButton"] button,
    [data-testid="stToolbar"] button,
    [data-testid="stStatusWidget"] button {
        color: var(--text) !important;
        background: transparent !important;
        border: 1px solid transparent !important;
        border-radius: 0.65rem !important;
    }
    [data-testid="stHeader"] [data-testid^="stBaseButton-"]:hover,
    [data-testid="stMainMenuButton"]:hover,
    [data-testid="stAppDeployButton"] button:hover,
    [data-testid="stToolbar"] button:hover,
    [data-testid="stStatusWidget"] button:hover {
        color: var(--text) !important;
        background: var(--accent-shadow) !important;
        border-color: var(--border) !important;
    }
    [data-testid="stToolbar"] {
        background: transparent;
        color: var(--text);
    }
    [data-testid="stToolbar"] button,
    [data-testid="stStatusWidget"] button {
        color: var(--text) !important;
        background: transparent !important;
        border: 1px solid transparent !important;
        border-radius: 0.6rem !important;
    }
    [data-testid="stToolbar"] button:hover,
    [data-testid="stStatusWidget"] button:hover {
        color: var(--text) !important;
        background: var(--accent-shadow) !important;
        border-color: var(--border) !important;
    }
    [data-testid="stToolbar"] svg,
    [data-testid="stStatusWidget"] svg {
        color: currentColor;
    }
    button[data-testid="stExpandSidebarButton"],
    [data-testid="stSidebarCollapseButton"] button,
    [data-testid="stBaseButton-header"][aria-label="Expand sidebar"],
    [data-testid="stBaseButton-header"][aria-label="Collapse sidebar"] {
        min-width: 2.5rem;
        border: 1px solid var(--accent) !important;
        border-radius: 0.65rem !important;
        background: var(--accent) !important;
        color: var(--accent-contrast) !important;
        box-shadow: 0 2px 8px var(--accent-shadow);
    }
    button[data-testid="stExpandSidebarButton"]:hover,
    [data-testid="stSidebarCollapseButton"] button:hover,
    [data-testid="stBaseButton-header"][aria-label="Expand sidebar"]:hover,
    [data-testid="stBaseButton-header"][aria-label="Collapse sidebar"]:hover {
        background: var(--accent-hover) !important;
        border-color: var(--accent-hover) !important;
        color: var(--accent-hover-contrast) !important;
    }
    button[data-testid="stExpandSidebarButton"] svg,
    [data-testid="stSidebarCollapseButton"] button svg,
    [data-testid="stBaseButton-header"][aria-label="Expand sidebar"] svg,
    [data-testid="stBaseButton-header"][aria-label="Collapse sidebar"] svg {
        color: inherit !important;
    }
    button:focus-visible,
    input:focus-visible,
    [role="combobox"]:focus-visible,
    [role="slider"]:focus-visible {
        outline: 2px solid var(--accent) !important;
        outline-offset: 2px;
        box-shadow: 0 0 0 4px var(--accent-shadow) !important;
    }
    [data-testid="stAlert"] {
        border-radius: 0.85rem;
    }
    [data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) {
        background: var(--info-bg) !important;
        border: 1px solid var(--info-border) !important;
        border-radius: 0.85rem;
    }
    [data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) {
        background: var(--warning-bg) !important;
        border: 1px solid var(--warning-border) !important;
        border-radius: 0.85rem;
    }
    [data-testid="stAlertContainer"]:has([data-testid="stAlertContentSuccess"]) {
        background: var(--success-bg) !important;
        border: 1px solid var(--success-border) !important;
        border-radius: 0.85rem;
    }
    [data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) {
        background: var(--error-bg) !important;
        border: 1px solid var(--error-border) !important;
        border-radius: 0.85rem;
    }
    [data-testid^="stAlertContent"] {
        background: transparent !important;
        border: 0 !important;
    }
    [data-testid="stAlertContentInfo"] p {
        color: var(--info-text) !important;
    }
    [data-testid="stAlertContentWarning"] p {
        color: var(--warning-text) !important;
    }
    [data-testid="stAlertContentSuccess"] p {
        color: var(--success-text) !important;
    }
    [data-testid="stAlertContentError"] p {
        color: var(--error-text) !important;
    }
    [data-testid="stDataFrameResizable"] {
        border-color: var(--border) !important;
        border-radius: 0.75rem !important;
    }
    [data-testid="stDataFrameResizable"] > div {
        --gdg-accent-color: var(--accent) !important;
        --gdg-accent-fg: var(--accent-contrast) !important;
        --gdg-accent-light: var(--accent-shadow) !important;
        --gdg-text-dark: var(--text) !important;
        --gdg-text-medium: var(--muted) !important;
        --gdg-text-light: var(--table-light) !important;
        --gdg-bg-cell: var(--table-bg) !important;
        --gdg-bg-cell-medium: var(--table-alt) !important;
        --gdg-bg-header: var(--table-header) !important;
        --gdg-bg-header-hovered: var(--table-selected) !important;
        --gdg-bg-header-has-focus: var(--table-selected) !important;
        --gdg-text-header: var(--muted) !important;
        --gdg-fg-icon-header: var(--muted) !important;
        --gdg-bg-group-header: var(--table-header) !important;
        --gdg-bg-bubble: var(--table-alt) !important;
    }
"""


def get_theme_colors(background_preset: str, dark_mode: bool) -> dict[str, str]:
    mode = "dark" if dark_mode else "light"
    colors = {
        **BASE_THEME_COLORS[mode],
        **THEME_PALETTES[background_preset][mode],
    }
    accent = colors["accent"]
    red, green, blue = (
        int(accent[index:index + 2], 16) for index in (1, 3, 5)
    )
    opacity = 0.18 if dark_mode else 0.12
    colors["accent-shadow"] = f"rgba({red}, {green}, {blue}, {opacity})"
    return colors


GRAPH_COMPONENT = component(
    name="plot_digitizer_graph",
    html="""
        <div id="digitizer-graph">
            <img id="digitizer-image" alt="Graph to digitize" draggable="false" />
            <div id="digitizer-lens" aria-hidden="true">
                <canvas width="180" height="180"></canvas>
            </div>
        </div>
    """,
    css="""
        #digitizer-graph {
            position: relative;
            width: 100%;
        }
        #digitizer-image {
            display: block;
            width: 100%;
            height: auto;
            cursor: crosshair;
            user-select: none;
        }
        #digitizer-lens {
            position: absolute;
            display: none;
            width: 180px;
            height: 180px;
            overflow: hidden;
            border: 3px solid white;
            border-radius: 50%;
            box-shadow: 0 2px 12px rgba(0, 0, 0, 0.5);
            pointer-events: none;
        }
        #digitizer-lens canvas {
            display: block;
            width: 100%;
            height: 100%;
        }
    """,
    js="""
        export default function({ parentElement, data, setTriggerValue }) {
            const wrapper = parentElement.querySelector("#digitizer-graph");
            const image = parentElement.querySelector("#digitizer-image");
            const lens = parentElement.querySelector("#digitizer-lens");
            const canvas = lens.querySelector("canvas");
            const context = canvas.getContext("2d");
            let clickSequence = 0;

            if (image.dataset.src !== data.src) {
                image.src = data.src;
                image.dataset.src = data.src;
            }

            const onPointerMove = (event) => {
                if (image.dataset.magnifierEnabled !== "true") {
                    lens.style.display = "none";
                    return;
                }
                if (!image.complete || !image.naturalWidth) return;
                const bounds = image.getBoundingClientRect();
                const x = event.clientX - bounds.left;
                const y = event.clientY - bounds.top;
                if (x < 0 || y < 0 || x > bounds.width || y > bounds.height) return;

                const magnification = Math.max(
                    1,
                    Number(image.dataset.magnification) || 3
                );
                const sourceWidth = Math.min(
                    image.naturalWidth,
                    canvas.width / magnification * image.naturalWidth / bounds.width
                );
                const sourceHeight = Math.min(
                    image.naturalHeight,
                    canvas.height / magnification * image.naturalHeight / bounds.height
                );
                const sourceX = Math.max(
                    0,
                    Math.min(
                        image.naturalWidth - sourceWidth,
                        x * image.naturalWidth / bounds.width - sourceWidth / 2
                    )
                );
                const sourceY = Math.max(
                    0,
                    Math.min(
                        image.naturalHeight - sourceHeight,
                        y * image.naturalHeight / bounds.height - sourceHeight / 2
                    )
                );
                context.clearRect(0, 0, canvas.width, canvas.height);
                context.drawImage(
                    image,
                    sourceX,
                    sourceY,
                    sourceWidth,
                    sourceHeight,
                    0,
                    0,
                    canvas.width,
                    canvas.height
                );
                const crosshairX = (
                    x * image.naturalWidth / bounds.width - sourceX
                ) * canvas.width / sourceWidth;
                const crosshairY = (
                    y * image.naturalHeight / bounds.height - sourceY
                ) * canvas.height / sourceHeight;
                context.lineCap = "round";
                context.lineWidth = 3;
                context.strokeStyle = "rgba(0, 0, 0, 0.85)";
                context.beginPath();
                context.moveTo(crosshairX - 9, crosshairY);
                context.lineTo(crosshairX + 9, crosshairY);
                context.moveTo(crosshairX, crosshairY - 9);
                context.lineTo(crosshairX, crosshairY + 9);
                context.stroke();
                context.lineWidth = 1;
                context.strokeStyle = "rgba(255, 255, 255, 0.95)";
                context.beginPath();
                context.moveTo(crosshairX - 9, crosshairY);
                context.lineTo(crosshairX + 9, crosshairY);
                context.moveTo(crosshairX, crosshairY - 9);
                context.lineTo(crosshairX, crosshairY + 9);
                context.stroke();

                const wrapperBounds = wrapper.getBoundingClientRect();
                let lensX = x + 16;
                let lensY = y + 16;
                if (lensX + lens.offsetWidth > wrapperBounds.width) {
                    lensX = x - lens.offsetWidth - 16;
                }
                if (lensY + lens.offsetHeight > wrapperBounds.height) {
                    lensY = y - lens.offsetHeight - 16;
                }
                lens.style.left = `${Math.max(0, lensX)}px`;
                lens.style.top = `${Math.max(0, lensY)}px`;
                lens.style.display = "block";
            };

            const onPointerLeave = () => {
                lens.style.display = "none";
            };

            const onClick = (event) => {
                const bounds = image.getBoundingClientRect();
                const x = event.clientX - bounds.left;
                const y = event.clientY - bounds.top;
                if (
                    x < 0 || y < 0 ||
                    x > bounds.width || y > bounds.height ||
                    !image.naturalWidth || !image.naturalHeight
                ) return;
                setTriggerValue("click", {
                    x: x * image.naturalWidth / bounds.width,
                    y: y * image.naturalHeight / bounds.height,
                    width: image.naturalWidth,
                    height: image.naturalHeight,
                    time: Date.now(),
                    sequence: ++clickSequence
                });
            };

            image.dataset.magnification = data.magnification;
            image.dataset.magnifierEnabled = String(data.magnifier_enabled);
            if (!data.magnifier_enabled) lens.style.display = "none";
            image.addEventListener("pointermove", onPointerMove);
            image.addEventListener("pointerleave", onPointerLeave);
            image.addEventListener("click", onClick);

            return () => {
                image.removeEventListener("pointermove", onPointerMove);
                image.removeEventListener("pointerleave", onPointerLeave);
                image.removeEventListener("click", onClick);
            };
        }
    """,
)


def new_calibration() -> Calibration:
    return {
        "origin": None,
        "x_reference": None,
        "y_reference": None,
    }


def get_complete_calibration(calibration: Calibration) -> CompleteCalibration | None:
    origin = calibration["origin"]
    x_reference = calibration["x_reference"]
    y_reference = calibration["y_reference"]
    if origin is None or x_reference is None or y_reference is None:
        return None
    return {
        "origin": origin,
        "x_reference": x_reference,
        "y_reference": y_reference,
    }


def set_calibration_point(
    calibration: Calibration, key: str, point: tuple[float, float]
) -> None:
    if key == "origin":
        calibration["origin"] = point
    elif key == "x_reference":
        calibration["x_reference"] = point
    elif key == "y_reference":
        calibration["y_reference"] = point
    else:
        raise ValueError(f"Unknown calibration point: {key}")


def new_dataset(number: int) -> dict[str, Any]:
    if number <= len(COLORS):
        color = COLORS[number - 1]
    else:
        hue = (0.137 + (number - len(COLORS) - 1) * 0.618033988749895) % 1
        red, green, blue = colorsys.hsv_to_rgb(hue, 0.78, 0.9)
        color = f"#{round(red * 255):02X}{round(green * 255):02X}{round(blue * 255):02X}"
    return {
        "id": f"dataset-{number}",
        "name": f"Dataset {number}",
        "color": color,
        "points": [],
        "revision": 0,
    }


def transformed_value(value: float, scale: str) -> float:
    if scale == "Logarithmic":
        if value <= 0:
            raise ValueError("Logarithmic axis calibration values must be positive.")
        return math.log10(value)
    return value


def data_to_pixel(
    x: float,
    y: float,
    calibration: CompleteCalibration,
    axis_values: dict[str, tuple[float, float]],
    scales: dict[str, str],
) -> tuple[float, float]:
    origin = calibration["origin"]
    x_reference = calibration["x_reference"]
    y_reference = calibration["y_reference"]
    x_axis = (x_reference[0] - origin[0], x_reference[1] - origin[1])
    y_axis = (y_reference[0] - origin[0], y_reference[1] - origin[1])
    determinant = x_axis[0] * y_axis[1] - x_axis[1] * y_axis[0]
    if math.isclose(determinant, 0.0, abs_tol=1e-10):
        raise ValueError("The calibration points must not lie on one straight line.")

    x0, x1 = (transformed_value(value, scales["x"]) for value in axis_values["x"])
    y0, y1 = (transformed_value(value, scales["y"]) for value in axis_values["y"])
    x_fraction = (transformed_value(x, scales["x"]) - x0) / (x1 - x0)
    y_fraction = (transformed_value(y, scales["y"]) - y0) / (y1 - y0)
    return (
        origin[0] + x_fraction * x_axis[0] + y_fraction * y_axis[0],
        origin[1] + x_fraction * x_axis[1] + y_fraction * y_axis[1],
    )


def pixel_to_data(
    pixel: tuple[float, float],
    calibration: CompleteCalibration,
    axis_values: dict[str, tuple[float, float]],
    scales: dict[str, str],
) -> tuple[float, float]:
    origin = calibration["origin"]
    x_reference = calibration["x_reference"]
    y_reference = calibration["y_reference"]
    x_axis = (x_reference[0] - origin[0], x_reference[1] - origin[1])
    y_axis = (y_reference[0] - origin[0], y_reference[1] - origin[1])
    determinant = x_axis[0] * y_axis[1] - x_axis[1] * y_axis[0]
    if math.isclose(determinant, 0.0, abs_tol=1e-10):
        raise ValueError("The calibration points must not lie on one straight line.")

    relative = (pixel[0] - origin[0], pixel[1] - origin[1])
    x_fraction = (relative[0] * y_axis[1] - relative[1] * y_axis[0]) / determinant
    y_fraction = (x_axis[0] * relative[1] - x_axis[1] * relative[0]) / determinant
    x0, x1 = (transformed_value(value, scales["x"]) for value in axis_values["x"])
    y0, y1 = (transformed_value(value, scales["y"]) for value in axis_values["y"])
    x_transformed = x0 + x_fraction * (x1 - x0)
    y_transformed = y0 + y_fraction * (y1 - y0)
    x = 10**x_transformed if scales["x"] == "Logarithmic" else x_transformed
    y = 10**y_transformed if scales["y"] == "Logarithmic" else y_transformed
    return x, y


def calibration_is_valid(
    calibration: Calibration,
    axis_values: dict[str, tuple[float, float]],
    scales: dict[str, str],
) -> bool:
    origin = calibration.get("origin")
    x_reference = calibration.get("x_reference")
    y_reference = calibration.get("y_reference")
    if origin is None or x_reference is None or y_reference is None:
        return False
    try:
        for axis in ("x", "y"):
            first, second = axis_values[axis]
            if not math.isfinite(first) or not math.isfinite(second):
                return False
            transformed_first = transformed_value(first, scales[axis])
            transformed_second = transformed_value(second, scales[axis])
            if math.isclose(transformed_first, transformed_second):
                return False
    except (ValueError, ZeroDivisionError):
        return False
    x_axis = (x_reference[0] - origin[0], x_reference[1] - origin[1])
    y_axis = (y_reference[0] - origin[0], y_reference[1] - origin[1])
    determinant = x_axis[0] * y_axis[1] - x_axis[1] * y_axis[0]
    return not math.isclose(determinant, 0.0, abs_tol=1e-10)


def csv_bytes(
    datasets: list[dict[str, Any]],
    x_label: str,
    y_label: str,
    calibration: CompleteCalibration,
    axis_values: dict[str, tuple[float, float]],
    scales: dict[str, str],
) -> bytes:
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow([value for dataset in datasets for value in (dataset["name"], "")])
    writer.writerow([value for _ in datasets for value in (x_label, y_label)])
    data_rows = [
        [pixel_to_data(point, calibration, axis_values, scales) for point in dataset["points"]]
        for dataset in datasets
    ]
    for row_index in range(max((len(rows) for rows in data_rows), default=0)):
        row: list[str] = []
        for rows in data_rows:
            if row_index < len(rows):
                row.extend(format(value, ".12g") for value in rows[row_index])
            else:
                row.extend(("", ""))
        writer.writerow(row)
    return output.getvalue().encode("utf-8-sig")


def load_uploaded_image(uploaded_bytes: bytes) -> Image.Image:
    with Image.open(io.BytesIO(uploaded_bytes)) as source:
        source.seek(0)
        image = ImageOps.exif_transpose(source)
        return image.convert("RGB")


def image_data_uri(image: Image.Image) -> str:
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    image_base64 = base64.b64encode(buffer.getvalue()).decode("ascii")
    return f"data:image/png;base64,{image_base64}"


def draw_oriented_label(
    image: Image.Image,
    text: str,
    center: tuple[float, float],
    rotation: float,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
) -> None:
    if not text.strip():
        return
    left, top, right, bottom = font.getbbox(text)
    label_width = math.ceil(right - left) + 32
    label_height = math.ceil(bottom - top) + 16
    label = Image.new("RGBA", (label_width, label_height), (0, 0, 0, 0))
    label_draw = ImageDraw.Draw(label)
    label_draw.rounded_rectangle(
        (0, 0, label_width - 1, label_height - 1),
        radius=10,
        fill=(255, 255, 255, 232),
        outline=(201, 216, 226, 255),
        width=2,
    )
    label_draw.text(
        (label_width / 2, label_height / 2),
        text,
        font=font,
        fill=(25, 48, 71, 255),
        anchor="mm",
    )
    if rotation:
        label = label.rotate(rotation, resample=Image.Resampling.BICUBIC, expand=True)
    paste_x = min(max(round(center[0] - label.width / 2), 0), image.width - label.width)
    paste_y = min(max(round(center[1] - label.height / 2), 0), image.height - label.height)
    image.paste(label, (paste_x, paste_y), label)


def draw_view(
    image: Image.Image,
    datasets: list[dict[str, Any]],
    calibration: Calibration,
    zoom: float,
    pan_x: int,
    pan_y: int,
    display_width: int,
    x_label: str = "x",
    y_label: str = "y",
) -> tuple[Image.Image, tuple[int, int, int, int]]:
    image_width, image_height = image.size
    crop_width = max(1, round(image_width / zoom))
    crop_height = max(1, round(image_height / zoom))
    left = round((image_width - crop_width) * pan_x / 100)
    top = round((image_height - crop_height) * pan_y / 100)
    box = (left, top, left + crop_width, top + crop_height)
    view = image.crop(box)
    view_height = max(1, round(display_width * crop_height / crop_width))
    view = view.resize((display_width, view_height), Image.Resampling.LANCZOS)
    draw = ImageDraw.Draw(view)
    scale_x = display_width / crop_width
    scale_y = view_height / crop_height
    radius = max(4, round(display_width / 180))

    for dataset in datasets:
        for x, y in dataset["points"]:
            view_x = round((x - left) * scale_x)
            view_y = round((y - top) * scale_y)
            if 0 <= view_x < display_width and 0 <= view_y < view_height:
                draw.ellipse(
                    (view_x - radius, view_y - radius, view_x + radius, view_y + radius),
                    fill=dataset["color"],
                    outline="white",
                    width=max(1, radius // 3),
                )

    marker_labels = (("origin", "O"), ("x_reference", "X"), ("y_reference", "Y"))
    for key, label in marker_labels:
        point = calibration.get(key)
        if point is None:
            continue
        view_x = round((point[0] - left) * scale_x)
        view_y = round((point[1] - top) * scale_y)
        if 0 <= view_x < display_width and 0 <= view_y < view_height:
            draw.ellipse(
                (view_x - radius, view_y - radius, view_x + radius, view_y + radius),
                fill="#111827",
                outline="white",
                width=max(1, radius // 3),
            )
            draw.text((view_x + radius + 2, view_y - radius - 2), label, fill="#111827")

    font_size = max(20, round(display_width / 45))
    font = ImageFont.load_default(size=font_size)

    def axis_label_position(
        origin_key: str,
        reference_key: str,
        fallback: tuple[float, float],
        side: float,
    ) -> tuple[tuple[float, float], float]:
        origin = calibration.get(origin_key)
        reference = calibration.get(reference_key)
        if origin is None or reference is None:
            return fallback, 0.0 if reference_key == "x_reference" else 90.0

        start = ((origin[0] - left) * scale_x, (origin[1] - top) * scale_y)
        end = ((reference[0] - left) * scale_x, (reference[1] - top) * scale_y)
        dx = end[0] - start[0]
        dy = end[1] - start[1]
        length = math.hypot(dx, dy)
        if length == 0:
            return fallback, 0.0 if reference_key == "x_reference" else 90.0

        normal_x = -dy / length
        normal_y = dx / length
        center = (
            (start[0] + end[0]) / 2 + side * normal_x * font_size * 1.4,
            (start[1] + end[1]) / 2 + side * normal_y * font_size * 1.4,
        )
        if not (0 <= center[0] <= display_width and 0 <= center[1] <= view_height):
            return fallback, 0.0 if reference_key == "x_reference" else 90.0

        angle = math.degrees(math.atan2(dy, dx))
        if angle > 90:
            angle -= 180
        elif angle < -90:
            angle += 180
        return center, -angle

    x_position, x_rotation = axis_label_position(
        "origin",
        "x_reference",
        (display_width / 2, view_height - font_size * 1.5),
        1,
    )
    y_position, y_rotation = axis_label_position(
        "origin",
        "y_reference",
        (font_size * 1.5, view_height / 2),
        -1,
    )
    draw_oriented_label(view, x_label, x_position, x_rotation, font)
    draw_oriented_label(view, y_label, y_position, y_rotation, font)
    return view, box


def delete_active_dataset() -> None:
    active_id = st.session_state.active_dataset
    st.session_state.datasets = [
        dataset
        for dataset in st.session_state.datasets
        if dataset["id"] != active_id
    ]
    st.session_state.active_dataset = st.session_state.datasets[0]["id"]

def main() -> None:
    st.set_page_config(page_title="Plot Digitizer", page_icon="📈", layout="wide")
    if "dark_mode" not in st.session_state:
        st.session_state.dark_mode = False
    if "background_preset" not in st.session_state:
        st.session_state.background_preset = "Cloud"

    color_mode = "dark" if st.session_state.dark_mode else "light"
    theme_colors = get_theme_colors(
        st.session_state.background_preset,
        st.session_state.dark_mode,
    )
    theme_variables = "\n".join(
        f"            --{name}: {value};" for name, value in theme_colors.items()
    )
    theme_styles = f"""
        <style>
        :root {{
            color-scheme: {color_mode};
{theme_variables}
            --background-color: var(--page-bg);
            --secondary-background-color: var(--surface);
            --text-color: var(--text);
            --primary-color: var(--accent);
        }}
        {THEME_STYLES}
        </style>
    """
    st.markdown(theme_styles, unsafe_allow_html=True)
    st.title("Plot Digitizer")
    st.caption("Calibrate a graph image, click its data points, and export the digitized values.")

    if "datasets" not in st.session_state:
        st.session_state.datasets = [new_dataset(1)]
        st.session_state.next_dataset_number = 2
        st.session_state.active_dataset = "dataset-1"
        st.session_state.calibration = new_calibration()
        st.session_state.calibration_mode = None
        st.session_state.last_click_event = None
        st.session_state.image_id = None
        st.session_state.image_bytes = None
        st.session_state.zoom_factor = 1.0
        st.session_state.magnifier_enabled = True

    if "magnifier_enabled" not in st.session_state:
        st.session_state.magnifier_enabled = True

    with st.sidebar:
        st.header("Appearance")
        st.toggle(
            "Dark mode",
            key="dark_mode",
            help="Switch between a light and dark interface.",
        )
        st.selectbox(
            "Background color",
            options=list(THEME_PALETTES),
            key="background_preset",
            help="Choose the page background palette.",
        )
        st.divider()
        st.header("1. Graph image")
        uploaded_file = st.file_uploader(
            "Upload a graph",
            type=["png", "jpg", "jpeg", "gif", "tif", "tiff"],
            help="PNG, JPEG, GIF, and TIFF images are supported. The first frame of an animation is used.",
        )
        if uploaded_file is not None:
            uploaded_bytes = uploaded_file.getvalue()
            image_id = hashlib.sha256(uploaded_bytes).hexdigest()
            if image_id != st.session_state.image_id:
                try:
                    load_uploaded_image(uploaded_bytes)
                except (UnidentifiedImageError, OSError, ValueError) as error:
                    st.error(f"Could not read this image: {error}")
                    st.stop()
                st.session_state.image_id = image_id
                st.session_state.image_bytes = uploaded_bytes
                st.session_state.calibration = new_calibration()
                st.session_state.calibration_mode = None
                st.session_state.datasets = [new_dataset(1)]
                st.session_state.next_dataset_number = 2
                st.session_state.active_dataset = "dataset-1"
                st.session_state.last_click_event = None
                st.session_state.zoom_factor = 1.0

        st.header("2. Axis settings")
        x_label = st.text_input("X-axis label", value="x", key="x_label")
        y_label = st.text_input("Y-axis label", value="y", key="y_label")
        x_scale = st.selectbox("X-axis scale", ["Linear", "Logarithmic"], key="x_scale")
        y_scale = st.selectbox("Y-axis scale", ["Linear", "Logarithmic"], key="y_scale")

        st.subheader("Calibration values")
        st.caption("Enter the values at the clicked axis intersection and reference ticks.")
        value_columns = st.columns(2)
        with value_columns[0]:
            x_at_origin = st.number_input("X at origin", value=0.0, key="x_at_origin")
            x_at_reference = st.number_input("X at X reference", value=1.0, key="x_at_reference")
        with value_columns[1]:
            y_at_origin = st.number_input("Y at origin", value=0.0, key="y_at_origin")
            y_at_reference = st.number_input("Y at Y reference", value=1.0, key="y_at_reference")

        st.header("3. Datasets")
        if st.button("Add dataset", use_container_width=True):
            number = st.session_state.next_dataset_number
            dataset = new_dataset(number)
            st.session_state.datasets.append(dataset)
            st.session_state.active_dataset = dataset["id"]
            st.session_state.next_dataset_number += 1

        dataset_ids = [dataset["id"] for dataset in st.session_state.datasets]
        if st.session_state.active_dataset not in dataset_ids:
            st.session_state.active_dataset = dataset_ids[0]
        st.selectbox(
            "Active dataset",
            dataset_ids,
            format_func=lambda dataset_id: next(
                dataset["name"] for dataset in st.session_state.datasets if dataset["id"] == dataset_id
            ),
            key="active_dataset",
        )
        active_dataset = next(
            dataset
            for dataset in st.session_state.datasets
            if dataset["id"] == st.session_state.active_dataset
        )
        active_dataset["name"] = st.text_input(
            "Dataset name",
            value=active_dataset["name"],
            key=f"name_{active_dataset['id']}",
        )
        if len(st.session_state.datasets) > 1:
            st.button(
                "Delete active dataset",
                use_container_width=True,
                on_click=delete_active_dataset,
            )

    if st.session_state.image_bytes is None:
        st.info("Upload a graph image in the sidebar to get started.")
        st.stop()

    try:
        source_image = load_uploaded_image(st.session_state.image_bytes)
    except (UnidentifiedImageError, OSError, ValueError) as error:
        st.error(f"Could not read this image: {error}")
        st.stop()

    calibration = st.session_state.calibration
    axis_values = {
        "x": (x_at_origin, x_at_reference),
        "y": (y_at_origin, y_at_reference),
    }
    scales = {"x": x_scale, "y": y_scale}
    calibrated = calibration_is_valid(calibration, axis_values, scales)

    st.subheader("Calibrate the graph")
    st.write(
        "Select each calibration target, then click its location in the image. "
        "Use the axis intersection for the origin; the reference clicks should lie along their axes."
    )
    calibration_buttons = st.columns(4)
    calibration_targets = [
        ("origin", "Set origin"),
        ("x_reference", "Set X reference"),
        ("y_reference", "Set Y reference"),
    ]
    for column, (key, label) in zip(calibration_buttons, calibration_targets):
        with column:
            if st.button(label, type="primary" if st.session_state.calibration_mode == key else "secondary"):
                st.session_state.calibration_mode = key
    with calibration_buttons[3]:
        if st.button("Reset calibration"):
            st.session_state.calibration = new_calibration()
            st.session_state.calibration_mode = None
            st.rerun()

    if st.session_state.calibration_mode:
        target_label = dict(calibration_targets)[
            st.session_state.calibration_mode
        ].removeprefix("Set ")
        st.info(f"Click the image to set the {target_label.lower()}.")
    elif not calibrated:
        st.warning("Set all three calibration points and use distinct values for each axis.")
    else:
        st.success("Calibration is ready. Click the image to add points to the active dataset.")

    viewer_columns = st.columns([3, 1])
    with viewer_columns[1]:
        magnifier_enabled = st.session_state.magnifier_enabled
        if st.button(
            "Turn magnifier off" if magnifier_enabled else "Turn magnifier on",
            use_container_width=True,
        ):
            st.session_state.magnifier_enabled = not magnifier_enabled
            st.rerun()
        zoom = st.slider(
            "Zoom",
            min_value=1.0,
            max_value=5.0,
            value=1.0,
            step=0.25,
            key="zoom_factor",
        )
        magnification = st.slider(
            "Cursor magnification",
            min_value=2.0,
            max_value=6.0,
            value=3.0,
            step=0.5,
            help="Hover over the graph to inspect the cursor area in a circular lens.",
            disabled=not magnifier_enabled,
        )
        if zoom > 1:
            pan_x = st.slider("Pan horizontally", 0, 100, 50)
            pan_y = st.slider("Pan vertically", 0, 100, 50)
        else:
            pan_x = 50
            pan_y = 50

    display_width = 1600
    view_image, crop_box = draw_view(
        source_image,
        st.session_state.datasets,
        calibration,
        zoom,
        pan_x,
        pan_y,
        display_width,
        x_label,
        y_label,
    )

    with viewer_columns[0]:
        graph_result = GRAPH_COMPONENT(
            data={
                "src": image_data_uri(view_image),
                "magnification": magnification,
                "magnifier_enabled": magnifier_enabled,
            },
            key="graph_click_area",
            on_click_change=lambda: None,
        )
        click_value = graph_result.click

    if click_value is not None:
        click_x = click_value.get("x")
        click_y = click_value.get("y")
        if click_x is not None and click_y is not None:
            event_id = click_value.get(
                "unix_time", click_value.get("time", click_value.get("timestamp"))
            )
            if event_id is None:
                event_id = (click_x, click_y, click_value.get("width"), click_value.get("height"))
            if event_id != st.session_state.last_click_event:
                component_width = click_value.get("width") or view_image.width
                component_height = click_value.get("height") or view_image.height
                left, top, right, bottom = crop_box
                image_point = (
                    left + float(click_x) * (right - left) / component_width,
                    top + float(click_y) * (bottom - top) / component_height,
                )
                st.session_state.last_click_event = event_id
                if st.session_state.calibration_mode:
                    set_calibration_point(
                        calibration, st.session_state.calibration_mode, image_point
                    )
                    st.session_state.calibration_mode = None
                    st.rerun()
                elif calibrated:
                    active_dataset["points"].append(image_point)
                    active_dataset["revision"] += 1
                    st.rerun()
                else:
                    st.warning("Calibrate the graph before adding data points.")

    calibrated = calibration_is_valid(calibration, axis_values, scales)
    complete_calibration = get_complete_calibration(calibration)
    if calibrated and complete_calibration is not None:
        st.subheader("Digitized points")
        dataset_columns = st.columns([1, 1, 3])
        with dataset_columns[0]:
            if st.button("Undo last point", disabled=not active_dataset["points"]):
                active_dataset["points"].pop()
                active_dataset["revision"] += 1
                st.rerun()
        with dataset_columns[1]:
            st.write(f"{len(active_dataset['points'])} point(s) in {active_dataset['name']}")

        points = [
            pixel_to_data(point, complete_calibration, axis_values, scales)
            for point in active_dataset["points"]
        ]
        editor_data = pd.DataFrame(points, columns=["x", "y"])
        edited_data = st.data_editor(
            editor_data,
            key=f"points_{active_dataset['id']}_{active_dataset['revision']}",
            num_rows="dynamic",
            hide_index=True,
            use_container_width=True,
            column_config={
                "x": st.column_config.NumberColumn(x_label, format="%.8g"),
                "y": st.column_config.NumberColumn(y_label, format="%.8g"),
            },
        )
        edited_points: list[tuple[float, float]] = []
        invalid_rows = False
        for row in edited_data.itertuples(index=False, name=None):
            if pd.isna(row[0]) or pd.isna(row[1]):
                continue
            try:
                edited_points.append(
                    data_to_pixel(
                        float(row[0]),
                        float(row[1]),
                        complete_calibration,
                        axis_values,
                        scales,
                    )
                )
            except ValueError as error:
                st.error(f"That table value cannot be used with the selected axis scales: {error}")
                invalid_rows = True
                break
        points_changed = len(edited_points) != len(active_dataset["points"]) or any(
            not math.isclose(old, new, rel_tol=0.0, abs_tol=1e-8)
            for old_point, new_point in zip(active_dataset["points"], edited_points)
            for old, new in zip(old_point, new_point)
        )
        if not invalid_rows and points_changed:
            active_dataset["points"] = edited_points
            active_dataset["revision"] += 1
            st.rerun()

        export = csv_bytes(
            st.session_state.datasets,
            x_label,
            y_label,
            complete_calibration,
            axis_values,
            scales,
        )
        st.download_button(
            "Download all datasets as CSV",
            data=export,
            file_name="digitized_data.csv",
            mime="text/csv",
        )


if __name__ == "__main__":
    main()
