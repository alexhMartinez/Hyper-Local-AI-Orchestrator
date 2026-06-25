import click
import os
from orchestrator.client import OllamaClient
from orchestrator.workspace import WorkspaceManager
from orchestrator.engine import Engine

@click.group()
def cli():
    """LocalOrchestrator: A zero-cloud, terminal-native AI Orchestrator."""
    pass

@cli.command()
@click.option('--dir', '-d', default='.', help='Target directory for initialization.')
def init(dir):
    """Initialize a new LocalOrchestrator environment (optional)."""
    target = os.path.abspath(dir)
    click.echo(click.style(f"[*] Initializing in {target}", fg="cyan"))
    os.makedirs(target, exist_ok=True)
    click.echo(click.style("[+] Done.", fg="green"))

@cli.command()
@click.argument('prompt')
@click.option('--dir', '-d', default='.', help='Target project directory.')
@click.option('--model', '-m', default='llama3', help='Ollama model to use.')
@click.option('--url', '-u', default='http://localhost:11434', help='Ollama API URL.')
def run(prompt, dir, model, url):
    """Run an orchestration prompt against the target directory."""
    target = os.path.abspath(dir)
    click.echo(f"[*] Target Directory: {target}")
    click.echo(f"[*] Request: {prompt}")
    
    try:
        client = OllamaClient(base_url=url)
        workspace = WorkspaceManager(root_dir=target)
        engine = Engine(client=client, workspace=workspace, model=model)
        
        engine.run(prompt)
    except Exception as e:
        click.echo(click.style(f"[!] Fatal Error: {e}", fg="red"))

if __name__ == "__main__":
    cli()
