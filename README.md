# Gerente Faixa Preta
App (PWA) com informação diária para o gerente PF e PJ. Funciona sozinho: o GitHub coleta os dados e publica o site na ramificação `gh-pages`.

- `index.html`, `app.js`, `estilo.css`: telas do app. `conteudo/`: textos: `frases.json`, `conselhos.json`, `livro.json`, `historias.json`, `setores.json`, `reforma.json`.
- `coletor/` busca cotações, taxas, fundos, agenda e notícias, e escreve a análise do dia.
- `.github/workflows/atualizar.yml` horários das atualizações.
- `historico/` guia de cada dia.

Para trocar uma frase, edite o arquivo em `conteudo/` e salve: o app se atualiza em poucos minutos.
