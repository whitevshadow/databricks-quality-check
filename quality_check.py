# Databricks notebook source
# DBTITLE 1,Portable Databricks Quality Check
# MAGIC %md
# MAGIC # Portable Databricks Quality Check
# MAGIC
# MAGIC Drop this notebook (plus `.ruff.toml`, `.sqlfluff`, `.sqlfluffignore`,
# MAGIC `.yamllint.yml`, `requirements-quality.txt`) into the **root of any
# MAGIC Databricks Repo** and run it. No project-specific paths or folder
# MAGIC names are hardcoded — it auto-detects everything from where this
# MAGIC notebook lives.
# MAGIC
# MAGIC - **Ruff** → Python linting
# MAGIC - **SQLFluff** → SQL linting
# MAGIC - **Yamllint** → YAML linting
# MAGIC - **Pytest** → Unit tests (only if test files are found)

# COMMAND ----------

# DBTITLE 1,Install quality tools
# MAGIC %pip install ruff sqlfluff yamllint pytest

# COMMAND ----------

# DBTITLE 1,Restart Python
dbutils.library.restartPython()

# COMMAND ----------

# DBTITLE 1,Detect project root and verify structure
import os
import subprocess
import sys
from pathlib import Path


def detect_project_root() -> str:
    """Resolve the repo root from the running notebook's own path.

    Works for any user / any repo name — nothing is hardcoded. Falls back
    to the current working directory if the notebook context API is not
    available (e.g. when run outside Databricks).
    """
    try:
        ctx = dbutils.notebook.entry_point.getDbutils().notebook().getContext()
        notebook_path = ctx.notebookPath().get()  # e.g. /Repos/user/repo/quality_check
        workspace_root = "/Workspace" + notebook_path
        return str(Path(workspace_root).parent)
    except Exception:
        return os.getcwd()


PROJECT_ROOT = detect_project_root()
os.chdir(PROJECT_ROOT)

print("=" * 60)
print("PROJECT ROOT")
print("=" * 60)
print(f"Working directory: {os.getcwd()}")
print()

required_configs = [".ruff.toml", ".sqlfluff", ".yamllint.yml"]

print("Configuration files:")
for c in required_configs:
    exists = Path(c).exists()
    status = "OK" if exists else "MISSING"
    print(f"  [{status}] {c}")

print("=" * 60)

# COMMAND ----------

# DBTITLE 1,Discover targets
# MAGIC %md
# MAGIC ## Auto-discovery
# MAGIC
# MAGIC Instead of hardcoding folder names like `transformations/` or `ddl/`,
# MAGIC every check runs against the whole project root, scoped by its own
# MAGIC ignore file (`.sqlfluffignore`, ruff's `extend-exclude`, yamllint's
# MAGIC `ignore` list). This works no matter how the target project is laid
# MAGIC out.

# COMMAND ----------

# DBTITLE 1,Common excludes
EXCLUDE_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    ".ruff_cache",
    ".pytest_cache",
    ".databricks",
    "dist",
    "build",
    ".vscode",
    ".idea",
}


def find_files(root: str, suffixes: tuple[str, ...]) -> list[str]:
    matches = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS and not d.endswith(".egg-info")]
        for f in filenames:
            if f.endswith(suffixes):
                matches.append(str(Path(dirpath) / f))
    return matches


python_files = find_files(PROJECT_ROOT, (".py",))
sql_files = find_files(PROJECT_ROOT, (".sql",))
yaml_files = find_files(PROJECT_ROOT, (".yml", ".yaml"))
test_files = [f for f in python_files if Path(f).name.startswith("test_") or Path(f).name.endswith("_test.py")]

print(f"Python files found : {len(python_files)}")
print(f"SQL files found    : {len(sql_files)}")
print(f"YAML files found   : {len(yaml_files)}")
print(f"Test files found   : {len(test_files)}")

# COMMAND ----------

# DBTITLE 1,Run Ruff
print("=" * 60)
print("RUFF - Python Linting")
print("=" * 60)

if not python_files:
    print("No Python files found - skipping")
    ruff_result = subprocess.CompletedProcess(args=[], returncode=0)
