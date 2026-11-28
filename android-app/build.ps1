$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
function Run($exe,[string[]]$argv){& $exe @argv;if($LASTEXITCODE -ne 0){throw "Build step failed: $exe"}}
$src='D:\MisthosAxias_AndroidSDK'
$android=(Get-ChildItem "$src\platform" -Recurse -Filter android.jar | Select-Object -First 1).FullName
$tools=(Get-ChildItem "$src\fast-tools" -Recurse -Filter aapt2.exe | Select-Object -First 1).Directory.FullName
if(!$android -or !$tools){throw 'Android SDK missing'}
$build=Join-Path $PSScriptRoot 'build'
New-Item -ItemType Directory -Force "$build\classes","$build\dex"|Out-Null
Run "$tools\aapt2.exe" @('compile','--dir','res','-o',"$build\resources.zip")
Run "$tools\aapt2.exe" @('link','-I',$android,'--manifest','AndroidManifest.xml','-o',"$build\unsigned.apk","$build\resources.zip")
Run 'javac' @('-encoding','UTF-8','--release','8','-classpath',$android,'-d',"$build\classes",'src\gr\misthosaxias\app\MainActivity.java')
Run 'jar' @('cf',"$build\java.jar",'-C',"$build\classes",'.')
Run "$tools\d8.bat" @('--min-api','23','--lib',$android,'--output',"$build\dex","$build\java.jar")
Run 'jar' @('uf',"$build\unsigned.apk",'-C',"$build\dex",'classes.dex')
Run "$tools\zipalign.exe" @('-f','4',"$build\unsigned.apk","$build\aligned.apk")
$keyDir=Join-Path $env:LOCALAPPDATA 'MisthosAxiasSigning'
New-Item -ItemType Directory -Force $keyDir|Out-Null
$ks=Join-Path $keyDir 'release.p12'
$pwFile=Join-Path $keyDir 'password.dpapi'
if(!(Test-Path $ks)){
 if(Test-Path $pwFile){throw 'Existing password without keystore. Stop to preserve key.'}
 $pw=[Guid]::NewGuid().ToString('N')+[Guid]::NewGuid().ToString('N')
 ConvertTo-SecureString $pw -AsPlainText -Force | ConvertFrom-SecureString | Set-Content -LiteralPath $pwFile
 $env:MISTHOS_KEY_PASS=$pw
 Run 'keytool' @('-genkeypair','-keystore',$ks,'-storetype','PKCS12','-storepass:env','MISTHOS_KEY_PASS','-keypass:env','MISTHOS_KEY_PASS','-alias','misthosaxias','-keyalg','RSA','-keysize','3072','-validity','10000','-dname','CN=Misthos Axias')
}else{
 if(!(Test-Path $pwFile)){throw 'Signing password missing. Stop to preserve key.'}
 $sec=Get-Content -LiteralPath $pwFile | ConvertTo-SecureString
 $env:MISTHOS_KEY_PASS=[Net.NetworkCredential]::new('', $sec).Password
}
try{
 $apk=Join-Path $build 'MisthosAxias-6.0.0.apk'
 Run "$tools\apksigner.bat" @('sign','--ks',$ks,'--ks-key-alias','misthosaxias','--ks-pass','env:MISTHOS_KEY_PASS','--key-pass','env:MISTHOS_KEY_PASS','--out',$apk,"$build\aligned.apk")
 Run "$tools\apksigner.bat" @('verify','--verbose','--print-certs',$apk)
 Run "$tools\zipalign.exe" @('-c','4',$apk)
 Run "$tools\aapt2.exe" @('dump','badging',$apk)
 Get-Item $apk|Select-Object FullName,Length
 Get-FileHash -Algorithm SHA256 $apk
}finally{Remove-Item Env:MISTHOS_KEY_PASS -ErrorAction SilentlyContinue}
