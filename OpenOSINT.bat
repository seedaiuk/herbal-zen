@echo off
title OpenOSINT
set ANTHROPIC_BASE_URL=http://localhost:8082
set ANTHROPIC_API_KEY=freecc
uvx --from openosint openosint
pause
