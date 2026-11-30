@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ===============================================================
echo  Liga o OndeCompro em Taubate? na nuvem (GitHub)
echo  Ele vai coletar sozinho as 7h, 12h e 18h, sem usar este PC.
echo ===============================================================
echo.
if exist ".git" goto ENVIAR
echo PASSO 1: criar o repositorio no GitHub
echo Vai abrir a pagina de novo repositorio. Nela:
echo   - em "Repository name" deixe:  ondecompro-taubate
echo   - marque "Public" (o site gratuito do GitHub so funciona em publico)
echo   - NAO marque "Add a README"
echo   - clique em "Create repository"
echo.
pause
start "" "https://github.com/new?name=ondecompro-taubate&visibility=public"
echo.
echo Quando tiver clicado em "Create repository", volte aqui.
pause
echo.
echo PASSO 2: a chave do Gemini (para ler os encartes)
echo Vai abrir a pagina de segredos do repositorio novo. Nela:
echo   - em "Name" escreva:  GEMINI_API_KEY
echo   - em "Secret" cole a chave do Gemini (a mesma do seu chaves.env)
echo   - clique em "Add secret"
echo.
pause
start "" "https://github.com/jpjao26-debug/ondecompro-taubate/settings/secrets/actions/new"
echo.
echo Quando tiver clicado em "Add secret", volte aqui.
pause
echo.
:ENVIAR
echo PASSO 3: enviando o app e o robo para o GitHub...
if not exist "contato.txt" if exist "..\ondecompro\contato.txt" copy /y "..\ondecompro\contato.txt" "contato.txt" >nul
if not exist ".github\workflows" mkdir ".github\workflows"
copy /y "nuvem\robo.yml" ".github\workflows\robo.yml" >nul
if not exist ".git" (
  git init -q -b main
  git remote add origin https://github.com/jpjao26-debug/ondecompro-taubate.git
)
rem identidade do Git: a mesma do app de Ubatuba (ou a do GitHub, se nao achar)
git config user.name >nul 2>&1
if errorlevel 1 (
  for /f "delims=" %%n in ('git -C "..\ondecompro" config user.name 2^>nul') do git config user.name "%%n"
)
git config user.name >nul 2>&1
if errorlevel 1 git config user.name "jpjao26-debug"
git config user.email >nul 2>&1
if errorlevel 1 (
  for /f "delims=" %%e in ('git -C "..\ondecompro" config user.email 2^>nul') do git config user.email "%%e"
)
git config user.email >nul 2>&1
if errorlevel 1 git config user.email "jpjao26-debug@users.noreply.github.com"
git add -A
git diff --cached --name-only | findstr /i /l "chaves.env navegador_robo .env" >nul
if not errorlevel 1 (
  echo ATENCAO: um arquivo secreto ia ser enviado. Parei sem enviar nada.
  git reset -q
  pause
  exit /b 1
)
git commit -q -m "OndeCompro em Taubate? com robo na nuvem"
git push -q -u origin main
if errorlevel 1 (
  echo Nao consegui enviar. Mande um print desta janela.
  pause
  exit /b 1
)
echo.
echo Pronto! A primeira coleta na nuvem ja comecou (leva uns 40 a 60 minutos).
echo Vou abrir a pagina onde da para acompanhar.
echo.
echo DEPOIS que a coleta terminar com o sinal verde, falta 1 coisa:
echo   Settings - Pages - em "Branch" escolha "gh-pages" e "/(root)" - Save
echo O link do app vai ser: https://jpjao26-debug.github.io/ondecompro-taubate/
start "" "https://github.com/jpjao26-debug/ondecompro-taubate/actions"
pause
