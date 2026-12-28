param($c)
$g=Split-Path $PSScriptRoot; $b=[IO.File]::ReadAllBytes((Join-Path $PSScriptRoot "$c.bin"))
try { $f=[IO.File]::Open((Join-Path $g 'prince.bf'),'Open','ReadWrite','None') } catch { Write-Host 'Close the game first, then try again.'; exit 1 }
$i=0; while($i -lt $b.Length){ $p=[BitConverter]::ToInt64($b,$i); $n=[BitConverter]::ToInt32($b,$i+8); [void]$f.Seek($p,'Begin'); $f.Write($b,$i+12,$n); $i+=12+$n }
$f.Close(); Write-Host "The Prince now wears $c."
