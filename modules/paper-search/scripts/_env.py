"""bio-idea adapter. Do not discover .env files in parent or sibling folders."""


def load_env_once():
    """Preserve the upstream call signature. Only explicit process variables apply."""
    return None
