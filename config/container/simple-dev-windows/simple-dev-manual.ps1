$ErrorActionPreference = 'Stop'
if ($args.Count -ne 0 -or [Console]::IsInputRedirected -or [Console]::IsOutputRedirected) { exit 2 }

function Read-HiddenLine {
    $line = [Text.StringBuilder]::new()
    while ($true) {
        $key = [Console]::ReadKey($true)
        if ($key.Key -eq [ConsoleKey]::Enter) { break }
        if ($key.Key -eq [ConsoleKey]::Backspace) {
            if ($line.Length -gt 0) { $line.Length-- }
        } elseif (-not [char]::IsControl($key.KeyChar)) {
            [void]$line.Append($key.KeyChar)
        }
    }
    [Console]::WriteLine()
    return $line.ToString()
}

$exe = 'C:\simple-cli\codex.exe'
[Console]::Write('Enter API for manual input or the public fixture token DEMO-ONLY to open Codex: ')
$choice = Read-HiddenLine
if ($choice -ceq 'API') {
    $sessionPath = Join-Path ([IO.Path]::GetTempPath()) ([IO.Path]::GetRandomFileName())
    $sessionHome = New-Item -ItemType Directory -Path $sessionPath
    try {
        $env:CODEX_HOME = $sessionHome.FullName
        $helpText = & $exe login --help
        if ($LASTEXITCODE -ne 0 -or -not ($helpText -match '^\s*--with-api-key(?:\s|$)')) {
            [Console]::Error.WriteLine('This Codex does not advertise API input on stdin.')
            exit 2
        }
        [Console]::Write('Manual API input (hidden): ')
        $line = Read-HiddenLine
        if ([string]::IsNullOrEmpty($line)) { exit 2 }
        $OutputEncoding = [Text.UTF8Encoding]::new($false)
        $loginExit = & {
            # Windows PowerShell may surface native stderr as an error record.
            # Discard both native streams and report only the exit code.
            $ErrorActionPreference = 'Continue'
            $line | & $exe login --with-api-key *> $null
            $LASTEXITCODE
        }
        $line = $null
        if ($loginExit -ne 0) {
            [Console]::Error.WriteLine('Codex declined the manual login.')
            exit 1
        }
        & $exe
        exit $LASTEXITCODE
    } finally {
        Remove-Item -LiteralPath $sessionHome.FullName -Recurse -Force
    }
}
if ($choice -cne 'DEMO-ONLY') { exit 2 }
$env:SIMPLE_FIXTURE_API_KEY = 'DEMO-ONLY'
# TOML literal strings preserve spaces and avoid embedded native double quotes.
& $exe -c "model_provider='manual'" -c "model_providers.manual.name='Manual'" -c "model_providers.manual.base_url='http://127.0.0.1:1/v1'" -c "model_providers.manual.env_key='SIMPLE_FIXTURE_API_KEY'" -c "model_providers.manual.wire_api='responses'"
exit $LASTEXITCODE
