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


# Commands run only when the owner explicitly requests a task.
TEMPLATES = {
    "python": ("main.py", 'print("MilkLinux")', "python main.py"),
    "c": (
        "main.c",
        '#include <stdio.h>\nint main(void) { puts("MilkLinux"); return 0; }',
        "cc -Wall -Werror main.c -o app && ./app",
    ),
    "cpp": (
        "main.cpp",
        '#include <iostream>\nint main() { std::cout << "MilkLinux" << std::endl; }',
        "c++ -Wall -Werror main.cpp -o app && ./app",
    ),
    "csharp": (
        "Main.cs",
        'class App { static void Main() { System.Console.WriteLine("MilkLinux"); } }',
        "mcs Main.cs && mono Main.exe",
    ),
    "bash": ("main.sh", "#!/bin/bash\nset -eu\necho MilkLinux", "bash -n main.sh && bash main.sh"),
    "kotlin": (
        "Main.kt",
        'fun main() = println("MilkLinux")',
        "kotlinc Main.kt -include-runtime -d app.jar && java -jar app.jar",
    ),
    "java": (
        "Main.java",
        'class Main { public static void main(String[] args) { System.out.println("MilkLinux"); } }',
        "java Main.java",
    ),
    "go": (
        "main.go",
        'package main\nimport "fmt"\nfunc main(){fmt.Println("MilkLinux")}',
        "go run main.go",
    ),
    "rust": ("main.rs", 'fn main(){println!("MilkLinux");}', "rustc main.rs -o app && ./app"),
    "ruby": ("main.rb", 'puts "MilkLinux"', "ruby main.rb"),
    "lua": ("main.lua", 'print("MilkLinux")', "lua main.lua"),
    "php": ("main.php", '<?php echo "MilkLinux";', "php main.php"),
    "javascript": ("main.js", 'console.log("MilkLinux");', "node main.js"),
    "typescript": (
        "main.ts",
        'const nameOfApp: string = "MilkLinux";\nconsole.log(nameOfApp);',
        "tsc main.ts && node main.js",
    ),
    "zig": (
        "main.zig",
        'const std = @import("std");\npub fn main() void { std.debug.print("MilkLinux", .{}); }',
        "zig run main.zig",
    ),
    "assembly": (
        "main.s",
        ".global _start\n_start:\n mov x0, #0\n mov x8, #93\n svc #0",
        "as -o main.o main.s && ld -o app main.o && ./app",
    ),
}
TOOLS = {
    "python": {
        "venv": "python -m venv .venv",
        "lint": "ruff check main.py",
        "format": "ruff format main.py",
    },
    "bash": {"lint": "shellcheck main.sh", "format": "shfmt -w main.sh"},
    "go": {"format": "gofmt -w main.go"},
    "rust": {"format": "rustfmt main.rs"},
    "c": {"format": "clang-format -i main.c"},
    "cpp": {"format": "clang-format -i main.cpp"},
}


def project(root, cfg, a):
    import re

    from core.runtime import account, atomic, inside, require

    if a.check:
        return launch(root, cfg, ["pacman", "-Q", *profiles()[a.profile]["packages"]])
    require(a.profile in TEMPLATES, "No project template for this profile")
    name = a.new or a.project
    require(
        name and re.fullmatch("[A-Za-z0-9][A-Za-z0-9_-]{0,63}", name),
        "Select a simple project name",
    )
    home = account(root, cfg["user"])[3]
    folder = inside(root, home) / name
    filename, code, cmd = TEMPLATES[a.profile]
    require(not folder.is_symlink(), "Project link refused")
    if a.new:
        folder.mkdir(mode=0o700)
        atomic(folder / filename, code + "\n")
        print(home + "/" + name, flush=True)
    if a.task:
        task = {"test": cmd, **TOOLS.get(a.profile, {})}.get(a.task)
        require(task and folder.is_dir(), "Unknown project or unsupported task")
        return launch(root, cfg, ["bash", "-ec", 'cd -- "$1"\n' + task, "milk", home + "/" + name])
