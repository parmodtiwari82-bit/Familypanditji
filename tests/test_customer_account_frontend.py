from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_customer_account_login_and_cloud_sync_controls_are_present():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "app.js").read_text(encoding="utf-8")
    for element_id in (
        "customerAccountPanel", "accountEmail", "accountPassword", "accountRegister",
        "accountLogin", "accountLogout", "accountDelete", "accountStatus", "accountSyncUpload",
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



def test_customer_account_deletion_requires_password_and_explicit_confirmation():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    app = (ROOT / "app.js").read_text(encoding="utf-8")
    assert "मेरा खाता स्थायी रूप से हटाएँ" in html
    assert "अपना वर्तमान पासवर्ड दोबारा भरें" in html
    assert "window.confirm(" in app
    assert "request('/me','DELETE',{password:pass})" in app
    assert "आपका खाता और उससे जुड़ा क्लाउड डेटा स्थायी रूप से हटा दिया गया है।" in app



def test_privacy_notice_matches_customer_account_and_local_data_behavior():
    privacy = (ROOT / "privacy.html").read_text(encoding="utf-8")
    app = (ROOT / "app.js").read_text(encoding="utf-8")
    assert "ईमेल सत्यापन, password reset/recovery और MFA अभी उपलब्ध नहीं हैं" in privacy
    assert "क्लाउड प्लेलिस्ट" in privacy
    assert "मेरा खाता स्थायी रूप से हटाएँ" in privacy
    assert "local playlists" in privacy
    assert "token=null;password.value='';setSignedIn(null);" in app
