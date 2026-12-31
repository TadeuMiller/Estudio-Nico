# Estúdio Nico • Continuidade do desenvolvimento

Leia AGENTS.md, este arquivo e o histórico da main antes de continuar. Nunca grave aqui perguntas privadas, dados de conta ou chaves. Atualize o registro a cada bloco e faça commits pequenos em português. A produção de um episódio não envia nada ao GitHub.

## 1. Proteção de cota e simulação

Concluído. O CLI oficial Linux 0.170.0 funciona em `~/.local/bin/codex` com login ChatGPT. O protocolo de conta respondeu sem iniciar geração. Os cinco testes iniciais de `verificar_automatico.py` passaram com rede bloqueada. Exigir Plus, saldo adicional zero e duas janelas conhecidas. Iniciar geração com pelo menos 20% da semana, parar abaixo de 15% e avisar quando retomar. Consultar a cota também durante o desenvolvimento.

## 2A. Execução local

Oito testes automáticos e sete testes oficiais passaram sem rede. O comando agora protege a edição por hashes do motor, materiais e sete arquivos de entrega, mede o tempo por fase, registra eventos privados, bloqueia concorrência e aceita notas. Uma aprovação explícita permite guardar peças. A conferência agrupa falhas e ocorre antes de abrir o codificador.

A seguir, implementar a criação, a revisão independente e a retomada a partir de perguntas. A entrada de temas novos continua bloqueada até o simulador passar. Em seguida vêm o vapor local ainda sem commit, o áudio no FFmpeg 6.1.1 e os guias. Não iniciar uma geração real antes dos testes integrais.
