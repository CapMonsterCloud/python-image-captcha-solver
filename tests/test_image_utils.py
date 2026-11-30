import base64

import pytest

from image_utils import MAX_BYTES, check_size, load_image, make_demo_captcha, require_api_key


def test_demo_image_is_a_valid_png_under_limit():
    data = make_demo_captcha()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    assert 100 < len(data) < MAX_BYTES


def test_load_from_file_url_and_data_uri(tmp_path):
    png = make_demo_captcha()
    path = tmp_path / "c.png"
    path.write_bytes(png)
    assert load_image(str(path)) == png
    assert load_image("https://x.test/c.png", fetch=lambda url: png) == png
    assert load_image("data:image/png;base64," + base64.b64encode(png).decode()) == png


def test_size_limits():
    with pytest.raises(ValueError, match="smaller than 100"):
        check_size(b"tiny")
    with pytest.raises(ValueError, match="recompress"):
        check_size(b"x" * (MAX_BYTES + 1))


def test_api_key():
    with pytest.raises(SystemExit):
        require_api_key({})
