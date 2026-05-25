param(
  [switch]$SkipPlaywright
)

$ErrorActionPreference = "Stop"

function Require-Command {
  param(
    [Parameter(Mandatory=$true)][string]$Name,
    [Parameter(Mandatory=$true)][string]$InstallHint
  )

  $cmd = Get-Command $Name -ErrorAction SilentlyContinue
  if (-not $cmd) {
    throw "未找到 $Name。$InstallHint"
  }
  return $cmd.Source
}

$python = Require-Command "python" "请安装 Python 3.12+，并确保 python 已加入 PATH。"
Write-Host "python=$python"
& python --version

& python -m pip --version
if ($LASTEXITCODE -ne 0) {
  throw "当前 Python 无法使用 pip。请先安装 pip，再使用此 skill。"
}

& python -c "import PIL, yaml; print('Python包=OK', PIL.__version__, yaml.__version__)"
if ($LASTEXITCODE -ne 0) {
  throw "缺少必需 Python 包。请运行：python -m pip install -r requirements.txt"
}

if (-not $SkipPlaywright) {
  $node = Require-Command "node" "浏览器验证前请安装 Node.js 20+。"
  Write-Host "node=$node"
  & node --version

  $npm = Require-Command "npm" "浏览器验证前请安装 Node.js/npm。"
  Write-Host "npm=$npm"
  & npm --version

  & playwright --version
  if ($LASTEXITCODE -ne 0) {
    throw "Playwright CLI 不可用。请运行：npm install -g playwright && playwright install chromium"
  }
}

Write-Host "环境=OK"
