from app.resume_parser import SUPPORTED_EXTENSIONS, normalize_text


def test_normalize_text_removes_empty_lines_and_extra_spaces():
    assert normalize_text(" Python   Developer \n\n SQL\tML ") == "Python Developer\nSQL ML"


def test_tex_upload_is_supported():
    assert ".tex" in SUPPORTED_EXTENSIONS
