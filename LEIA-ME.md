# OndeCompro em Taubaté?

App que mostra os preços dos mercados de Taubaté e onde cada produto está mais barato.
Link: https://jpjao26-debug.github.io/ondecompro-taubate/

- **Mercados com loja online:** Tenda (filial de Taubaté), Shibata (Av. Bandeirantes), Semar (Taubaté I · Vila Iapi),
  Pão de Açúcar (Av. Independência), Atacadão (Av. Dom Pedro I), Carrefour Hiper (Av. Charles Schnneider) e Tauste (loja de Taubaté).
  O Tauste autorizou o uso por telefone, sem fins comerciais (o app de Taubaté não tem anúncios).
- **Só encarte:** Max Atacadista (Av. dos Imigrantes) e Assaí.
- **Quando atualiza:** sozinho na nuvem do GitHub, por volta das 7h, 12h e 18h. Não usa o PC.

## O que tem nesta pasta

| Arquivo / pasta | Para que serve |
|---|---|
| `enviar_mudancas.bat` | Manda para o GitHub as mudanças que o Claude deixou na pasta. |
| `contato.txt` | Nome e e-mail que aparecem no site. |
| `coletor/` | O robô (Python). |
| `site/` | O app e as páginas do site. |
| `dados/` | Histórico de preços e encartes já lidos. |
| `nuvem/robo.yml` | Os horários e passos do robô no GitHub. |

## Se algo der errado

- Em **Actions** (https://github.com/jpjao26-debug/ondecompro-taubate/actions), abra a última execução para ver o que cada mercado coletou.
- Se um mercado falhar, o app continua com os preços da coleta anterior dele.
- Para rodar na hora: **Actions → Robô de preços → Run workflow**.
