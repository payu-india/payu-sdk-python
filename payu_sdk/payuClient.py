import pkg_resources

from payu_sdk.base import Base


class payUClient:

    key = ""
    salt = ""

    def __init__(self, credes, salt=None):
        """Create a client from a credentials dict or from a key and a salt.

        The wiki documents ``payUClient("<key>", "<salt>")``, and other callers
        pass a dict such as ``payUClient({"key": ..., "salt": ...})``. Both are
        accepted; the credentials are stored on the shared ``Base`` instance
        that ``Hasher`` reads them from.
        """
        if isinstance(credes, dict):
            params = credes
        else:
            params = {"key": credes, "salt": salt}

        self.key = params.get("key")
        self.salt = params.get("salt")

        client = Base()
        client.set_params(params)
