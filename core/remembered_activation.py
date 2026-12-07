"""Server-side, fixed-duration browser activation grants. No database writes.

The browser receives only an unpredictable handle. Supabase credentials remain
in process memory; a server restart safely requires verification again.
"""
from contextlib import contextmanager
from dataclasses import dataclass, field
import hashlib
import re
import secrets
import threading
import time

ACTIVATION_SECONDS = 24 * 60 * 60


class ActivationExpired(PermissionError):
    pass


@dataclass(repr=False)
class _Grant:
    subject: str
    configuration: str
    expires_at: float
    access_token: str
    refresh_token: str
    lock: object = field(default_factory=threading.RLock)
    revoked: bool = False


class ActivationStore:
    """Share grants, never SDK clients or mutable workspaces, across sessions."""
    def __init__(self, clock=time.time):
        self._clock = clock
        self._grants = {}
        self._lock = threading.RLock()

    @staticmethod
    def _key(handle):
        if not isinstance(handle, str) or not re.fullmatch(r'[A-Za-z0-9_-]{43}', handle):
            raise ActivationExpired('Activation has ended. Verify your email again.')
        return hashlib.sha256(handle.encode('ascii')).hexdigest()

    def issue(self, auth):
        subject = auth.verify()
        session = auth._client.auth.get_session()
        from core.authentication import field
        access, refresh = field(session, 'access_token'), field(session, 'refresh_token')
        if not access or not refresh:
            raise ActivationExpired('Activation could not be remembered.')
        handle = secrets.token_urlsafe(32)
        grant = _Grant(subject, auth._configuration, self._clock() + ACTIVATION_SECONDS, access, refresh)
        with self._lock:
            # Drop expired grants when issuing a new activation.
            for key, old in list(self._grants.items()):
                if old.revoked or old.expires_at <= self._clock():
                    del self._grants[key]
            self._grants[self._key(handle)] = grant
        auth._activation_store, auth._activation_handle = self, handle
        auth._activation_expires_at = grant.expires_at
        auth._activation_tokens = (access, refresh)
        return handle

    def _find(self, handle, configuration):
        with self._lock:
            grant = self._grants.get(self._key(handle))
        if grant is None or grant.configuration != configuration:
            raise ActivationExpired('Activation has ended. Verify your email again.')
        return grant

    def restore(self, auth, handle):
        grant = self._find(handle, auth._configuration)
        auth._activation_store, auth._activation_handle = self, handle
        auth._activation_expires_at = grant.expires_at
        auth._disabled = False
        auth._subject = grant.subject
        # Server-side identity verification remains mandatory on every restore.
        return auth.verify()

    @contextmanager
    def session_for(self, auth):
        grant = self._find(auth._activation_handle, auth._configuration)
        with grant.lock:
            if grant.revoked or self._clock() >= grant.expires_at:
                raise ActivationExpired('Activation has ended. Verify your email again.')
            from core.authentication import field
            # Install the latest grant before asking the SDK to refresh. Another
            # tab may already have rotated the old session's refresh token.
            if getattr(auth, '_activation_tokens', None) != (grant.access_token, grant.refresh_token):
                auth._client.auth.set_session(grant.access_token, grant.refresh_token)
            yield
            if self._clock() >= grant.expires_at:
                raise ActivationExpired('Activation has ended. Verify your email again.')
            if auth.subject != grant.subject:
                raise ActivationExpired('Activation identity changed. Verify your email again.')
            session = auth._client.auth.get_session()
            access, refresh = field(session, 'access_token'), field(session, 'refresh_token')
            if not access or not refresh:
                raise ActivationExpired('Activation has ended. Verify your email again.')
            grant.access_token, grant.refresh_token = access, refresh
            auth._activation_tokens = (access, refresh)

    def revoke(self, handle):
        try:
            key = self._key(handle)
        except ActivationExpired:
            return
        with self._lock:
            grant = self._grants.get(key)
        if grant is not None:
            with grant.lock:
                grant.revoked = True
                grant.access_token = grant.refresh_token = ''
            with self._lock:
                self._grants.pop(key, None)
