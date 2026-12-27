# Measurements / Medições

One Termux host, Android API 35, aarch64, 4 KiB pages, MemTotal 3,771,736 KiB. python3 scripts/benchmark.py measured five sequential invocations of milk run bash -c : against the existing 12,175 KiB tree. It includes Python, PRoot and Bash. ru_maxrss is the maximum child high-water mark reported to Python, not total Android memory.

| Session launcher | wall ms | median ms | max child RSS KiB |
|---|---|---:|---:|
|original CLI|778.6, 782.1, 723.3, 766.0, 698.3|766.0|20512|
|lazy imports|668.0, 646.8, 663.7, 658.3, 640.2|658.3|17416|

Uma amostra de um aparelho, sob carga de construção variável. Sem controle de temperatura, cache ou bateria. Não extrapole a diferença para outras versões ou para a imagem completa. O perfil lowmem limita a concorrência de compilação. milk clean só mostra o tamanho até receber --apply. A sessão padrão não inicia servidor gráfico nem serviços. Não remova bibliotecas apenas porque não aparecem em um processo específico.

After locale, timezone and account additions, the existing tree measured 17,904 KiB. Five final runs took 780.1, 645.5, 669.3, 658.0 and 693.5 ms. Median 669.3 ms, max child RSS 17,820 KiB. Após essas adições, mediana de 669,3 ms. A imagem limpa ocupa substancialmente mais espaço.
