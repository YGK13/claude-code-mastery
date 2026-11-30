# setup-codewiki.ps1
# Run this once to configure the local CodeWiki CLI and generate docs.
# Usage: .\setup-codewiki.ps1 -ApiKey "<your Vercel AI Gateway API key>"
#        Add -CodeWikiPath "<path to codewiki.exe>" if codewiki is not on your PATH.
# Model calls go through Vercel AI Gateway, which speaks the Anthropic
# Messages format at https://ai-gateway.vercel.sh. Model names are gateway
# creator/model slugs.

param(
    [Parameter(Mandatory=$true)]
    [string]$ApiKey,

    # Full path to the codewiki executable. Defaults to whatever is on PATH.
    [string]$CodeWikiPath
)

if ($CodeWikiPath) {
    $CODEWIKI = $CodeWikiPath
} else {
    $found = Get-Command codewiki -ErrorAction SilentlyContinue
    if (-not $found) {
        Write-Host "codewiki was not found on PATH. Install CodeWiki or pass -CodeWikiPath <path>." -ForegroundColor Red
        exit 1
    }
    $CODEWIKI = $found.Source
}
$REPO_DIR = $PSScriptRoot  # this file is in the repo root
$GATEWAY_URL = "https://ai-gateway.vercel.sh"
$MODEL = "anthropic/claude-sonnet-5.5"           # one place to change the main model
$FALLBACK_MODEL = "anthropic/claude-haiku-5.5"

Write-Host "Configuring CodeWiki with Claude via Vercel AI Gateway..." -ForegroundColor Cyan

& $CODEWIKI config set `
    --api-key $ApiKey `
    --base-url $GATEWAY_URL `
    --provider anthropic `
    --main-model $MODEL `
    --cluster-model $MODEL `
    --fallback-model $FALLBACK_MODEL `
    --max-tokens 8192

if ($LASTEXITCODE -ne 0) {
    Write-Host "Config failed. Check your API key." -ForegroundColor Red
    exit 1
}

Write-Host "Validating configuration..." -ForegroundColor Cyan
& $CODEWIKI config validate

if ($LASTEXITCODE -ne 0) {
    Write-Host "Validation failed." -ForegroundColor Red
    exit 1
}

Write-Host "`nGenerating documentation for claude-code-mastery..." -ForegroundColor Cyan
Set-Location $REPO_DIR

& $CODEWIKI generate `
    --include "*.md,*.html,*.py" `
    --exclude "node_modules,dist,.git,setup-codewiki.ps1" `
    --doc-type user-guide `
    --github-pages `
    --instructions "This is a teaching curriculum for Claude Code. Generate documentation that helps instructors and students navigate the curriculum. Describe each module's purpose, key concepts covered and how modules connect to each other. Highlight the templates and examples as practical resources." `
    --verbose

if ($LASTEXITCODE -eq 0) {
    Write-Host "`nDocs generated in ./docs/" -ForegroundColor Green
    Write-Host "Open ./docs/index.html in a browser to view locally." -ForegroundColor Green
    Write-Host "`nTo push docs to GitHub:" -ForegroundColor Cyan
    Write-Host "  git add docs/ && git commit -m 'docs: add CodeWiki generated docs' && git push"
} else {
    Write-Host "Generation failed. Check the output above." -ForegroundColor Red
}
