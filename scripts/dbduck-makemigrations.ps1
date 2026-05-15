param(
    [Parameter(Mandatory = $true)]
    [string]$Module,

    [Parameter(Mandatory = $true)]
    [string]$Message,

    [string[]]$Model
)

$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$existingPythonPath = $env:PYTHONPATH

if ([string]::IsNullOrWhiteSpace($existingPythonPath)) {
    $env:PYTHONPATH = $projectRoot
} else {
    $env:PYTHONPATH = "$projectRoot;$existingPythonPath"
}

$arguments = @("makemigrations", "--module", $Module, "--message", $Message)
foreach ($modelName in $Model) {
    if (-not [string]::IsNullOrWhiteSpace($modelName)) {
        $arguments += @("--model", $modelName)
    }
}

& dbduck @arguments
$exitCode = $LASTEXITCODE

if ([string]::IsNullOrWhiteSpace($existingPythonPath)) {
    Remove-Item Env:PYTHONPATH -ErrorAction SilentlyContinue
} else {
    $env:PYTHONPATH = $existingPythonPath
}

exit $exitCode