else:
    ruff_result = subprocess.run(
        [sys.executable, "-m", "ruff", "check", "."],
        text=True,
        capture_output=True,
        cwd=PROJECT_ROOT,
    )
    if ruff_result.stdout:
        print(ruff_result.stdout)
    if ruff_result.stderr:
        print(ruff_result.stderr)

if ruff_result.returncode == 0:
    print("\nRuff: PASS")
else:
    print(f"\nRuff: FAIL (exit code {ruff_result.returncode})")

print("=" * 60)

# COMMAND ----------

# DBTITLE 1,Run SQLFluff
print("=" * 60)
print("SQLFLUFF - SQL Linting")
print("=" * 60)

if not sql_files:
    print("No SQL files found - skipping")
    sqlfluff_result = subprocess.CompletedProcess(args=[], returncode=0)
else:
    sqlfluff_result = subprocess.run(
        [sys.executable, "-m", "sqlfluff", "lint", "."],
        text=True,
        capture_output=True,
        cwd=PROJECT_ROOT,
    )
    if sqlfluff_result.stdout:
        print(sqlfluff_result.stdout)
    if sqlfluff_result.stderr:
        print(sqlfluff_result.stderr)

if sqlfluff_result.returncode == 0:
    print("\nSQLFluff: PASS")
else:
    print(f"\nSQLFluff: FAIL (exit code {sqlfluff_result.returncode})")

print("=" * 60)

# COMMAND ----------

# DBTITLE 1,Run Yamllint
print("=" * 60)
print("YAMLLINT - YAML Linting")
print("=" * 60)

if not yaml_files:
    print("No YAML files found - skipping")
    yamllint_result = subprocess.CompletedProcess(args=[], returncode=0)
else:
    yamllint_result = subprocess.run(
        [sys.executable, "-m", "yamllint", "-c", ".yamllint.yml", "."],
        text=True,
        capture_output=True,
        cwd=PROJECT_ROOT,
    )
    if yamllint_result.stdout:
        print(yamllint_result.stdout)
    if yamllint_result.stderr:
        print(yamllint_result.stderr)

if yamllint_result.returncode == 0:
    print("\nYamllint: PASS")
else:
    print(f"\nYamllint: FAIL (exit code {yamllint_result.returncode})")

print("=" * 60)

# COMMAND ----------

# DBTITLE 1,Run Pytest
print("=" * 60)
print("PYTEST - Unit Tests")
print("=" * 60)

if not test_files:
    print("No test files found")
    print("Pytest: NO TESTS")
    pytest_result = subprocess.CompletedProcess(args=[], returncode=0)
else:
    pytest_result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", *test_files],
        text=True,
        capture_output=True,
        cwd=PROJECT_ROOT,
    )
    if pytest_result.stdout:
        print(pytest_result.stdout)
    if pytest_result.stderr:
        print(pytest_result.stderr)

    if pytest_result.returncode == 0:
        print("\nPytest: PASS")
    else:
        print(f"\nPytest: FAIL (exit code {pytest_result.returncode})")

print("=" * 60)

# COMMAND ----------

# DBTITLE 1,Final Quality Report
print("\n" + "=" * 60)
print("           DATABRICKS QUALITY CHECK")
print("=" * 60)
print()
print(f"Project Root: {PROJECT_ROOT}")
print()

checks = {
    "Ruff      ": ruff_result.returncode,
    "SQLFluff  ": sqlfluff_result.returncode,
    "Yamllint  ": yamllint_result.returncode,
    "Pytest    ": pytest_result.returncode,
}

failed = False

for name, code in checks.items():
    status = "PASS" if code == 0 else "FAIL"
    if name == "Pytest    " and not test_files:
        status = "NO TESTS"
    print(f"{name} : {status}")

    if code != 0:
        failed = True

print()
print("=" * 60)

if failed:
    print("          QUALITY CHECK FAILED")
    print("=" * 60)
    raise RuntimeError("One or more quality checks failed. Review the output above.")
else:
    print("       ALL QUALITY CHECKS PASSED")
    print("=" * 60)
    print("\nRepository is ready for deployment")
