from .base import EndpointAdapter


class AdaptixAdapter(EndpointAdapter):
    """AdaptixC2 is driven by its own operator client, not a documented stable
    REST API. This adapter ships no built-in endpoints: supply an explicit
    `endpoints` map pointing at a bridge/extender you operate, or use
    "mode": "cli" with a `command_map`. It fails loudly rather than POSTing to
    assumed paths.
    """

    default_endpoints = {}
    framework = "AdaptixC2"
    framework_note = (
        "AdaptixC2 exposes no documented stable REST API; declare an explicit "
        "endpoints map for a bridge you run, or use mode=cli with a command_map."
    )
