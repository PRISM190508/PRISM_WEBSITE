
import io
from datetime import datetime

import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image, ImageOps

# Page configuration
st.set_page_config(
    page_title="PRISM | Fingerprint Visualization",
    page_icon="🔬",
    layout="wide",
)

# ----------------------------
# Helpers
# ----------------------------
def _image_to_png_bytes(gray_array):
    buffer = io.BytesIO()
    Image.fromarray(gray_array).save(buffer, format="PNG")
    return buffer.getvalue()


def load_image(uploaded_file):
    """Open an uploaded image safely and normalize its orientation."""
    image = Image.open(uploaded_file)
    image = ImageOps.exif_transpose(image).convert("RGB")
    return image


def analyze_image(image):
    """
    Calculate grayscale mean brightness and RMS contrast.
    RMS contrast here is the standard deviation of grayscale pixel values.
    """
    gray = np.asarray(ImageOps.grayscale(image), dtype=np.float32)
    brightness = float(np.mean(gray))
    rms_contrast = float(np.std(gray))
    return gray.astype(np.uint8), brightness, rms_contrast


def get_records():
    if "prism_records" not in st.session_state:
        st.session_state.prism_records = []
    return st.session_state.prism_records


# ----------------------------
# Header and navigation
# ----------------------------
st.title("🔬 PRISM")
st.subheader(
    "Multi-Condition LED Fingerprint Visualization "
    "and Computer-Assisted Imaging Technology"
)
st.caption("Computer-assisted image quality analysis for research use")
st.markdown("---")

st.sidebar.title("PRISM Navigation")
page = st.sidebar.radio(
    "Select a section:",
    ["Dashboard", "Image Capture", "Image Comparison", "Results"],
)

records = get_records()

# ----------------------------
# Dashboard
# ----------------------------
if page == "Dashboard":
    st.header("Research Dashboard")
    st.write(
        "Upload developed fingerprint photographs, calculate image-quality "
        "measurements, and compare results across the selected lighting "
        "conditions and surface materials."
    )

    col1, col2, col3 = st.columns(3)
    col1.metric("Surface Materials", "3")
    col2.metric("LED Conditions", "3")
    col3.metric("Images Analyzed", len(records))

    st.info("Choose **Image Capture** in the sidebar to upload and scan an image.")

    st.markdown("### Supported research settings")
    st.write("**Surface materials:** Glass, Acrylic, Smooth Plastic")
    st.write("**Lighting conditions:** 455 nm Blue LED, 470 nm Cyan LED, White LED")

    st.warning(
        "PRISM measures image characteristics such as grayscale brightness "
        "and RMS contrast. These measurements are not fingerprint identification, "
        "identity verification, or automated fingerprint matching."
    )

# ----------------------------
# Image Capture / Analysis
# ----------------------------
elif page == "Image Capture":
    st.header("Fingerprint Image Upload and Scan")
    st.write(
        "Upload a JPG, JPEG, or PNG photograph of a developed fingerprint "
        "impression. Add its sample details, then select **SCAN IMAGE**."
    )

    with st.form("image_analysis_form"):
        uploaded_file = st.file_uploader(
            "Choose a fingerprint image",
            type=["jpg", "jpeg", "png"],
            accept_multiple_files=False,
            help="Use a clear photograph. For valid comparisons, keep camera position, "
                 "distance, framing, and image handling consistent.",
        )

        col1, col2, col3 = st.columns(3)
        with col1:
            sample_code = st.text_input("Sample Code", placeholder="e.g., G1")
        with col2:
            surface = st.selectbox(
                "Surface Material",
                ["Glass", "Acrylic", "Smooth Plastic"],
            )
        with col3:
            lighting = st.selectbox(
                "Lighting Condition",
                ["455 nm Blue LED", "470 nm Cyan LED", "White LED"],
            )

        scan_clicked = st.form_submit_button(
            "🔍 SCAN IMAGE",
            type="primary",
            use_container_width=True,
        )

    if scan_clicked:
        if uploaded_file is None:
            st.error("Please upload an image before scanning.")
        elif not sample_code.strip():
            st.error("Please enter a sample code.")
        else:
            try:
                image = load_image(uploaded_file)
                gray, brightness, rms_contrast = analyze_image(image)

                # Keep the image data in this active Streamlit session for comparison.
                record = {
                    "sample_code": sample_code.strip(),
                    "surface": surface,
                    "lighting": lighting,
                    "filename": uploaded_file.name,
                    "brightness": brightness,
                    "rms_contrast": rms_contrast,
                    "width": image.width,
                    "height": image.height,
                    "analyzed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "image_bytes": uploaded_file.getvalue(),
                }

                # Replace a prior scan with the same sample/surface/light combination.
                records = get_records()
                records[:] = [
                    r for r in records
                    if not (
                        r["sample_code"] == record["sample_code"]
                        and r["surface"] == record["surface"]
                        and r["lighting"] == record["lighting"]
                    )
                ]
                records.append(record)
                st.session_state.last_scan = {
                    "record": record,
                    "gray": gray,
                    "original": image,
                }
                st.success("Image scanned and analysis results saved to this session.")
            except Exception as exc:
                st.error(f"The image could not be processed. Please try another file. Details: {exc}")

    if "last_scan" in st.session_state:
        scan = st.session_state.last_scan
        record = scan["record"]

        st.markdown("---")
        st.subheader("Scan Results")
        img_col, gray_col = st.columns(2)
        with img_col:
            st.markdown("**Uploaded Image**")
            st.image(scan["original"], use_container_width=True)
        with gray_col:
            st.markdown("**Grayscale Image Used for Analysis**")
            st.image(scan["gray"], clamp=True, use_container_width=True)

        metric1, metric2, metric3 = st.columns(3)
        metric1.metric("RMS Contrast", f'{record["rms_contrast"]:.2f} / 255')
        metric2.metric("Mean Brightness", f'{record["brightness"]:.2f} / 255')
        metric3.metric("Image Dimensions", f'{record["width"]} × {record["height"]}')

        st.caption(
            "RMS contrast is calculated as the standard deviation of grayscale "
            "pixel intensities. Mean brightness is the average grayscale intensity. "
            "Both use an 8-bit scale (0–255)."
        )

        # Grayscale histogram
        hist, bin_edges = np.histogram(scan["gray"], bins=32, range=(0, 256))
        hist_df = pd.DataFrame({
            "Grayscale intensity": bin_edges[:-1].astype(int),
            "Pixel count": hist,
        })
        st.markdown("**Grayscale Intensity Distribution**")
        st.bar_chart(hist_df.set_index("Grayscale intensity"))

        st.download_button(
            "Download Grayscale Image",
            data=Image.fromarray(scan["gray"]).save_to_bytes("PNG")
            if hasattr(Image.Image, "save_to_bytes")
            else _image_to_png_bytes(scan["gray"]),
            file_name=f'{record["sample_code"]}_grayscale.png',
            mime="image/png",
        )

