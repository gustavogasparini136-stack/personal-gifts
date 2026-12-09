@echo off
rem Gera o post do dia e reconstrói o blog. Agende com o Agendador de Tarefas do Windows (veja BLOG-README.md).
cd /d "%~dp0"
python blog\gerar_post.py --novo --build >> blog\gerar_post.log 2>&1
