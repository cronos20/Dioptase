param([Parameter(Mandatory=$true)][string]$Run)
$ErrorActionPreference = "Stop"
$folder = Join-Path (Join-Path $PSScriptRoot 'runs') $Run
$first = Get-Content -LiteralPath (Join-Path $folder 'events.jsonl') -TotalCount 1 | ConvertFrom-Json
$since = ([datetimeoffset]::Parse($first.utc)).LocalDateTime
$end = Get-Date
$events = foreach ($log in 'System','Application') {
    try {
        Get-WinEvent -FilterHashtable @{LogName=$log; StartTime=$since; EndTime=$end} -ErrorAction Stop |
            Where-Object {
                $_.ProviderName -match 'WHEA|Display|amdwddmg|amdkmdag|BugCheck|WER-SystemErrorReporting|Resource-Exhaustion' -or
                $_.Id -in 41,6008,4101,1000,1001,1002,2004 -or $_.Level -in 1,2
            } | Select-Object TimeCreated,LogName,ProviderName,Id,LevelDisplayName,Message
    } catch {
        if ($_.FullyQualifiedErrorId -notlike 'NoMatchingEventsFound*') { throw }
    }
}
$file = Join-Path $folder ('Windows-' + $end.ToString('yyyyMMdd-HHmmss') + '.json')
[ordered]@{since=$since.ToString('o'); until=$end.ToString('o'); records=@($events)} |
    ConvertTo-Json -Depth 5 | Out-File -LiteralPath $file -Encoding utf8
Write-Output $file
$events | Format-Table TimeCreated,LogName,ProviderName,Id
