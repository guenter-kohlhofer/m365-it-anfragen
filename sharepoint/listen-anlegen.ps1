<#
  Legt die SharePoint-Listen „IT-Anfragen“ und „Genehmiger“ an.

  STATUS: ENTWURF, noch nicht gegen einen echten Tenant gelaufen.
  Voraussetzung: PowerShell 7 und das Modul PnP.PowerShell
      Install-Module PnP.PowerShell -Scope CurrentUser
  Seit 2024 braucht PnP.PowerShell eine eigene App-Registrierung im Tenant:
      Register-PnPEntraIDAppForInteractiveLogin -ApplicationName "PnP IT-Anfragen" -Tenant TENANT.onmicrosoft.com
  Aufruf:
      ./listen-anlegen.ps1 -SiteUrl https://TENANT.sharepoint.com/sites/IT -ClientId <App-ID>
#>
param(
    [Parameter(Mandatory)] [string] $SiteUrl,
    [Parameter(Mandatory)] [string] $ClientId
)
$ErrorActionPreference = "Stop"
Connect-PnPOnline -Url $SiteUrl -Interactive -ClientId $ClientId

function Neue-Liste($Titel) {
    if (Get-PnPList -Identity $Titel -ErrorAction SilentlyContinue) {
        Write-Host "Liste '$Titel' gibt es schon, wird nicht verändert."
        return $false
    }
    New-PnPList -Title $Titel -Template GenericList -OnQuickLaunch | Out-Null
    Write-Host "Liste '$Titel' angelegt."
    return $true
}

if (Neue-Liste "IT-Anfragen") {
    $l = "IT-Anfragen"
    Add-PnPField -List $l -DisplayName "Kategorie" -InternalName "Kategorie" -Type Choice -AddToDefaultView `
        -Choices "Hardware","Software","Zugang & Konto","Netzwerk & WLAN","Drucker","Neuanschaffung","Sonstiges" | Out-Null
    Add-PnPField -List $l -DisplayName "Dringlichkeit" -InternalName "Dringlichkeit" -Type Choice -AddToDefaultView `
        -Choices "Niedrig","Normal","Hoch","Kritisch" | Out-Null
    Add-PnPField -List $l -DisplayName "Status" -InternalName "Status" -Type Choice -AddToDefaultView `
        -Choices "Neu","Manuelle Prüfung","Genehmigung ausstehend","Genehmigt","Abgelehnt","In Bearbeitung","Erledigt" | Out-Null
    Add-PnPField -List $l -DisplayName "Zusammenfassung" -InternalName "Zusammenfassung" -Type Note -AddToDefaultView | Out-Null
    Add-PnPField -List $l -DisplayName "Beschreibung" -InternalName "Beschreibung" -Type Note | Out-Null
    Add-PnPField -List $l -DisplayName "Antragsteller" -InternalName "Antragsteller" -Type User -AddToDefaultView | Out-Null
    Add-PnPField -List $l -DisplayName "Abteilung" -InternalName "Abteilung" -Type Choice `
        -Choices "Verwaltung","Montage","Planung","Lager" | Out-Null
    Add-PnPField -List $l -DisplayName "Genehmigung nötig" -InternalName "GenehmigungNoetig" -Type Boolean | Out-Null
    Add-PnPField -List $l -DisplayName "Quelle der Einordnung" -InternalName "Quelle" -Type Choice `
        -Choices "KI","Regeln","Mensch" | Out-Null
}

if (Neue-Liste "Genehmiger") {
    Add-PnPField -List "Genehmiger" -DisplayName "Abteilung" -InternalName "Abteilung" -Type Text -AddToDefaultView | Out-Null
    Add-PnPField -List "Genehmiger" -DisplayName "Genehmiger" -InternalName "Genehmiger" -Type User -AddToDefaultView | Out-Null
    Write-Host "Bitte in 'Genehmiger' je Abteilung eine Zeile mit der Leitung eintragen."
}

Write-Host "Fertig. Dieses Skript löscht und überschreibt nichts."
