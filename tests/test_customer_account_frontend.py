from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_customer_account_login_and_cloud_sync_controls_are_present():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "app.js").read_text(encoding="utf-8")
    for element_id in (
        "customerAccountPanel", "accountEmail", "accountPassword", "accountRegister",
        "accountLogin", "accountLogout", "accountStatus", "accountSyncUpload",
        "accountSyncDownload",
    ):
        assert f'id="{element_id}"' in html
    assert "initCustomerAccount" in app
    assert "POST" in app and "'/morning-alarm','PUT'" in app
    assert "familypanditji.morningAlarm.playlists.v1" in app
    assert "localStorage.setItem('token'" not in app
    assert "token=null" in app


def test_customer_account_ui_discloses_email_verification_and_memory_only_session():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "ईमेल सत्यापन और पासवर्ड रिकवरी अभी उपलब्ध नहीं हैं" in html
    assert "लॉगिन सत्र केवल इस खुले पेज की मेमोरी में रहेगा" in html
