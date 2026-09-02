import click
import os
import json
from datetime import datetime
from reviewer import review_code
from report import print_report
from dotenv import load_dotenv
load_dotenv()

@click.group()
def cli():
    """CodeSentinel — AI-powered code reviewer for your terminal."""
    pass

@cli.command()
@click.argument("filepath", type=click.Path(exists=True))
@click.option("--lang", default=None, help="Language hint: cpp, python, js")
@click.option("--save", is_flag=True, help="Save review to history")
def review(filepath, lang, save):
    """Review a single code file."""
    from rich.console import Console
    from rich.spinner import Spinner
    from rich.live import Live

    console = Console()

    with open(filepath, "r", encoding="utf-8") as f:
        code = f.read()

    if not lang:
        ext = filepath.rsplit(".", 1)[-1].lower()
        lang_map = {"cpp": "C++", "cc": "C++", "cxx": "C++", "py": "Python",
                    "js": "JavaScript", "ts": "TypeScript", "java": "Java", "c": "C"}
        lang = lang_map.get(ext, "unknown")

    console.print(f"\n[bold blue]CodeSentinel[/bold blue] reviewing [cyan]{filepath}[/cyan] ({lang})\n")

    with Live(Spinner("dots", text="Analyzing with AI..."), refresh_per_second=10):
        issues = review_code(code, lang, filepath)

    print_report(issues, filepath)

    if save:
        save_history(filepath, issues)
        console.print("[dim]✓ Review saved to history.json[/dim]\n")

@cli.command()
@click.argument("folderpath", type=click.Path(exists=True))
@click.option("--save", is_flag=True, help="Save all reviews to history")
def scan(folderpath, save):
    """Scan an entire folder and review all code files."""
    from rich.console import Console
    from rich.live import Live
    from rich.spinner import Spinner

    console = Console()

    EXTENSIONS = {".cpp", ".cc", ".cxx", ".c", ".py", ".js", ".ts", ".java"}
    lang_map = {"cpp": "C++", "cc": "C++", "cxx": "C++", "py": "Python",
                "js": "JavaScript", "ts": "TypeScript", "java": "Java", "c": "C"}

    files = []
    for root, dirs, filenames in os.walk(folderpath):
        dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', '__pycache__']]
        for filename in filenames:
            ext = os.path.splitext(filename)[1].lower()
            if ext in EXTENSIONS:
                files.append(os.path.join(root, filename))

    if not files:
        console.print("[yellow]No code files found in folder.[/yellow]")
        return

    console.print(f"\n[bold blue]CodeSentinel[/bold blue] scanning [cyan]{folderpath}[/cyan]")
    console.print(f"[dim]Found {len(files)} file(s) to review...[/dim]\n")

    total_issues = 0
    total_critical = 0

    total_issues = 0
    total_critical = 0

    from concurrent.futures import ThreadPoolExecutor

    def scan_file(filepath):
        ext = filepath.rsplit(".", 1)[-1].lower()
        lang = lang_map.get(ext, "unknown")
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            code = f.read()
        issues = review_code(code, lang, filepath)
        return filepath, issues

    with ThreadPoolExecutor(max_workers=4) as executor:
        results = list(executor.map(scan_file, files))

    for filepath, issues in results:
        print_report(issues, filepath)
        total_issues += len(issues)
        total_critical += sum(1 for i in issues if i.get("severity") == "critical")
        if save:
            save_history(filepath, issues)

    console.print(f"\n[bold]Scan complete:[/bold] {len(files)} files, {total_issues} issues ({total_critical} critical)\n")

@cli.command()
@click.argument("filepath", type=click.Path(exists=True))
@click.option("--lang", default=None, help="Language hint")
def fix(filepath, lang):
    """Get AI-suggested fixed version of your code."""
    from rich.console import Console
    from rich.live import Live
    from rich.spinner import Spinner
    from rich.panel import Panel
    from fixer import fix_code

    console = Console()

    with open(filepath, "r", encoding="utf-8") as f:
        code = f.read()

    if not lang:
        ext = filepath.rsplit(".", 1)[-1].lower()
        lang_map = {"cpp": "C++", "cc": "C++", "py": "Python", "js": "JavaScript"}
        lang = lang_map.get(ext, "unknown")

    console.print(f"\n[bold blue]CodeSentinel Fix Mode[/bold blue] — fixing [cyan]{filepath}[/cyan]\n")

    with Live(Spinner("dots", text="Generating fixes with AI..."), refresh_per_second=10):
        fixed_code = fix_code(code, lang)

    outpath = filepath.rsplit(".", 1)[0] + "_fixed." + filepath.rsplit(".", 1)[-1]
    with open(outpath, "w", encoding="utf-8") as f:
        f.write(fixed_code)

    console.print(Panel(f"[green]✓ Fixed file saved to:[/green] {outpath}", border_style="green"))
    console.print()

@cli.command()
def history():
    """Show past review history."""
    from rich.console import Console
    from rich.table import Table

    console = Console()

    if not os.path.exists("history.json"):
        console.print("[yellow]No history found. Run with --save flag to record reviews.[/yellow]")
        return

    with open("history.json", "r") as f:
        records = json.load(f)

    table = Table(title="Review History", show_lines=True)
    table.add_column("Date", style="dim")
    table.add_column("File", style="cyan")
    table.add_column("Issues", justify="center")
    table.add_column("Critical", style="red", justify="center")
    table.add_column("Score", style="green", justify="center")

    for r in records[-20:]:
        table.add_row(
            r.get("date", ""),
            os.path.basename(r.get("file", "")),
            str(r.get("total", 0)),
            str(r.get("critical", 0)),
            str(r.get("score", 0)) + "/100"
        )

    console.print(table)

@cli.command()
@click.argument("repo")
@click.argument("pr_number", type=int)
def pr(repo, pr_number):
    """Review a GitHub Pull Request. Format: owner/repo PR_NUMBER"""
    from github_reviewer import review_pr
    if "/" not in repo:
        from rich.console import Console
        Console().print("[red]Error: repo must be in format owner/repo[/red]")
        return
    owner, repo_name = repo.split("/", 1)
    review_pr(owner, repo_name, pr_number)

def save_history(filepath, issues):
    history = []
    if os.path.exists("history.json"):
        with open("history.json", "r") as f:
            history = json.load(f)

    critical = sum(1 for i in issues if i.get("severity") == "critical")
    warning = sum(1 for i in issues if i.get("severity") == "warning")

    if critical == 0 and warning == 0:
        score = 95
    elif critical == 0:
        score = max(60, 90 - warning * 8)
    else:
        score = max(20, 60 - critical * 15 - warning * 5)

    history.append({
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "file": filepath,
        "total": len(issues),
        "critical": critical,
        "score": score
    })

    with open("history.json", "w") as f:
        json.dump(history, f, indent=2)

if __name__ == "__main__":
    cli()
