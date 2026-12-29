# -*- coding: utf-8 -*-
import errno
import pathlib

import pytest

import cachedir_tag


# A regular file starting with the expected header should return True


def test_file_exact(tmp_path: pathlib.Path):
    (tmp_path / 'CACHEDIR.TAG').write_text('Signature: 8a477f597d28d172789f06886806bc55')
    assert cachedir_tag.contains_tag(tmp_path) == True


def test_file_with_trailing(tmp_path: pathlib.Path):
    (tmp_path / 'CACHEDIR.TAG').write_text('Signature: 8a477f597d28d172789f06886806bc55extendededition')
    assert cachedir_tag.contains_tag(tmp_path) == True


# Everything else should return False


def test_file_with_leading(tmp_path: pathlib.Path):
    (tmp_path / 'CACHEDIR.TAG').write_text('\nSignature: 8a477f597d28d172789f06886806bc55')
    assert cachedir_tag.contains_tag(tmp_path) == False


def test_file_truncated(tmp_path: pathlib.Path):
    (tmp_path / 'CACHEDIR.TAG').write_text('Signature: 8a477f597d28d172789f06')
    assert cachedir_tag.contains_tag(tmp_path) == False


def test_file_nonascii(tmp_path: pathlib.Path):
    (tmp_path / 'CACHEDIR.TAG').write_text(u'☃')
    assert cachedir_tag.contains_tag(tmp_path) == False


def test_absent(tmp_path: pathlib.Path):
    assert cachedir_tag.contains_tag(tmp_path) == False


def test_directory(tmp_path: pathlib.Path):
    (tmp_path / 'CACHEDIR.TAG').mkdir()
    assert cachedir_tag.contains_tag(tmp_path) == False


def test_symlink(tmp_path: pathlib.Path):
    (tmp_path / 'foo.txt').write_text('Signature: 8a477f597d28d172789f06886806bc55')
    (tmp_path / 'CACHEDIR.TAG').symlink_to('foo.txt')
    assert cachedir_tag.contains_tag(tmp_path) == False


@pytest.mark.parametrize('operation', ['is_symlink', 'exists', 'is_file', 'open'])
@pytest.mark.parametrize('code', [errno.EACCES, errno.EPERM])
def test_permission_denied(tmp_path: pathlib.Path, monkeypatch, operation, code):
    cachedir_tag.tag(tmp_path)
    child = tmp_path / 'child'
    child.mkdir()
    cachedir_tag.tag(child)
    original = getattr(pathlib.Path, operation)

    def deny_child(path, *args, **kwargs):
        if path == child / 'CACHEDIR.TAG':
            raise OSError(code, 'Permission denied')
        return original(path, *args, **kwargs)

    monkeypatch.setattr(pathlib.Path, operation, deny_child)
    assert cachedir_tag.contains_tag(child) is False
    assert cachedir_tag.is_tagged(child) is True


def test_io_error(tmp_path: pathlib.Path, monkeypatch):
    cachedir_tag.tag(tmp_path)

    def fail(*args, **kwargs):
        raise IOError(errno.EIO, 'I/O error')

    monkeypatch.setattr(pathlib.Path, 'open', fail)
    with pytest.raises(IOError) as exc:
        cachedir_tag.contains_tag(tmp_path)
    assert exc.value.errno == errno.EIO
