# ChatBI 一键启动脚本
Write-Host "🚀 启动 ChatBI..." -ForegroundColor Cyan

# 启动后端（设置 UTF-8 编码，避免 emoji 日志乱码）
Write-Host "`n📡 启动 FastAPI 后端 (http://localhost:8000)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot'; `$env:PYTHONIOENCODING='utf-8'; .venv\Scripts\python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload"

# 等待后端就绪
Write-Host "⏳ 等待后端启动..." -ForegroundColor Gray
Start-Sleep -Seconds 4

# 启动前端
Write-Host "🎨 启动 Vue3 前端 (http://localhost:5173)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\web'; npm run dev"

Write-Host "`n✅ 服务已启动！" -ForegroundColor Green
Write-Host "   前端: http://localhost:5173" -ForegroundColor Cyan
Write-Host "   后端: http://localhost:8000" -ForegroundColor Cyan
Write-Host "   API文档: http://localhost:8000/docs`n" -ForegroundColor Cyan
