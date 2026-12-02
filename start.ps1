[CmdletBinding()]
param(
    [int]$Port = 8000,
    [switch]$NoUpdate,
    [switch]$NoBrowser,
    [switch]$CheckOnly
)

$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
Set-Location $root

$repoBranch = "main"
$url = "http://127.0.0.1:$Port/"

function Write-Step($text) {
    Write-Host ""
    Write-Host "== $text" -ForegroundColor Cyan
}

function Write-Info($text) {
    Write-Host "   $text"
}

function Write-WarningLine($text) {
    Write-Host "   ! $text" -ForegroundColor Yellow
}

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    throw "Не найден git. Установите Git и повторите запуск."
}

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    throw "Не найден Python. Установите Python 3.10+ и повторите запуск."
}

if (-not (Test-Path (Join-Path $root ".git"))) {
    throw "Папка проекта не является git-репозиторием. Клонируйте проект по README."
}

Write-Step "Проверяю версию"

$current = (& git rev-parse --short HEAD).Trim()
$branch = (& git branch --show-current).Trim()
if (-not $branch) { $branch = $repoBranch }

Write-Info "Сейчас: $current (ветка $branch)"

if (-not $NoUpdate) {
    $remoteRef = "origin/$branch"
    $fetchOk = $true

    try {
        & git fetch origin $branch --quiet
        if ($LASTEXITCODE -ne 0) { $fetchOk = $false }
    }
    catch {
        $fetchOk = $false
    }

    if (-not $fetchOk) {
        Write-WarningLine "Не удалось проверить обновления на GitHub. Запускаю текущую версию."
    }
    else {
        $remote = (& git rev-parse $remoteRef).Trim()
        $local = (& git rev-parse HEAD).Trim()

        if ($remote -eq $local) {
            Write-Info "Уже последняя версия."
        }
        else {
            $dirty = (& git status --porcelain)
            if ($dirty) {
                Write-WarningLine "Есть локальные изменения — обновление пропущено."
                Write-Info "Закоммитьте их или выполните: git stash"
            }
            else {
                Write-Info "Найдена новая версия, скачиваю..."
                & git pull --ff-only origin $branch
                if ($LASTEXITCODE -ne 0) {
                    Write-WarningLine "Не удалось применить обновление. Запускаю текущую версию."
                }
                else {
                    $current = (& git rev-parse --short HEAD).Trim()
                    Write-Info "Обновлено до $current."
                }
            }
        }

        $latest = (& git log -1 --format="%h %s (%cr)" $remoteRef 2>$null)
        if ($latest) {
            Write-Info "Последний коммит: $latest"
        }
    }
}

if ($CheckOnly) {
    Write-Step "Проверка завершена"
    exit 0
}

$venv = Join-Path $root "venv"
$venvPython = Join-Path $venv "Scripts\python.exe"

if (-not (Test-Path $venvPython)) {
    Write-Step "Создаю виртуальное окружение"
    & python -m venv $venv
    if ($LASTEXITCODE -ne 0) {
        throw "Не удалось создать виртуальное окружение."
    }
}

Write-Step "Проверяю зависимости"

$requirements = Join-Path $root "requirements.txt"
$hashFile = Join-Path $venv ".requirements.sha256"
$requirementsHash = (Get-FileHash $requirements -Algorithm SHA256).Hash
$savedHash = if (Test-Path $hashFile) { (Get-Content $hashFile -Raw).Trim() } else { "" }

$djangoOk = $false
& $venvPython -c "import django" 2>$null
if ($LASTEXITCODE -eq 0) { $djangoOk = $true }

if ($requirementsHash -ne $savedHash -or -not $djangoOk) {
    & $venvPython -m pip install --quiet --disable-pip-version-check -r $requirements
    if ($LASTEXITCODE -ne 0) {
        throw "Не удалось установить зависимости."
    }
    Set-Content -Path $hashFile -Value $requirementsHash
}
else {
    Write-Info "Зависимости уже установлены."
}

Write-Step "Применяю миграции"
& $venvPython (Join-Path $root "manage.py") migrate --noinput
if ($LASTEXITCODE -ne 0) {
    throw "Миграции завершились ошибкой."
}

$busy = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
if ($busy) {
    Write-WarningLine "Порт $Port уже занят."
    Write-Info "Возможно, сайт уже запущен: $url"
    if (-not $NoBrowser) {
        Start-Process $url
    }
    exit 0
}

Write-Step "Запускаю сайт"
Write-Info "Адрес: $url"
Write-Info "Остановить: Ctrl+C"

if (-not $NoBrowser) {
    Start-Job -ScriptBlock {
        param($address)
        Start-Sleep -Seconds 2
        Start-Process $address
    } -ArgumentList $url | Out-Null
}

& $venvPython (Join-Path $root "manage.py") runserver "127.0.0.1:$Port"
