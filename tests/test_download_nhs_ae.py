import pytest

import download_nhs_ae


class FakeResponse:
    def __init__(self, text):
        self.text = text
        self.content = text.encode()

    def raise_for_status(self):
        pass


def test_download_saves_a_valid_csv(monkeypatch, tmp_path):
    csv_text = "Period,Org Code,Org name,Parent Org\nMSitAE-OCTOBER-2026,R1A,T,P\n"
    monkeypatch.setattr(
        download_nhs_ae.requests, "get", lambda url, timeout: FakeResponse(csv_text)
    )
    target = tmp_path / "raw" / "ae.csv"

    size = download_nhs_ae.download("http://example.test/ae.csv", target)

    assert size == len(csv_text.encode())
    assert target.read_text() == csv_text


def test_download_rejects_a_page_that_is_not_the_csv(monkeypatch, tmp_path):
    monkeypatch.setattr(
        download_nhs_ae.requests,
        "get",
        lambda url, timeout: FakeResponse("<html>Access denied</html>"),
    )
    target = tmp_path / "ae.csv"

    with pytest.raises(ValueError):
        download_nhs_ae.download("http://example.test/ae.csv", target)

    assert not target.exists()
