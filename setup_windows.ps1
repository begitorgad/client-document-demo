Write-Host "Installation d'Ollama..."
irm https://ollama.com/install.ps1 | iex

Write-Host "Téléchargement du modèle Mistral..."
ollama pull mistral

Write-Host "Installation terminée."
Write-Host "Vous pouvez maintenant lancer AnalyseDocumentaire.exe"
pause
