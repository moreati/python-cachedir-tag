import errno
import pathlib


__all__ = [
    'CACHEDIR_TAG_FILENAME',
    'CACHEDIR_TAG_SIGNATURE',
    'contains_tag',
    'is_tagged',
    'tag',
]

CACHEDIR_TAG_FILENAME = 'CACHEDIR.TAG'
CACHEDIR_TAG_SIGNATURE = 'Signature: 8a477f597d28d172789f06886806bc55'
CACHEDIR_TAG_TEMPLATE = '''
# This file is a cache directory tag created by ({application}).
# For information about cache directory tags, see:
#	http://www.brynosaurus.com/cachedir/
'''


def tag(directory, application=None, template=CACHEDIR_TAG_TEMPLATE):
    '''Indicate that `directory` contains cache data, by creating a
    CACHEDIR.TAG file.
    '''
    suffix = template.format(application=application) if application else '\n'
    path = pathlib.Path(directory) / CACHEDIR_TAG_FILENAME
    with path.open('w', encoding='utf-8') as f:
        f.write(CACHEDIR_TAG_SIGNATURE)
        f.write(suffix)


def is_tagged(directory):
    '''
    Return True if `directory` or a parent contains a valid CACHEDIR.TAG file,
    or False otherwise.
    '''
    if contains_tag(directory):
        return True
    path = pathlib.Path(directory)
    return any(contains_tag(directory) for directory in path.parents)


def contains_tag(directory):
    '''Return True if `directory` contains a valid CACHEDIR.TAG file,
    or False otherwise, including when access to the tag is denied.
    '''
    path = pathlib.Path(directory) / CACHEDIR_TAG_FILENAME
    try:
        if path.is_symlink():
            return False
        if not path.exists():
            return False
        if not path.is_file():
            return False

        with path.open('r', encoding='ascii') as f:
            signature = f.read(len(CACHEDIR_TAG_SIGNATURE))
    except (IOError, OSError) as e:
        if e.errno in (errno.ENOENT, errno.EACCES, errno.EPERM):
            return False
        raise
    except UnicodeDecodeError:
        return False

    return signature == CACHEDIR_TAG_SIGNATURE

