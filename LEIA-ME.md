# OndeCompro em Taubaté?

App que mostra os preços dos mercados de Taubaté e onde cada produto está mais barato.

- **Mercados com loja online:** Tenda (filial de Taubaté), Shibata (Av. Bandeirantes), Semar (Taubaté I · Vila Iapi),
  Pão de Açúcar (Av. Independência), Atacadão (Av. Dom Pedro I), Carrefour Hiper (Av. Charles Schnneider) e Tauste (loja de Taubaté).
  O Tauste autorizou o uso por telefone, sem fins comerciais (o app de Taubaté não tem anúncios).
- **Só encarte:** Max Atacadista (Av. dos Imigrantes) e Assaí.
- **Quando atualiza:** sozinho na nuvem do GitHub, por volta das 7h, 12h e 18h. Não usa o PC.
- **Link do app:** https://jpjao26-debug.github.io/ondecompro-taubate/

## Ligar (uma vez só)

Dê dois cliques em `ligar_nuvem.bat` e siga os passos (criar o repositório, colocar a chave do Gemini, enviar).
Quando a primeira coleta terminar com o sinal verde em **Actions**, abra **Settings → Pages**, escolha
**gh-pages** e **/(root)** e clique em **Save**.

## Se algo der errado

- Em **Actions**, clique na última execução para ver o que cada mercado coletou.
- Se um mercado falhar, o app continua com os preços da coleta anterior dele.
- Para rodar na hora: **Actions → Robô de preços → Run workflow**.
