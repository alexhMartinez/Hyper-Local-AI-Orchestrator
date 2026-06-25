import json
import re
import ast
import click
from pydantic import BaseModel, Field
from typing import List, Optional
from .client import OllamaClient
from .workspace import WorkspaceManager

class Task(BaseModel):
    file_path: str = Field(..., description="The relative path to the file to create or modify.")
    action: str = Field(..., description="Either 'create' or 'modify'.")
    description: str = Field(..., description="A detailed description of the changes to make.")

class Engine:
    def __init__(self, client: OllamaClient, workspace: WorkspaceManager, model: str = "llama3"):
        self.client = client
        self.workspace = workspace
        self.model = model

    def run(self, prompt: str):
        click.echo(click.style(f"[*] Starting LocalOrchestrator Engine with model '{self.model}'", fg="green"))
        
        if not self.client.check_health():
            click.echo(click.style("[!] Error: Local Ollama daemon is not reachable at {self.client.base_url}. Is it running?", fg="red"))
            return

        # 1. Plan
        click.echo("[*] Step 1: Planning tasks based on user request...")
        tasks = self._plan(prompt)
        if not tasks:
            click.echo(click.style("[!] No tasks generated. Exiting.", fg="yellow"))
            return
        
        click.echo(f"[*] Planned {len(tasks)} tasks:")
        for i, t in enumerate(tasks, 1):
            click.echo(f"  {i}. {t.action.upper()} {t.file_path}: {t.description}")

        # 2. Execute & 3. Validate
        for i, task in enumerate(tasks, 1):
            click.echo(f"\n[*] Step 2/3: Executing Task {i}/{len(tasks)} - {task.file_path}")
            new_content = self._execute(task)
            
            if self._validate(task.file_path, new_content):
                click.echo(click.style(f"  [+] Validation passed for {task.file_path}", fg="green"))
                try:
                    self.workspace.write_file(task.file_path, new_content)
                    click.echo(f"  [+] Wrote updates to {task.file_path}")
                except Exception as e:
                    click.echo(click.style(f"  [-] Failed to write to {task.file_path}: {e}", fg="red"))
            else:
                click.echo(click.style(f"  [-] Validation failed for {task.file_path}. Skipping write.", fg="red"))

        click.echo(click.style("\n[*] All tasks completed successfully.", fg="green", bold=True))

    def _plan(self, user_prompt: str) -> List[Task]:
        context_map = self.workspace.get_context_map()
        context_str = json.dumps(context_map, indent=2)[:10000] # truncate to avoid huge context
        
        system_prompt = f"""You are an expert AI orchestrator. Given a user request and a summary of the current workspace context, break down the user request into a strict JSON list of discrete file tasks.
Your response MUST be a valid JSON array of objects, where each object has:
- "file_path": relative path to the file
- "action": "create" or "modify"
- "description": what exactly to do in this file

Current Workspace Context:
{context_str}

User Request: {user_prompt}

Output ONLY the JSON list, nothing else."""

        response = self.client.generate(system_prompt, model=self.model)
        
        try:
            # Find json block if wrapped in markdown
            match = re.search(r'\[.*\]', response, re.DOTALL)
            json_str = match.group(0) if match else response
            data = json.loads(json_str)
            return [Task(**t) for t in data]
        except (json.JSONDecodeError, ValueError) as e:
            click.echo(click.style(f"[!] Failed to parse planning response: {e}\nResponse was:\n{response}", fg="red"))
            return []

    def _execute(self, task: Task) -> str:
        current_content = ""
        if task.action == "modify":
            try:
                current_content = self.workspace.read_file(task.file_path)
            except FileNotFoundError:
                current_content = ""

        prompt = f"""You are an expert software engineer. Perform the following task.
Task File: {task.file_path}
Task Action: {task.action}
Task Description: {task.description}

Current Content (if any):
{current_content}

Output ONLY the raw file content that should be written to the file. DO NOT wrap it in markdown blocks (like ```python). Start the file content immediately. Do not provide explanations."""

        response = self.client.generate(prompt, model=self.model)
        
        # Strip potential markdown code blocks if the model ignored instructions
        if response.startswith("```"):
            response = re.sub(r'^```[a-zA-Z]*\n', '', response)
            response = re.sub(r'\n```$', '', response)
            
        return response.strip() + "\n"

    def _validate(self, file_path: str, content: str) -> bool:
        """Syntactically verify the output file before saving."""
        if file_path.endswith('.py'):
            try:
                ast.parse(content)
                return True
            except SyntaxError as e:
                click.echo(click.style(f"  [!] Syntax error in generated Python code: {e}", fg="red"))
                return False
        elif file_path.endswith('.json'):
            try:
                json.loads(content)
                return True
            except json.JSONDecodeError as e:
                click.echo(click.style(f"  [!] Invalid JSON generated: {e}", fg="red"))
                return False
        # Fallback for other file types
        return True
