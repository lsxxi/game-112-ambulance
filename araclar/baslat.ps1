# 112 Ambulans - Windows baslatici
# Godot motoru yoksa resmi GitHub surumunden bir kereye mahsus indirir,
# SHA-512 ile dogrular, proje dosyalarini hazirlar ve oyunu acar.
# Her sey proje klasorundeki "motor" klasorunde kalir; sisteme kurulum yapilmaz.

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

$Surum  = '4.7.2-stable'
$ZipAdi = "Godot_v${Surum}_win64.exe.zip"
$Sha512 = '83decd58fdf67b9d657958a1ae6bf1929c20785315a81effe245874cdc57acb709bf868e00778a96984338c1b29dafdb453c6847747694621c6ecf5da2259993'
$Url    = "https://github.com/godotengine/godot/releases/download/$Surum/$ZipAdi"

$Proje     = Split-Path -Parent $PSScriptRoot
$Motor     = Join-Path $Proje 'motor'
$Exe       = Join-Path $Motor "Godot_v${Surum}_win64.exe"
$ExeKonsol = Join-Path $Motor "Godot_v${Surum}_win64_console.exe"

function Yaz([string]$Mesaj, [string]$Renk = 'Gray') { Write-Host $Mesaj -ForegroundColor $Renk }

# 1) Motor yoksa indir, dogrula, ac
if (-not (Test-Path $Exe) -or -not (Test-Path $ExeKonsol)) {
    Yaz "Godot $Surum motoru bulunamadi. Bir kereye mahsus indiriliyor (yaklasik 86 MB)..." Yellow
    New-Item -ItemType Directory -Force -Path $Motor | Out-Null
    $Zip    = Join-Path $Motor $ZipAdi
    $Gecici = "$Zip.indiriliyor"
    if (Test-Path $Gecici) { Remove-Item $Gecici -Force }

    $curl = Get-Command curl.exe -ErrorAction SilentlyContinue
    if ($curl) {
        & $curl.Source -L --fail --retry 3 --retry-delay 2 --progress-bar -o $Gecici $Url
        if ($LASTEXITCODE -ne 0) { throw "Indirme basarisiz oldu (curl kodu $LASTEXITCODE). Internet baglantinizi kontrol edin." }
    } else {
        [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
        Invoke-WebRequest -Uri $Url -OutFile $Gecici -UseBasicParsing
    }

    Yaz 'Dosya dogrulaniyor (SHA-512)...'
    $Hash = (Get-FileHash -Algorithm SHA512 -Path $Gecici).Hash.ToLower()
    if ($Hash -ne $Sha512) {
        Remove-Item $Gecici -Force
        throw 'Indirilen dosyanin dogrulamasi tutmadi, dosya silindi. Lutfen tekrar deneyin.'
    }
    Move-Item $Gecici $Zip -Force

    Yaz 'Arsiv aciliyor...'
    Expand-Archive -Path $Zip -DestinationPath $Motor -Force
    Remove-Item $Zip -Force
    # "_sc_" dosyasi Godot'yu tasinabilir (self-contained) modda calistirir:
    # ayar ve kayitlar da motor klasorunde kalir.
    New-Item -ItemType File -Force -Path (Join-Path $Motor '_sc_') | Out-Null
    # Godot bu klasoru proje dosyasi saymasin
    New-Item -ItemType File -Force -Path (Join-Path $Motor '.gdignore') | Out-Null
    if (-not (Test-Path $Exe)) { throw 'Godot arsivden cikarilamadi.' }
    Yaz 'Motor hazir.' Green
}

# 2) Ilk calistirmada (veya model degistiyse) proje dosyalarini ice aktar
$Imported = Join-Path $Proje '.godot\imported'
$Glb      = Get-Item (Join-Path $Proje 'models\ambulans.glb')
$Scn      = Get-ChildItem -Path $Imported -Filter 'ambulans.glb-*.scn' -ErrorAction SilentlyContinue | Select-Object -First 1
$Onbellek = Join-Path $Proje '.godot\global_script_class_cache.cfg'
if (-not $Scn -or $Scn.LastWriteTime -lt $Glb.LastWriteTime -or -not (Test-Path $Onbellek)) {
    Yaz 'Oyun dosyalari hazirlaniyor (yalnizca ilk acilista, biraz surebilir)...' Yellow
    $p = Start-Process -FilePath $ExeKonsol -ArgumentList @('--headless', '--path', "`"$Proje`"", '--import') `
        -Wait -PassThru -WindowStyle Hidden
    $Scn = Get-ChildItem -Path $Imported -Filter 'ambulans.glb-*.scn' -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $Scn) { throw "Proje dosyalari hazirlanamadi (Godot cikis kodu $($p.ExitCode))." }
}

# 3) Oyunu ac
Yaz 'Oyun aciliyor...' Green
Start-Process -FilePath $Exe -ArgumentList @('--path', "`"$Proje`"")
