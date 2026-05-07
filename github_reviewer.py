import os
import requests
import json
from reviewer import review_code

GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")
HEADERS = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github.v3+json"
}

def get_pr_files(owner: str, repo: str, pr_number: int) -> list:
    """Get list of files changed in a PR."""
    url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}/files"
    response = requests.get(url, headers=HEADERS)
    if response.status_code != 200:
        raise Exception(f"GitHub API error: {response.status_code} — {response.json().get('message')}")
    return response.json()

def get_file_content(owner: str, repo: str, filepath: str, ref: str) -> str:
    """Get raw file content from GitHub."""
    url = f"https://api.github.com/repos/{owner}/{repo}/contents/{filepath}?ref={ref}"
    response = requests.get(url, headers=HEADERS)
    if response.status_code != 200:
        return ""
    import base64
    content = response.json().get("content", "")
    return base64.b64decode(content).decode("utf-8", errors="ignore")

def get_pr_head(owner: str, repo: str, pr_number: int) -> str:
    """Get the head SHA of a PR."""
    url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}"
    response = requests.get(url, headers=HEADERS)
    return response.json()["head"]["sha"]

def post_pr_comment(owner: str, repo: str, pr_number: int, body: str):
    """Post a general comment on a PR."""
    url = f"https://api.github.com/repos/{owner}/{repo}/issues/{pr_number}/comments"
    data = {"body": body}
    response = requests.post(url, headers=HEADERS, json=data)
    return response.status_code == 201

def format_comment(issues: list, filepath: str) -> str:
    """Format issues into a GitHub markdown comment."""
    if not issues:
        return f"✅ **CodeSentinel** — No issues found in `{filepath}`"

    critical = [i for i in issues if i.get("severity") == "critical"]
    warnings  = [i for i in issues if i.get("severity") == "warning"]
    info      = [i for i in issues if i.get("severity") == "info"]

    lines = [f"## 🔍 CodeSentinel Review — `{filepath}`\n"]
    lines.append(f"**{len(issues)} issue(s) found:** 🔴 {len(critical)} critical · 🟡 {len(warnings)} warning · 🔵 {len(info)} info\n")
    lines.append("---")

    for issue in issues:
        sev = issue.get("severity", "info")
        icon = {"critical": "🔴", "warning": "🟡", "info": "🔵"}.get(sev, "🔵")
        line_num = issue.get("line", 0)
        location = f"Line {line_num}" if line_num and line_num > 0 else "General"

        lines.append(f"\n{icon} **[{sev.upper()}]** `{location}` — {issue.get('title', '')}")
        lines.append(f"- **Problem:** {issue.get('description', '')}")
        lines.append(f"- **Fix:** {issue.get('fix', '')}")

    # Score
    if len(critical) == 0 and len(warnings) == 0:
        score = 95
    elif len(critical) == 0:
        score = max(60, 90 - len(warnings) * 8)
    else:
        score = max(20, 60 - len(critical) * 15 - len(warnings) * 5)

    lines.append(f"\n---\n**Code Health Score: {score}/100**")
    lines.append("\n> *Reviewed by [CodeSentinel](https://github.com/yashaachar/CodeSentinel) — AI-powered code reviewer*")

    return "\n".join(lines)

def review_pr(owner: str, repo: str, pr_number: int):
    """Main function to review a GitHub PR."""
    from rich.console import Console
    console = Console()

    if not GITHUB_TOKEN:
        console.print("[red]Error: GITHUB_TOKEN not set.[/red]")
        console.print("[dim]Run: $env:GITHUB_TOKEN='your_ghp_token'[/dim]")
        return

    LANG_MAP = {"cpp": "C++", "cc": "C++", "py": "Python", "js": "JavaScript",
                "ts": "TypeScript", "java": "Java", "c": "C"}
    CODE_EXTS = {"cpp", "cc", "cxx", "c", "py", "js", "ts", "java"}

    console.print(f"\n[bold blue]CodeSentinel[/bold blue] reviewing PR [cyan]#{pr_number}[/cyan] in [cyan]{owner}/{repo}[/cyan]\n")

    try:
        files = get_pr_files(owner, repo, pr_number)
        head_sha = get_pr_head(owner, repo, pr_number)

        code_files = [f for f in files if f["filename"].rsplit(".", 1)[-1].lower() in CODE_EXTS]

        if not code_files:
            console.print("[yellow]No code files found in this PR.[/yellow]")
            return

        console.print(f"[dim]Found {len(code_files)} code file(s) in PR...[/dim]\n")

        all_comments = []

        for f in code_files:
            filepath = f["filename"]
            ext = filepath.rsplit(".", 1)[-1].lower()
            lang = LANG_MAP.get(ext, "unknown")

            console.print(f"  Reviewing [cyan]{filepath}[/cyan]...")

            code = get_file_content(owner, repo, filepath, head_sha)
            if not code:
                continue

            issues = review_code(code, lang, filepath)
            comment = format_comment(issues, filepath)
            all_comments.append(comment)

            console.print(f"  [dim]→ {len(issues)} issue(s) found[/dim]")

        # Post combined comment
        full_comment = "\n\n---\n\n".join(all_comments)
        full_comment += "\n\n---\n> 🤖 *Automated review by CodeSentinel*"

        success = post_pr_comment(owner, repo, pr_number, full_comment)

        if success:
            console.print(f"\n[bold green]✓ Review posted to PR #{pr_number} on GitHub![/bold green]")
            console.print(f"[dim]View at: https://github.com/{owner}/{repo}/pull/{pr_number}[/dim]\n")
        else:
            console.print("[red]Failed to post comment. Check your token permissions.[/red]")

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
