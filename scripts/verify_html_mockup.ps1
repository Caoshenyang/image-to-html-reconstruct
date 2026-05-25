param(
  [Parameter(Mandatory=$true)][string]$Html,
  [Parameter(Mandatory=$false)][string]$Reference,
  [Parameter(Mandatory=$true)][string]$OutDir,
  [Parameter(Mandatory=$false)][string]$Viewport = "1440x1200",
  [Parameter(Mandatory=$false)][string]$Prefix = "page",
  [Parameter(Mandatory=$false)][string]$BrowserChannel = "auto",
  [Parameter(Mandatory=$false)][string]$BrowserExecutable,
  [Parameter(Mandatory=$false)][string]$PythonExecutable,
  [Parameter(Mandatory=$false)][string[]]$Clip = @(),
  [switch]$FullPage
)

$ErrorActionPreference = "Stop"

New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

$htmlPath = Resolve-Path -LiteralPath $Html
$htmlUri = [System.Uri]::new($htmlPath.Path).AbsoluteUri
$browserPng = Join-Path $OutDir "browser.png"

$viewportParts = $Viewport.Split("x")
if ($viewportParts.Count -ne 2) {
  throw "Viewport must use WIDTHxHEIGHT, for example 1440x1200."
}

$width = [int]$viewportParts[0]
$height = [int]$viewportParts[1]
$fullPageJs = if ($FullPage) { "true" } else { "false" }
$channelJson = ConvertTo-Json $BrowserChannel -Compress
$executableJson = ConvertTo-Json $BrowserExecutable -Compress

$captureJs = @"
const { chromium } = require('playwright');

const requestedChannel = $channelJson;
const requestedExecutable = $executableJson;
const htmlUri = '$htmlUri';
const screenshotPath = '$($browserPng.Replace("\", "\\"))';

function launchCandidates() {
  if (requestedExecutable) {
    return [{ label: requestedExecutable, options: { executablePath: requestedExecutable } }];
  }

  if (requestedChannel && requestedChannel !== 'auto') {
    if (requestedChannel === 'chromium') {
      return [{ label: 'bundled chromium', options: {} }];
    }
    return [{ label: requestedChannel, options: { channel: requestedChannel } }];
  }

  return [
    { label: 'msedge', options: { channel: 'msedge' } },
    { label: 'chrome', options: { channel: 'chrome' } },
    { label: 'bundled chromium', options: {} },
  ];
}

(async () => {
  const errors = [];
  let browser;

  for (const candidate of launchCandidates()) {
    try {
      browser = await chromium.launch(candidate.options);
      console.log('browser_channel=' + candidate.label);
      break;
    } catch (error) {
      errors.push(candidate.label + ': ' + error.message);
    }
  }

  if (!browser) {
    throw new Error(
      'Unable to launch a browser. Tried: ' + errors.join(' | ') +
      '\nInstall Microsoft Edge/Chrome, pass -BrowserExecutable, or run `pnpm exec playwright install chromium`.'
    );
  }

  const page = await browser.newPage({ viewport: { width: $width, height: $height }, deviceScaleFactor: 1 });
  await page.goto(htmlUri, { waitUntil: 'networkidle' });
  await page.screenshot({ path: screenshotPath, fullPage: $fullPageJs });
  await browser.close();
})().catch((error) => {
  console.error(error.stack || error.message || String(error));
  process.exit(1);
});
"@

$tmpJs = Join-Path $OutDir "capture.js"
Set-Content -LiteralPath $tmpJs -Value $captureJs -Encoding UTF8

$previousNodePath = $env:NODE_PATH
$globalNodeModules = $null
try {
  $globalNodeModules = (& npm root -g 2>$null).Trim()
} catch {
  $globalNodeModules = $null
}

if ($globalNodeModules -and (Test-Path -LiteralPath $globalNodeModules)) {
  if ($env:NODE_PATH) {
    $env:NODE_PATH = "$globalNodeModules;$env:NODE_PATH"
  } else {
    $env:NODE_PATH = $globalNodeModules
  }
}

try {
  node $tmpJs
  if ($LASTEXITCODE -ne 0) {
    throw "Browser capture failed. Install Playwright globally with `npm install -g playwright`, pass -BrowserExecutable, or use -BrowserChannel msedge/chrome/chromium."
  }
} finally {
  $env:NODE_PATH = $previousNodePath
}

if (-not (Test-Path -LiteralPath $browserPng)) {
  throw "Browser capture did not produce the expected screenshot: $browserPng"
}

Write-Host "browser_screenshot=$browserPng"

if ($Reference) {
  $scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
  $compareScript = Join-Path $scriptDir "compare_mockup.py"
  $pythonCommand = $PythonExecutable
  if (-not $pythonCommand) {
    $pythonFromPath = Get-Command python -ErrorAction SilentlyContinue
    if ($pythonFromPath) {
      $pythonCommand = $pythonFromPath.Source
    }
  }
  if (-not $pythonCommand) {
    $pyFromPath = Get-Command py -ErrorAction SilentlyContinue
    if ($pyFromPath) {
      $pythonCommand = $pyFromPath.Source
    }
  }
  if (-not $pythonCommand) {
    $candidatePython = Join-Path $env:LocalAppData "Programs\Python\Python312\python.exe"
    try {
      if (Test-Path -LiteralPath $candidatePython) {
        $pythonCommand = $candidatePython
      }
    } catch {
      $pythonCommand = $candidatePython
    }
  }
  if (-not $pythonCommand) {
    throw "Python was not found. Pass -PythonExecutable or install Python with Pillow to run image comparison."
  }

  $args = @(
    $compareScript,
    "--reference", $Reference,
    "--candidate", $browserPng,
    "--out-dir", $OutDir,
    "--prefix", $Prefix
  )
  foreach ($clipSpec in $Clip) {
    $args += @("--clip", $clipSpec)
  }
  & $pythonCommand @args
  if ($LASTEXITCODE -ne 0) {
    throw "Image comparison failed. Ensure Pillow is installed for the selected Python: $pythonCommand"
  }
}
