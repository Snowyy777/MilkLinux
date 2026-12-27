from core.config import profiles
from core.packages import apply_profile
from core.runtime import launch

RECIPES = {
    "python": "python -m venv .venv && source .venv/bin/activate",
    "cpp": "cmake -S . -B build -G Ninja && cmake --build build -j2",
    "developer": "git init && make -j2",
    "web": "npm init",
    "server": "python -m http.server --bind 127.0.0.1 8000",
    "assembly": "as -o main.o main.s && ld -o main main.o",
    "go": "go mod init example.local/app",
    "rust": "cargo new app",
    "csharp": "mcs Main.cs && mono Main.exe",
    "java": "javac Main.java && java Main",
    "database": "sqlite3 local.db",
}


def setup(root, cfg, name, apply):
    spec = profiles()[name]
    print("Packages:", *spec["packages"])
    print("Login defaults:", spec["env"])
    print("Example inside guest:", RECIPES.get(name, "milk login (from Termux)"))
    if apply:
        apply_profile(root, cfg, name)
        if name == "python":
            launch(root, cfg, ["python", "-m", "venv", ".milk-venv"], check=True)
            print("Inside guest: source ~/.milk-venv/bin/activate")
    else:
        print(f"To install: milk dev {name} --apply")
