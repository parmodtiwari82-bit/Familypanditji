from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_satyanarayan_katha_exposes_full_listening_controls():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    for element_id in ("kathaPlay", "kathaPause", "kathaResume", "kathaStop"):
        assert f'id="{element_id}"' in html
        assert f"getElementById('{element_id}')" in html
    assert "startKathaAt(0)" in html
    assert "startKathaAt(index)" in html
    assert "speechSynthesis.cancel()" in html


def test_katha_voice_playback_is_user_initiated_and_reports_device_limits():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "data.audio_mode" in html
    assert "browser_speech_synthesis" in html
    assert "if(!('speechSynthesis'in window))" in html
    assert "इस डिवाइस पर हिंदी आवाज़ उपलब्ध नहीं" in html
    assert "आवाज़ आपके मोबाइल/ब्राउज़र" in html


def test_katha_playback_supports_voice_choice_and_media_controls():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "voiceChoice.value" in html
    assert "speechSynthesis.getVoices()" in html
    assert "navigator.mediaSession" in html
    assert "setActionHandler('play'" in html
    assert "setActionHandler('pause'" in html
    assert "setActionHandler('stop'" in html


def test_katha_playback_handles_screen_wake_lock_as_optional():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "navigator.wakeLock.request('screen')" in html
    assert "document.visibilityState==='visible'" in html
    assert "स्क्रीन बंद होने पर आवाज़ रुक सकती है" in html
