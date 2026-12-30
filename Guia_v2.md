# Estúdio Nico v2 • Guia rápido

## Produzir o episódio da chuva

No terminal do Ubuntu deste computador, em qualquer pasta, rode uma vez

```bash
~/nico chuva
```

O comando lê o [projeto da chuva](exemplos/chuva_completa), confere o plano e produz tudo de novo. Aguarde a mensagem **Edição conferida em**. A pasta fica em `saidas/Como_a_chuva_se_forma/`, ao lado do programa. Novas execuções recebem os sufixos `-02`, `-03` e assim por diante. Se houver erro, a edição anterior continua disponível.

| O que vem na pasta | Como usar |
|---|---|
| MP4 principal | Vídeo vertical com efeitos sonoros, sem voz |
| MP4 terminado em `_sem_som` | Mesma imagem, sem faixa de áudio |
| `Capa.png` | Capa vertical |
| `Publicacao.txt` | Título, descrições e hashtags para cada rede |
| `Fontes_e_licencas.txt` | Referências, créditos e limites de uso |
| `Legendas.srt` | Legendas opcionais. O texto já aparece no balão |
| ZIP | Os seis arquivos acima, prontos para guardar ou transferir |

A produção usa o computador local, sem chamadas de IA, chaves ou serviços de voz. Publicar nas redes continua sendo uma decisão sua.

## Começar outro tema

**Envie a pergunta neste chat.** Se quiser, acrescente a idade do público, a duração ou uma ideia que não pode faltar. Se abrir outra conversa, indique também este guia.

| Etapa | O que a IA prepara no chat | Onde você aprova |
|---|---|---|
| Roteiro | Pesquisa em fontes públicas, explicação encadeada em linguagem simples, referências e estimativa de leitura | Leia as falas e aprove o roteiro aqui antes dos desenhos |
| Direção e arte | Desenhos em SVG, plano de cenas, movimentos, textos dos balões, sons e capa. A IA mostra os quadros principais e demonstra uma ação difícil se necessário | Confira a explicação, o tamanho dos desenhos e a leitura no chat |
| Produção | A IA roda as conferências e o comando, revisa os vídeos e entrega o pacote | Veja a versão final no celular antes de publicar |

A IA deve mostrar qualquer mudança de sentido ou corte de texto para aprovação. Se faltar um movimento, ela deve explicar a limitação antes de alterar o leitor. O programa produz episódios já preparados. Uma pergunta sozinha ainda precisa da pesquisa, dos desenhos e da direção feitos no chat.

## Repetir ou conferir

- Para conferir a chuva sem gerar novos arquivos, use `~/nico chuva --conferir`.
- Para um projeto preparado fora do catálogo, use `~/nico "/caminho/do/episodio"`. A pasta deve conter `plano.json`, o SVG citado no plano, `roteiro.txt` com uma fala por linha, `edicao.json`, `Publicacao.txt` e `Fontes_e_licencas.txt`. O [catálogo](catalogo.json) associa um nome curto a uma pasta.
- Para reduzir o uso de CPU, acrescente `--processos 2`. Para escolher outro local, acrescente `--saida ~/Videos`.

O motor confere o texto aprovado, a leitura, a boca, as margens, a presença e o tamanho do desenho, a capa, os MP4 e o ZIP. A precisão científica, o sentido da ilustração e a aparência dentro dos aplicativos precisam de revisão humana. As [margens das redes](Redes_v2.md) são estimativas.

## Instalação e testes

O atalho `~/nico` aponta para o arquivo `nico` deste repositório. Dentro da pasta do motor, `./nico chuva` é equivalente. Se mudar a pasta de lugar, confira o destino do atalho. O ambiente testado é Ubuntu no WSL, com Python, NumPy, skia-python, Cairo, librsvg, DejaVu Sans, FFmpeg e FFprobe. O lançador usa `NICO_PYTHON` se indicado, depois a instalação em `.venv`, o ambiente já instalado em `~/EstudioNico/.venv` ou o Python do sistema.

Para repetir os testes a partir da raiz do repositório neste computador, execute

```bash
~/EstudioNico/.venv/bin/python -B verificar.py
~/EstudioNico/.venv/bin/python -B verificar_leitor.py
~/EstudioNico/.venv/bin/python -B verificar_oficial.py
```

O motor anterior permanece em `~/EstudioNico/nico`. Os planos v1 deste repositório continuam acessíveis por `ler.py`. A etiqueta `antes-da-v2` guarda a última versão do leitor v1 com o trecho da chuva.
