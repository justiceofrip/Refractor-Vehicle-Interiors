# Builds only my copy of the VR client (vrsrc). -Test runs its whole test suite.
param([string[]]$Target=@('BF2142VRClient','BF2142VRLauncher','BF2142VRStereoIntegrationSmoke','BF2142VRWalkerScreensTests'),[switch]$Test)
$env:TEMP='G:\BF2142WalkerCockpit\build\tmp';$env:TMP=$env:TEMP;$env:TMPDIR=$env:TEMP
$vs=& "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe" -latest -products '*' -property installationPath
& "$vs\Common7\Tools\Launch-VsDevShell.ps1" -VsInstallationPath $vs -Arch x86 -HostArch amd64 -SkipAutomaticLocation | Out-Null
$b='G:\BF2142WalkerCockpit\vrsrc\build\bf2142-x86'
if($Test){cmake --build $b --parallel 6 | Select-Object -Last 3; ctest --test-dir $b -j 4 --output-on-failure | Select-Object -Last 14}
else{cmake --build $b --parallel 6 --target $Target | Select-String 'error|warning|FAILED|Linking' | ForEach-Object {$_.Line.Substring(0,[Math]::Min(300,$_.Line.Length))}}
exit $LASTEXITCODE
