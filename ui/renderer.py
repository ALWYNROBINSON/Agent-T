"""
AGENT-T OS UI Renderer.
Manages Rich layout construction and grid assignments.
"""

from rich.layout import Layout

def create_main_layout() -> Layout:
    """
    Creates and returns the centralized Rich Layout split grid.
    Layout sections:
        - header: Clock, session uptime, operating state.
        - body:
            - left: Live telemetry status dashboard.
            - middle: Scrollable command execution and output log.
            - right: Static capabilities menu / command directory.
        - footer: Interactive operator command line input prompt.
    
    Returns:
        Layout: Initialized layout configuration.
    """
    layout = Layout()
    
    try:
        # Split vertical space into Header, Main Viewport, and Input Footer
        layout.split_column(
            Layout(name="header", size=3),
            Layout(name="body"),
            Layout(name="footer", size=3)
        )
        
        # Split main viewport horizontally into Telemetry, Console Log, and Capabilities Directory
        layout["body"].split_row(
            Layout(name="left", ratio=1, minimum_size=32),
            Layout(name="middle", ratio=2),
            Layout(name="right", ratio=1, minimum_size=32)
        )
    except Exception:
        pass
        
    return layout
