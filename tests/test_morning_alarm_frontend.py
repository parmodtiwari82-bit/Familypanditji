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
    assert "फोन लॉक या ऐप background में होने पर अलार्म की गारंटी नहीं है" in html
    assert "native Android alarm या रिकॉर्डेड मंत्र ऑडियो नहीं है" in html



def test_foreground_alarm_controls_and_voice_preview_are_explicitly_limited():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "app.js").read_text(encoding="utf-8")

    for element_id in ("alarmTime", "alarmEnabled", "alarmSaveSettings", "alarmPreview", "alarmStopAudio"):
        assert f'id="{element_id}"' in html

    assert "initForegroundMantraAlarm" in app
    assert "window.setInterval(checkAlarm,10000)" in app
    assert "speechSynthesis" in app
    assert "document.visibilityState!=='visible'" in app
    assert "Notification.requestPermission()" in app
    assert "ब्राउज़र बंद, फोन लॉक या ऐप background में होने पर अलार्म की गारंटी नहीं है" in html
    assert "केवल सूची के मंत्रों के नाम सुनाए जा रहे हैं" in app
    assert "यह मंत्र-पाठ या रिकॉर्डेड ऑडियो नहीं है" in app


def test_empty_custom_playlist_is_respected_instead_of_falling_back_to_default():
    app = (ROOT / "app.js").read_text(encoding="utf-8")
    assert "hasCustomList=false" in app
    assert "Object.prototype.hasOwnProperty.call(saved,String(day))" in app
    assert "if(!hasCustomList)" in app


def test_customer_can_save_load_and_delete_multiple_named_playlist_templates():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "app.js").read_text(encoding="utf-8")
    for element_id in ("alarmSavedPlaylist", "alarmSaveTemplate", "alarmLoadTemplate", "alarmDeleteTemplate"):
        assert f'id="{element_id}"' in html
    assert "familypanditji.morningAlarm.library.v1" in app
    assert "library[name]={item_ids:[...currentIds]" in app
    assert "template.item_ids.filter" in app
    assert "delete library[name]" in app
    assert "अब इसे किसी भी दिन खोलकर उस दिन के लिए सेव कर सकते हैं" in app


def test_customer_can_export_and_import_validated_morning_alarm_backup():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "app.js").read_text(encoding="utf-8")
    for element_id in ("alarmExportBackup", "alarmImportBackup", "alarmBackupFile"):
        assert f'id="{element_id}"' in html
    assert "familypanditji-morning-alarm-backup" in app
    assert "URL.createObjectURL(blob)" in app
    assert "file.size>1024*1024" in app
    assert "validIds.has(id)" in app
    assert "['__proto__','prototype','constructor'].includes(name)" in app
    assert "localStorage.setItem(storageKey,JSON.stringify(nextCustom))" in app
    assert "दिनवार सूची, निजी सूची और उपलब्ध अलार्म सेटिंग सुरक्षित रूप से लागू हुई" in app
    assert "alarm_settings:alarmSettings" in app
    assert "nextAlarmSettings={enabled:candidate.enabled,time:candidate.time}" in app
    assert "familypanditji.morningAlarm.settings.v1" in app
    assert "localStorage.setItem('familypanditji.morningAlarm.settings.v1',JSON.stringify(nextAlarmSettings))" in app
    assert "familypanditji:alarm-settings-imported" in app
    assert "loadSavedSettings();checkAlarm();" in app

def test_cloud_restore_refreshes_playlist_and_alarm_controls_without_page_reload():
    app = (ROOT / "app.js").read_text(encoding="utf-8")

    assert "window.dispatchEvent(new Event('familypanditji:alarm-data-imported'))" in app
    assert "window.dispatchEvent(new Event('familypanditji:alarm-settings-imported'))" in app
    assert "window.addEventListener('familypanditji:alarm-data-imported'" in app
    assert "window.addEventListener('familypanditji:alarm-settings-imported'" in app
    assert "renderLibrary();loadDay(currentDay);" in app
    assert "क्लाउड की दिनवार सूची, निजी सूचियाँ और अलार्म सेटिंग इस डिवाइस पर लागू हो गई हैं।" in app

