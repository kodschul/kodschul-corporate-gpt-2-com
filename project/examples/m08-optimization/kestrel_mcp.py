"""Lab 7.2: KestrelGPT als MCP-Server mit drei Werkzeugen (MCP Python SDK 2.x, Klasse MCPServer, früher FastMCP).

Test:   npx -y @modelcontextprotocol/inspector@2.13.0 python kestrel_mcp.py
CLI:    npx -y @modelcontextprotocol/inspector@2.13.0 --cli python kestrel_mcp.py --method tools/list
"""

import os
from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

import tools

os.chdir(Path(__file__).parent)  # Index chroma/ liegt neben dieser Datei, egal von wo gestartet wird
mcp = MCPServer("kestrel", instructions="Doku-Suche, Grenzwertprüfung und Reichweitenberechnung für die Vermessungsdrohne KX-4.")


@mcp.tool()
def search_docs(query: str) -> list[dict]:
    """Durchsucht die KX-4-Doku (nur Klassen oeffentlich und intern) und liefert die 3 passendsten Abschnitte."""
    return tools.search_docs(query)


@mcp.tool()
def check_limits(takeoff_mass_kg: float, route_length_km: float, altitude_m: float, wind_ms: float,
                 temperature_c: float, battery_soc_pct: float, cruise_speed_ms: float = 12) -> list[str]:
    """Prüft Missionsparameter gegen die Grenzwerte der KX-4. Leere Liste = alle Werte zulässig."""
    return tools.check_limits(**locals())


@mcp.tool()
def simulate_range(takeoff_mass_kg: float, route_length_km: float, altitude_m: float, wind_ms: float,
                   temperature_c: float, battery_soc_pct: float, cruise_speed_ms: float = 12) -> dict:
    """Berechnet Flugzeit (min) und Reichweite (km). Unzulässige Parameter werden abgewiesen."""
    errors = tools.check_limits(**locals())
    if errors:  # Grenzen im Server prüfen: ein fremder Agent darf nichts Unzulässiges rechnen lassen
        raise ToolError("Unzulässige Parameter: " + "; ".join(errors))
    return tools.simulate_range(**locals())


if __name__ == "__main__":
    mcp.run()  # Transport stdio: der Client startet den Server als Kindprozess
