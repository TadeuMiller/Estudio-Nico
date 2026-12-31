# Estúdio Nico • Continuidade do desenvolvimento

Leia AGENTS.md, este arquivo e o histórico da main antes de continuar. Nunca grave aqui perguntas privadas, dados de conta ou chaves. Atualize o registro a cada bloco e faça commits pequenos em português. A produção de um episódio não envia nada ao GitHub.

## 1. Proteção de cota e simulação

Concluído. O CLI oficial Linux 0.170.0 funciona em `~/.local/bin/codex` com login ChatGPT. O protocolo de conta respondeu sem iniciar geração. Os cinco testes iniciais de `verificar_automatico.py` passaram com rede bloqueada. Exigir Plus, saldo adicional zero e duas janelas conhecidas. Iniciar geração com pelo menos 20% da semana, parar abaixo de 15% e avisar quando retomar. Consultar a cota também durante o desenvolvimento.

## 2A. Execução local

Oito testes automáticos e sete testes oficiais passaram sem rede. O comando agora protege a edição por hashes do motor, materiais e sete arquivos de entrega, mede o tempo por fase, registra eventos privados, bloqueia concorrência e aceita notas. Uma aprovação explícita permite guardar peças. A conferência agrupa falhas e ocorre antes de abrir o codificador.

## 2B. Fontes e cliente

Onze testes passaram com rede bloqueada. O cliente usa diretório descartável, sem shell, com busca apenas na pesquisa. O verificador abre páginas HTTPS públicas e confere trechos literais normalizados em pelo menos dois domínios. Não houve geração real.

## 2C. Roteiro e acervo

Quatorze testes passaram sem rede. A leitura é calculada pelo v2 antes da arte, com vínculos por cartão, avisos, filtros infantis e comparação com edições anteriores. O catálogo inicial importa sete peças e referencia os movimentos originais. A presença do trecho não comprova sozinha a interpretação.

## 2D. Direção e desenhos

Dezesseis testes passaram sem rede. A direção declarativa produz SVG e plano v2 com movimentos, expressões, capa e créditos. Os testes mediram 22 cartões sintéticos em 66 segundos de vídeo e conferiram a criação de miniaturas de revisão. Ainda não foi feita a exportação integral simulada.

## 2E. Comando completo

21 testes rápidos e 1 teste integral passaram sem rede, com entrada fechada, em cópia temporária. A simulação provocou erros no roteiro e na arte, revisou 22 cartões e a capa, exportou 1.980 quadros, verificou os sete arquivos, reaproveitou a edição e registrou aprovação. Montagem e conferências em 18,0 s, exportação e pacote em 112,3 s, reaproveitamento em 0,1 s. Não são tempos de IA real. O saldo foi simulado nos testes.

## 3. Máquina a vapor

A versão de 88,9 s passou em 26 s na conferência local de 2.667 quadros. São 16 cenas, 37 cartões medidos, 167 palavras, fonte mínima de 57 px e pico de 10 caracteres/s. A versão anterior de 101,1 s continua em amostras, fora do Git. Veja o antes e depois em [Vapor_alteracoes.md](Vapor_alteracoes.md). O material entra como exemplo do motor, sem vídeos.

## 4. Compatibilidade do áudio

Reprodução confirmada no FFmpeg 6.1.1-3ubuntu5 extraído dos pacotes assinados do Ubuntu 24.04. A codificação AAC padrão a 128 kb/s alterou o pulo inicial seguido de silêncio. O erro relativo no sinal foi de 21,323% contra o máximo permitido de 15%. Com o quantizador fast ficou em 0,214%, também no 4.2.7. Os oito testes oficiais passaram nas duas versões, inclusive a recusa de uma trilha com efeito divergente. O sistema permaneceu no FFmpeg original.

## 5A. Revisão seletiva

Os 23 testes do modo automático passaram. Há cobertura para uma reprovação visual persistente sem gerar vídeo e para preservar os demais cartões ao corrigir problemas identificados no texto. A publicação inclui as três redes.

## 5B. Uso e documentação

README, guia rápido e AGENTS.md agora distinguem produção automática, produção por etapas e desenvolvimento. Links locais validados e guia com menos de 300 palavras. A criação não depende do editor. A versão consultada foi o Codex CLI oficial 0.170.0 com login ChatGPT.

## 6. Execução autorizada e recuperação da pesquisa

A única execução criativa real parou na pesquisa em 15,1 s. O cliente informou que a busca web estava indisponível. Houve uma chamada ao Codex, nenhuma fonte validada e nenhuma exportação. O registro local do cliente mostrou 30% da semana e 25% das cinco horas antes e depois, sem variação mensurável na precisão exibida. Isso não indica consumo zero. A pergunta e o material privado ficam fora do repositório.

Após o diagnóstico, a pesquisa ganhou uma alternativa. O modelo pode indicar páginas públicas para o programa abrir diretamente e depois selecionar evidências numeradas. A ausência de busca deixou de ficar presa na retomada. A abertura local de três páginas públicas foi verificada. A recuperação completa foi validada apenas no simulador. Não repetir a geração real sem autorização.

A suíte agora soma 73 testes distintos aprovados, sem falhas ou pulos. São 21 do modelo, 18 do leitor, 8 oficiais, 25 automáticos e 1 exportação simulada. As duas últimas suítes foram repetidas após o ajuste. A última exportação de 66 s levou 146,15 s no teste integral.

## 7. Candidato congelado para aceitação • v2.1.0-rc.1

Os comandos oficiais de vapor e chuva foram executados com a entrada fechada e rede bloqueada. Cada pacote verificado tem dois vídeos, capa, legendas, publicação, fontes e ZIP. As edições anteriores permanecem no computador.

| Episódio | Vídeo | Conferência | Renderização e pacote | Reuso |
|---|---:|---:|---:|---:|
| Máquina a vapor | 88,9 s | 26,1 s | 977,5 s | 1,6 s |
| Chuva | 89 s | 30,7 s | 333,0 s | 1,2 s |

A faixa H.264 da chuva coincide por SHA-256 com a da edição anterior. Capa, SRT e MP4 sem som são idênticos byte a byte. O teste técnico não substitui a revisão de uma pessoa no celular. Não foram validadas com o Codex real a pesquisa alternativa nem a criação e revisão visual completas de um assunto inédito.

A seguir, aguardar as três perguntas de famílias diferentes escolhidas pelo usuário. Verificar o saldo das duas janelas antes de iniciar cada execução. Usar a mesma etiqueta, o comando com entrada fechada e nenhum ajuste manual no plano ou desenho. Para cada pergunta, registrar pacote ou diagnóstico, tempos por fase, variação de cota disponível e nota dada pelo usuário. Não declarar automação universal.
