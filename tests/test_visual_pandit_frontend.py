from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_visual_pandit_camera_panel_is_wired_to_deferred_app_script():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "app.js").read_text(encoding="utf-8")

    for element_id in (
        "visualPanditGuide",
        "visualCameraStart",
        "visualCameraStop",
        "visualCapture",
        "visualPhotoFile",
        "visualCameraPreview",
        "visualCaptureCanvas",
        "visualPhotoPreview",
        "visualGuideStatus",
    ):
        assert f'id="{element_id}"' in html

    assert '<script src="/app.js" defer></script>' in html
    assert "initVisualPanditGuide" in app
    assert "navigator.mediaDevices.getUserMedia" in app
    assert "video:{facingMode:{ideal:'environment'}}" in app


def test_visual_pandit_camera_stops_tracks_and_does_not_upload_photos():
    app = (ROOT / "app.js").read_text(encoding="utf-8")

    assert "stream.getTracks().forEach(track=>track.stop())" in app
    assert "window.addEventListener('pagehide'" in app
    assert "URL.revokeObjectURL" in app
    visual_start = app.index("// Visual Pandit Guide")
    visual_end = app.index("// Morning Mantra Alarm", visual_start)
    assert "fetch(" not in app[visual_start:visual_end]

    # The current feature is deliberately a local preview, not an AI vision claim.
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "AI द्वारा तस्वीर समझकर निर्देश देने वाला vision backend अभी उपलब्ध नहीं है" in html
