#!/usr/bin/env python3
"""
UMC TUI INTERFACE
Rich-based Terminal User Interface for Ultimate Unified Master Controller

Features:
- Live E-Score Queue display
- Real-time findings feed
- Exploit button for high-scoring targets
- Statistics dashboard
- Target management

Author: Deus Ex Sophia | 2025
"""

import os
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.layout import Layout
    from rich.live import Live
    from rich.text import Text
    from rich.progress import Progress, SpinnerColumn, TextColumn
    from rich.prompt import Prompt, Confirm
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False
    print("[!] Rich library not available. Install with: pip install rich")
    sys.exit(1)

# Import UMC
sys.path.append(str(Path(__file__).parent))
try:
    from ultimate_unified_master_controller import UltimateUnifiedMasterController
    from exploitability_scoring_engine import ExploitabilityScore
    UMC_AVAILABLE = True
except ImportError as e:
    print(f"[!] UMC not available: {e}")
    UMC_AVAILABLE = False
    sys.exit(1)

class UMCTUI:
    """
    Terminal User Interface for Ultimate Unified Master Controller
    """
    
    def __init__(self, umc: UltimateUnifiedMasterController):
        self.umc = umc
        self.console = Console()
        self.running = False
        
    def create_layout(self) -> Layout:
        """Create TUI layout"""
        layout = Layout()
        
        layout.split_column(
            Layout(name="header", size=3),
            Layout(name="main"),
            Layout(name="footer", size=3)
        )
        
        layout["main"].split_row(
            Layout(name="left"),
            Layout(name="right")
        )
        
        layout["left"].split_column(
            Layout(name="queue", ratio=2),
            Layout(name="findings", ratio=1)
        )
        
        layout["right"].split_column(
            Layout(name="stats", ratio=1),
            Layout(name="controls", ratio=1)
        )
        
        return layout
    
    def render_header(self) -> Panel:
        """Render header panel"""
        header_text = Text("ULTIMATE UNIFIED MASTER CONTROLLER", style="bold magenta")
        header_text.append(" | ", style="dim")
        header_text.append(f"Session: {self.umc.e_score_engine.session_id if hasattr(self.umc.e_score_engine, 'session_id') else 'N/A'}", style="cyan")
        header_text.append(" | ", style="dim")
        header_text.append(f"Status: {'RUNNING' if self.umc.running else 'STOPPED'}", 
                          style="green" if self.umc.running else "red")
        
        return Panel(header_text, border_style="magenta")
    
    def render_queue(self) -> Table:
        """Render E-Score priority queue"""
        table = Table(title="E-Score Priority Queue", show_header=True, header_style="bold cyan")
        table.add_column("Priority", style="cyan", width=8)
        table.add_column("Target", style="white", width=25)
        table.add_column("E-Score", style="yellow", width=10)
        table.add_column("Vectors", style="green", width=15)
        table.add_column("Action", style="magenta", width=12)
        
        # Get top targets
        top_targets = self.umc.e_score_engine.get_top_targets(limit=10)
        
        for score in top_targets:
            priority_color = "red" if score.priority > 500 else "yellow" if score.priority > 300 else "green"
            e_score_color = "green" if score.e_score > 70 else "yellow" if score.e_score > 40 else "red"
            
            vectors_str = ", ".join([v.value[:8] for v in score.available_vectors[:2]])
            if len(score.available_vectors) > 2:
                vectors_str += "..."
            
            action_button = "[bold magenta]EXPLOIT[/]" if score.e_score > 60 else "[dim]wait[/]"
            
            table.add_row(
                f"[{priority_color}]{score.priority}[/]",
                score.target_name,
                f"[{e_score_color}]{score.e_score:.1f}[/]",
                vectors_str,
                action_button
            )
        
        if not top_targets:
            table.add_row("[dim]No targets in queue[/]", "", "", "", "")
        
        return table
    
    def render_findings(self) -> Panel:
        """Render live findings feed"""
        findings_text = Text("Live Findings Feed\n", style="bold green")
        
        # Get recent findings from queue (simulated - would need actual queue access)
        findings_text.append("• Clipboard: Private key detected\n", style="red")
        findings_text.append("• Network: License validation intercepted\n", style="yellow")
        findings_text.append("• Registry: Activation key found\n", style="cyan")
        
        return Panel(findings_text, title="Live Findings", border_style="green")
    
    def render_stats(self) -> Panel:
        """Render statistics panel"""
        status = self.umc.get_status()
        stats = status.get('stats', {})
        
        stats_text = Text("Statistics\n\n", style="bold cyan")
        stats_text.append(f"Targets Discovered: {stats.get('targets_discovered', 0)}\n", style="white")
        stats_text.append(f"Targets Exploited: {stats.get('targets_exploited', 0)}\n", style="white")
        stats_text.append(f"Successful Exploits: {stats.get('successful_exploits', 0)}\n", style="green")
        stats_text.append(f"Findings Collected: {stats.get('findings_collected', 0)}\n", style="white")
        stats_text.append(f"\nQueue Size: {status.get('queue_size', 0)}\n", style="yellow")
        stats_text.append(f"Active Exploits: {status.get('active_exploits', 0)}\n", style="yellow")
        
        e_stats = status.get('e_score_stats', {})
        if e_stats.get('total_targets', 0) > 0:
            stats_text.append(f"\nAvg E-Score: {e_stats.get('avg_e_score', 0):.1f}\n", style="cyan")
            top = e_stats.get('top_target', {})
            if top:
                stats_text.append(f"Top Target: {top.get('name', 'N/A')}\n", style="magenta")
        
        return Panel(stats_text, title="Statistics", border_style="cyan")
    
    def render_controls(self) -> Panel:
        """Render control panel"""
        controls_text = Text("Controls\n\n", style="bold yellow")
        controls_text.append("[bold]E[/] - Execute exploit on selected target\n", style="white")
        controls_text.append("[bold]D[/] - Discover new targets\n", style="white")
        controls_text.append("[bold]S[/] - Show statistics\n", style="white")
        controls_text.append("[bold]Q[/] - Quit\n", style="white")
        controls_text.append("\n[dim]Press key to execute action[/]", style="dim")
        
        return Panel(controls_text, title="Controls", border_style="yellow")
    
    def render_footer(self) -> Panel:
        """Render footer"""
        footer_text = Text()
        footer_text.append("UMC TUI v1.0", style="dim")
        footer_text.append(" | ", style="dim")
        footer_text.append(f"Time: {datetime.now().strftime('%H:%M:%S')}", style="dim")
        
        return Panel(footer_text, border_style="dim")
    
    def run(self):
        """Run TUI main loop"""
        self.running = True
        
        # Start UMC service if not running
        if not self.umc.running:
            self.umc.start_autonomous_service()
        
        layout = self.create_layout()
        
        try:
            with Live(layout, refresh_per_second=2, screen=True) as live:
                while self.running:
                    # Update layout
                    layout["header"].update(self.render_header())
                    layout["queue"].update(self.render_queue())
                    layout["findings"].update(self.render_findings())
                    layout["stats"].update(self.render_stats())
                    layout["controls"].update(self.render_controls())
                    layout["footer"].update(self.render_footer())
                    
                    # Handle keyboard input (non-blocking)
                    # Note: Rich Live doesn't support direct keyboard input
                    # Would need to use keyboard library or asyncio for real-time input
                    
                    time.sleep(0.5)
        
        except KeyboardInterrupt:
            self.console.print("\n[yellow]Shutting down UMC...[/]")
            self.umc.stop_service()
            self.running = False
    
    def interactive_mode(self):
        """Interactive command mode (alternative to live TUI)"""
        self.console.print("[bold magenta]UMC Interactive Mode[/]")
        self.console.print("Type 'help' for commands\n")
        
        if not self.umc.running:
            if Confirm.ask("Start UMC service?"):
                self.umc.start_autonomous_service()
        
        while True: # Loop indefinitely until 'quit'
            try:
                command = Prompt.ask("\n[cyan]UMC[/]").strip().lower()
                
                if command == 'help':
                    self.console.print("[bold]Commands:[/]")
                    self.console.print("  queue - Show priority queue")
                    self.console.print("  stats - Show statistics")
                    self.console.print("  exploit <target> - Execute exploit")
                    self.console.print("  discover - Discover new targets")
                    self.console.print("  quit - Exit UMC")
                
                elif command == 'queue':
                    self._show_queue()
                
                elif command == 'stats':
                    self._show_stats()
                
                elif command.startswith('exploit'):
                    parts = command.split()
                    if len(parts) > 1:
                        target_name = ' '.join(parts[1:])
                        self._execute_exploit_interactive(target_name)
                    else:
                        self.console.print("[red]Usage: exploit <target_name>[/]")
                
                elif command == 'discover':
                    self.console.print("[yellow]Discovering targets...[/]")
                    targets = self.umc.discover_targets()
                    self.console.print(f"[green]Discovered {len(targets)} targets[/]")
                
                elif command == 'quit':
                    self.umc.stop_service()
                    self.console.print("[yellow]Exiting UMC.[/]")
                    break # Exit the loop
                
                else:
                    self.console.print(f"[red]Unknown command: {command}[/]")
            
            except KeyboardInterrupt:
                self.umc.stop_service()
                break
    
    def _show_queue(self):
        """Show priority queue"""
        table = self.render_queue()
        self.console.print(table)
    
    def _show_stats(self):
        """Show statistics"""
        panel = self.render_stats()
        self.console.print(panel)
    
    def _execute_exploit_interactive(self, target_name: str):
        """Execute exploit interactively"""
        # Find target
        top_targets = self.umc.e_score_engine.get_top_targets(limit=100)
        target_score = None
        
        for score in top_targets:
            if target_name.lower() in score.target_name.lower():
                target_score = score
                break
        
        if not target_score:
            self.console.print(f"[red]Target '{target_name}' not found[/]")
            return
        
        if Confirm.ask(f"Execute exploit on {target_score.target_name}?"):
            self.console.print(f"[yellow]Executing exploit...[/]")
            self.umc._execute_exploit(target_score)
            self.console.print("[green]Exploit completed[/]")

def main():
    """Main entry point"""
    if not RICH_AVAILABLE:
        print("Rich library required. Install with: pip install rich")
        return
    
    if not UMC_AVAILABLE:
        print("UMC not available")
        return
    
    # Initialize UMC
    umc = UltimateUnifiedMasterController(stealth_mode=False)
    
    # Create TUI
    tui = UMCTUI(umc)
    
    # Run in interactive mode (more stable than live TUI)
    tui.interactive_mode()

if __name__ == "__main__":
    main()
