# FAQ / Perguntas frequentes

**Does it replace Android? Substitui o Android?**

No. Android supplies the kernel and enforces the real permissions. Não. O kernel e as permissões reais continuam sob controle do Android.

**Why does login skip a password? Por que login não pede senha?**

Termux already controls access to the environment. The launcher chooses an identity under PRoot. Anyone controlling Termux can choose root. O usuário do Termux pode escolher qualquer identidade simulada. Uma senha Linux não cria isolamento.

**Can I upgrade the original prototype into the full image? Posso converter o protótipo?**

There is no safe automatic merge of untracked ELF files and a Pacman database. Keep the prototype intact. Use ./milk install to create full alongside original. Não existe migração automática segura de binários sem metadados. Use ./milk install para criar full ao lado de original.

**Can I use systemctl or a GPU? Posso usar systemctl ou GPU?**

Systemd libraries and tools can be dependencies. There is no systemd PID 1. Start foreground applications. GPU support is device-specific and unverified. Bibliotecas systemd podem estar presentes. Não há boot systemd. Use programas em primeiro plano. GPU ainda depende de testes.

**Can I publish my backup? Posso publicar o backup?**

No. It can contain credentials and private data. Build the distributable separately. Não. A imagem pública deve vir de pacotes assinados e fontes revisadas, sem dados da instalação privada.
