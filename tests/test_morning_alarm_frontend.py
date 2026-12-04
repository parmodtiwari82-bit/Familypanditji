from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_morning_alarm_playlist_editor_is_present_and_device_local():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "app.js").read_text(encoding="utf-8")

    for element_id in (
        "morningAlarmPanel",
        "alarmWeekday",
        "alarmPlaylistName",
        "alarmCatalogueItem",
        "alarmAddItem",
        "alarmSavePlaylist",
        "alarmResetDefault",
        "alarmPlaylistItems",
        "alarmPlaylistStatus",
    ):
        assert f'id="{element_id}"' in html

    assert "familypanditji.morningAlarm.playlists.v1" in app
    assert "localStorage.setItem(storageKey" in app
    assert "localStorage.getItem(storageKey)" in app
    assert "default_weekly_rotation" in app
    assert "currentIds.splice(index,1)" in app
    assert "currentIds[index-1]" in app and "currentIds[index+1]" in app


def test_morning_alarm_ui_does_not_claim_native_alarm_or_audio_ready():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "वास्तविक Android अलार्म, समय-सारणी और ऑडियो प्लेबैक अभी उपलब्ध नहीं हैं" in html
