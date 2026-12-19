"""Themes-only filesystem error wording; technical context belongs in logs.

The native message-box control is reused. These Linux-equivalent messages are
not asserted to be verbatim Windows 95 error resources.
"""
import errno
import logging

_LOG = logging.getLogger(__name__)


def theme_error_text(error):
    """Return safe, actionable text for filesystem failures, else None.

    An unsuccessful rollback must never be described as successful recovery.
    No exception filename, strerror, repr or nested technical message is copied
    into the displayed body.
    """
    if not isinstance(error, OSError):
        cause = getattr(error, '__cause__', None)
        seen = set()
        for _ in range(8):
            if cause is None or id(cause) in seen:
                return None
            seen.add(id(cause))
            if isinstance(cause, OSError):
                _log(error)
                if (isinstance(error, RuntimeError) and str(error).startswith(
                        'Theme application failed and some settings could not be restored:')):
                    return ('The theme could not be changed completely.\n\n'
                            'Some settings could not be restored. Close Desktop Themes '
                            'and check the theme files before trying again.')
                return ('The theme file could not be changed.\n\n'
                        'Check the file, folder and disk, then try again.')
            cause = getattr(cause, '__cause__', None)
        return None
    _log(error)
    code = error.errno
    if code in (errno.EACCES, errno.EPERM, errno.EROFS):
        return ('Access to the theme file or folder was denied.\n\n'
                'Check that the file and folder are not read-only, then try again.')
    if code in (errno.ENOENT, errno.ENODEV, errno.ENXIO, errno.ESTALE):
        return ('The theme file or folder is not available.\n\n'
                'Check that the disk and folder are available, then try again.')
    if code in (errno.ENOSPC, errno.EDQUOT):
        return ('There is not enough free space to save the theme settings.\n\n'
                'Free some space on the destination disk, then try again.')
    if code in (errno.EEXIST, errno.EISDIR, errno.ENOTDIR):
        return ('The theme could not be saved because a file or folder is in the way.\n\n'
                'Check the destination folder and the file name, then try again.')
    return ('The theme file could not be changed.\n\n'
            'Check the file, folder and disk, then try again.')


def _log(error):
    _LOG.warning('Desktop Themes file operation failed: %s', error,
                 exc_info=error.__traceback__ is not None)
