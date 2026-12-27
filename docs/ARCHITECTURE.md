# Architecture / Arquitetura

Termux runs a Python standard-library controller. It resolves the project directory, validates typed settings and invokes PRoot with an argument vector, explicit binds, a simulated identity and a clean guest environment. One foreground PRoot process owns each session. Bash starts directly. PAM remains the responsibility of Linux account programs. Android supplies the kernel and the real app UID. PRoot provides no trustworthy privilege separation.

O controlador no Termux lê a conta no rootfs e inicia o Bash diretamente. Cada sessão é um processo PRoot em primeiro plano. O UID é simulado, o kernel e as permissões reais são do Android. Um programa convidado pode acessar dados do Termux. Nunca execute imagens não confiáveis. Não há systemd como PID 1.

Source and state are separate. core, cli, configs, branding and profiles describe the distribution. rootfs is private live state. .local holds host settings, tools and locks. dist is disposable build output. Only verified upstream inputs may enter a public image. Pacman remains the only guest package manager.

O construtor não lê a instalação pessoal. Instalações novas usam extração em área separada e ativação após validação. Operações que dependem do Arch completo devem explicar componentes ausentes na base mínima.

## Named installations / Instâncias nomeadas

core/instances.py resolves original to rootfs/ and other names to .local/instances/NAME/rootfs/. Each named instance has its own config.json and operation.lock beside the tree. The controller passes the selected root to sessions, package commands, account tools, desktop and diagnostics. Staging is private and only the final rename makes the installation visible.

A seleção ocorre no host. O nome original preserva a árvore e a configuração anteriores. Cada nova instância possui rootfs, configuração e trava próprios. A árvore só aparece na lista após ativação. O nome da instância e a conta Linux são independentes.
