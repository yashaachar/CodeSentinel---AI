from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich import box

console = Console()

SEVERITY_CONFIG = {
    "critical": {"icon": "●", "color": "bold red",     "label": "CRITICAL", "bg": "red"},
    "warning":  {"icon": "●", "color": "bold yellow",  "label": "WARNING",  "bg": "yellow"},
    "info":     {"icon": "●", "color": "bold cyan",    "label": "INFO",     "bg": "cyan"},
}

def print_report(issues: list, filepath: str):
    if not issues:
        console.print(Panel(
            "[bold green]✓ No issues found! Your code looks clean.[/bold green]",
            title="[bold]CodeSentinel Report[/bold]",
            border_style="green"
        ))
        return

    # Count by severity
    counts = {"critical": 0, "warning": 0, "info": 0}
    for issue in issues:
        sev = issue.get("severity", "info").lower()
        if sev in counts:
            counts[sev] += 1

    # Header summary
    summary = Text()
    summary.append(f"  {filepath}\n", style="bold white")
    summary.append(f"  {len(issues)} issue(s) found:  ", style="dim")
    summary.append(f"● {counts['critical']} critical  ", style="bold red")
    summary.append(f"● {counts['warning']} warning  ", style="bold yellow")
    summary.append(f"● {counts['info']} info", style="bold cyan")
    
    console.print()
    console.print(Panel(summary, title="[bold blue]CodeSentinel Report[/bold blue]", border_style="blue"))
    console.print()

    # Sort: critical first, then warning, then info
    order = {"critical": 0, "warning": 1, "info": 2}
    issues_sorted = sorted(issues, key=lambda x: order.get(x.get("severity", "info").lower(), 3))

    for i, issue in enumerate(issues_sorted, 1):
        sev = issue.get("severity", "info").lower()
        cfg = SEVERITY_CONFIG.get(sev, SEVERITY_CONFIG["info"])

        line_num = issue.get("line", 0)
        line_str = f"Line {line_num}" if line_num and line_num > 0 else "General"
        title    = issue.get("title", "Unknown issue")
        desc     = issue.get("description", "")
        fix      = issue.get("fix", "")

        # Issue header
        header = Text()
        header.append(f" {cfg['icon']} ", style=cfg["color"])
        header.append(f"[{cfg['label']}]", style=cfg["color"])
        header.append(f"  {line_str}  ", style="dim")
        header.append(title, style="bold white")

        console.print(header)

        # Description + Fix
        if desc:
            console.print(f"   [dim]Problem:[/dim] {desc}")
        if fix:
            console.print(f"   [dim]Fix:    [/dim] [green]{fix}[/green]")

        console.print()

    # Footer score
    if counts["critical"] == 0 and counts["warning"] == 0:
        score, color = 95, "green"
    elif counts["critical"] == 0:
        score, color = max(60, 90 - counts["warning"] * 8), "yellow"
    else:
        score, color = max(20, 60 - counts["critical"] * 15 - counts["warning"] * 5), "red"

    console.print(Panel(
        f"[bold {color}]Code Health Score: {score}/100[/bold {color}]\n"
        f"[dim]  Fix {counts['critical']} critical issue(s) to improve your score.[/dim]" if counts["critical"] > 0
        else f"[bold {color}]Code Health Score: {score}/100[/bold {color}]",
        border_style=color,
        title="[bold]Summary[/bold]"
    ))
    console.print()
