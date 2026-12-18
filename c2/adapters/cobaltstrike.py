from .base import EndpointAdapter


class CobaltStrikeAdapter(EndpointAdapter):
    """Cobalt Strike's team server exposes NO native REST API. Operators drive it
    through the GUI client or Aggressor Script (agscript). This adapter ships no
    built-in endpoints on purpose: to use it you must either

      (a) run your own REST bridge in front of the team server, set `base_url`
          to it and declare the matching `endpoints` map in c2-config.json, or
      (b) set "mode": "cli" and supply a `command_map` that shells out to your
          own tooling (e.g. an agscript wrapper / headless client).

    With neither configured it fails loudly rather than POSTing to invented paths.
    """

    default_endpoints = {}
    framework = "Cobalt Strike"
    framework_note = (
        "Cobalt Strike has no native REST API; point base_url at a bridge you run "
        "(with an explicit endpoints map) or use mode=cli with a command_map."
    )
