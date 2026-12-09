# Blog automático da Personal Gift's

Dois artigos novos por semana (segunda e quinta) sobre presentes corporativos, escrito pela Claude e publicado no site.

## Como funciona

```
blog/posts/*.md        ← fonte de cada artigo (texto em Markdown com cabeçalho)
blog/gerar_post.py     ← gera o post do dia com a Claude e monta as páginas
lp/blog/index.html     ← listagem (gerada)
lp/blog/posts/*.html   ← cada artigo (gerado)
lp/blog/feed.xml       ← RSS (gerado)
lp/index.html          ← a LP mostra os 3 últimos posts entre os marcadores BLOG:START / BLOG:END
```

O gerador escolhe um tema do banco interno (mais de 50 temas, com prioridade sazonal: Páscoa em março, Dia das Mães em abril, fim de ano a partir de agosto…), evita repetir o que já foi publicado, pede o artigo à Claude e salva em `blog/posts/AAAA-MM-DD-slug.md`. Em seguida reconstrói todas as páginas.

## Comandos

```powershell
pip install anthropic
```

```powershell
python blog/gerar_post.py --build
```
Só reconstrói o HTML a partir dos `.md` (não chama a Claude). Use depois de editar ou apagar um post.

```powershell
python blog/gerar_post.py --novo --build
```
Escreve o post de hoje e reconstrói. É o comando que o agendamento roda.

```powershell
python blog/gerar_post.py --novo --build --tema "Kits de boas-vindas para estagiários"
```
Força um tema específico.

```powershell
python blog/gerar_post.py --listar-temas
```
Mostra o banco de temas e marca os já usados.

## Credenciais da Claude

Na sua máquina, o mais simples é entrar com a conta do Console: `ant auth login` (abre o navegador; o script usa a sessão automaticamente). Alternativa: criar uma chave em console.anthropic.com e definir a variável `ANTHROPIC_API_KEY`.

Atenção: se o Claude Code avisar que o `/login` dele está expirando, rode `/login` antes de continuar, senão ele pode passar a usar essa conta do Console e cobrar a conversa nela.

Custo estimado por artigo com o modelo `claude-opus-5-5`: cerca de US$ 0,06 (um post de 800 palavras usa por volta de 1.500 tokens de entrada e 2.500 de saída). Um mês de posts diários fica abaixo de US$ 2.

## Agendamento diário

### Opção A — GitHub Actions (recomendada se o site é publicado a partir do repositório)

1. Suba esta pasta para um repositório no GitHub (GitHub Pages, Netlify, Vercel ou Cloudflare Pages publicam a pasta `lp/` automaticamente a cada commit).
2. Em *Settings → Secrets and variables → Actions*, crie o secret `ANTHROPIC_API_KEY` e, opcionalmente, a variable `SITE_URL` (ex.: `https://personalgifts.com.br`).
3. O workflow `.github/workflows/blog-diario.yml` roda todo dia às 07:00 de Brasília, gera o post, reconstrói o blog e faz o commit. Para testar na hora: aba *Actions → Post diário do blog → Run workflow*.

### Opção B — Agendador de Tarefas do Windows (site hospedado por FTP/cPanel)

1. Garanta que `python` e `pip install anthropic` funcionam nesta máquina e que as credenciais estão configuradas (acima).
2. Crie a tarefa, trocando o caminho pelo caminho real desta pasta:

```powershell
schtasks /Create /SC DAILY /ST 07:00 /TN "PersonalGifts Blog" /TR "\"C:\caminho\para\a\pasta\gerar_post_diario.bat\""
```

3. Depois que o post é gerado, a pasta `lp/` precisa ir para a hospedagem. Se a hospedagem aceita FTP, dá para acrescentar ao final do `.bat` um envio com WinSCP (`winscp.com /script=enviar.txt`) ou usar a sincronização do próprio cPanel. Se preferir, eu monto esse passo quando souber qual é a hospedagem.

O log fica em `blog/gerar_post.log`.

## Editar, apagar ou escrever um post à mão

Cada post é um arquivo de texto em `blog/posts/`. O cabeçalho é assim:

```
---
titulo: Como planejar o kit de fim de ano da empresa
data: 2026-12-09
categoria: Dicas de compra
resumo: Uma frase que aparece nos cards e na busca do Google.
tema: kit-fim-de-ano-planejamento
capa: n31.jpg
---

Texto do artigo em Markdown. Use ## para subtítulos, - para listas, **negrito**.
```

Categorias aceitas: Ideias, Por que personalizar, Datas comemorativas, Dicas de compra, Tendências. A capa é o nome de uma imagem em `lp/img/`. Depois de mexer, rode `python blog/gerar_post.py --build`.

Para acrescentar temas ao banco, edite o dicionário `TEMAS` em `blog/gerar_post.py`.
