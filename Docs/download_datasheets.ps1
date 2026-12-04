# Download missing datasheets into the Docs/ subfolders.
# Run from the Docs folder:  powershell -ExecutionPolicy Bypass -File .\download_datasheets.ps1
$ErrorActionPreference = 'Continue'
$ua = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
$files = @(
  @('04_Crystal',           'Kyocera_Crystal_Catalog_CX2016DB.pdf',        'https://ele.kyocera.com/assets/products/crystal-device/cry_e.pdf'),
  @('05_Power_CR2032',      'BS-CR2032-8_LianXin_C7498149.pdf',  'https://datasheet.lcsc.com/datasheet/pdf/5240976ae1dd263cba2c741c23fa30c5.pdf'),
  @('05_Power_CR2032',      'CR2032_Panasonic.pdf',              'https://energy.panasonic.com/dam/master/pdf/en/datasheet/lithium/CR2032_Datasheet_EN.pdf'),
  @('06_Debug_SWD',         'TC2030-NL_Footprint.pdf',           'https://www.tag-connect.com/wp-content/uploads/bsk-pdf-manager/2026/07/NL-TC2030-Footprint.pdf'),
  @('06_Debug_SWD',         'TC2030-IDC-NL.pdf',                 'https://cdn.hackaday.io/files/293411255325344/TC2030-IDC-NL.pdf'),
  @('03_Antenna_2450AT18A100','Johanson_Antenna_Mounting_AppNote.pdf','https://johansontechnology.com/docs/2/jti-antenna-mounting.pdf'),
  @('08_Passives',          'L1_TDK_MLZ1608.pdf',                'https://www.farnell.com/datasheets/3180381.pdf'),
  @('08_Passives',          'FB1_Murata_BLM03AG121SN1.pdf',      'https://shop.eworld.ru/files/downloads/BLM03AG121SN1xpdf.pdf'),
  @('08_Passives',          'C6_Murata_GJM0335C1E1R5WB01.pdf',   'https://pim.murata.com/asset/pim4/ceramicCapacitorSMD/GJM0335C1E1R5WB01-01A-EN_PDF_CERAMICCAPACITORSMD'),
  @('08_Passives',          'C9_Murata_GJM0335C1E2R0WB01.pdf',   'https://pim.murata.com/asset/pim4/ceramicCapacitorSMD/GJM0335C1E2R0WB01-01A-EN_PDF_CERAMICCAPACITORSMD'),
  @('08_Passives',          'C11_Murata_GRM0335C1HR30BA01.pdf',  'https://pim.murata.com/asset/pim4/ceramicCapacitorSMD/GRM0335C1HR30BA01-01A-EN_PDF_CERAMICCAPACITORSMD'),
  @('08_Passives',          'C1_Murata_GRM033R61A225KE47.pdf',   'https://pim.murata.com/asset/pim4/ceramicCapacitorSMD/GRM033R61A225KE47-01A-EN_PDF_CERAMICCAPACITORSMD')
)
foreach ($f in $files) {
  $dir = Join-Path $PSScriptRoot $f[0]; New-Item -ItemType Directory -Force -Path $dir | Out-Null
  $out = Join-Path $dir $f[1]
  if (Test-Path $out) { Write-Host "SKIP  $($f[1]) (exists)"; continue }
  try {
    Invoke-WebRequest -Uri $f[2] -OutFile $out -UserAgent $ua -UseBasicParsing
    $head = [System.Text.Encoding]::ASCII.GetString([System.IO.File]::ReadAllBytes($out)[0..4])
    if ($head -ne '%PDF-') { Remove-Item $out; throw 'not a PDF (blocked or HTML page)' }
    Write-Host "OK    $($f[1])"
  }
  catch { Write-Host "FAIL  $($f[1])  <- $($f[2])" -ForegroundColor Yellow }
}
Write-Host "Done. Files that FAIL: open the URL in a browser and save it manually to the folder shown."