# ----------------------------
# Image Comparison
# ----------------------------
elif page == "Image Comparison":
    st.header("Image Comparison")
    st.write(
        "Compare saved scans for the same sample across the three lighting "
        "conditions. Use the same sample code and surface material."
    )

    if not records:
        st.info("No scanned images yet. Go to Image Capture and scan your first image.")
    else:
        available_samples = sorted({r["sample_code"] for r in records})
        chosen_sample = st.selectbox("Select Sample Code", available_samples)
        sample_records = [r for r in records if r["sample_code"] == chosen_sample]

        available_surfaces = sorted({r["surface"] for r in sample_records})
        chosen_surface = st.selectbox("Select Surface Material", available_surfaces)
        comparison_records = [
            r for r in sample_records if r["surface"] == chosen_surface
        ]

        comparison_rows = []
        image_columns = st.columns(3)
        desired_lights = ["455 nm Blue LED", "470 nm Cyan LED", "White LED"]

        for index, light in enumerate(desired_lights):
            matching = [r for r in comparison_records if r["lighting"] == light]
            with image_columns[index]:
                st.markdown(f"**{light}**")
                if matching:
                    item = matching[-1]
                    st.image(
                        load_image(io.BytesIO(item["image_bytes"])),
                        use_container_width=True,
                    )
                    st.metric("RMS Contrast", f'{item["rms_contrast"]:.2f}')
                    st.metric("Mean Brightness", f'{item["brightness"]:.2f}')
                    comparison_rows.append({
                        "Lighting Condition": light,
                        "RMS Contrast": item["rms_contrast"],
                        "Mean Brightness": item["brightness"],
                    })
                else:
                    st.info("No scan saved for this lighting condition.")

        if comparison_rows:
            st.markdown("### Measurement Comparison")
            comparison_df = pd.DataFrame(comparison_rows)
            st.dataframe(comparison_df, use_container_width=True, hide_index=True)
            chart_df = comparison_df.set_index("Lighting Condition")[
                ["RMS Contrast", "Mean Brightness"]
            ]
            st.bar_chart(chart_df)

        if len(comparison_records) < 3:
            st.warning(
                "A complete three-condition comparison requires scans for the same "
                "sample code and surface under all three lighting conditions."
            )

# ----------------------------
# Results
# ----------------------------
elif page == "Results":
    st.header("Research Results")
    st.write("Review the measurements collected during this active website session.")

    if not records:
        st.info("No results available yet. Scan fingerprint images first.")
    else:
        results_df = pd.DataFrame([
            {
                "Sample Code": r["sample_code"],
                "Surface Material": r["surface"],
                "Lighting Condition": r["lighting"],
                "Filename": r["filename"],
                "RMS Contrast": round(r["rms_contrast"], 2),
                "Mean Brightness": round(r["brightness"], 2),
                "Width": r["width"],
                "Height": r["height"],
                "Analyzed At": r["analyzed_at"],
            }
            for r in records
        ])

        st.metric("Total Images Analyzed", len(results_df))
        st.dataframe(results_df, use_container_width=True, hide_index=True)

        csv_data = results_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "⬇️ Download Results as CSV",
            data=csv_data,
            file_name="PRISM_image_analysis_results.csv",
            mime="text/csv",
        )

        if st.button("Clear Results from This Session", type="secondary"):
            st.session_state.prism_records = []
            st.session_state.pop("last_scan", None)
            st.rerun()

        st.caption(
            "Session storage note: scanned images and measurements are held in the "
            "current Streamlit session. They are not saved to a permanent database "
            "and may disappear when the session resets."
        )



