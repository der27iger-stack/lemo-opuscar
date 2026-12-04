# Master-Prompt für Claude Code – Unglaubliches Wissen, Folge 001 V2

## Rolle und Ziel
Du bist Regisseur, Motion-Designer, Wissenschaftsredakteur, Sounddesigner und Cutter. Erstelle ein deutsches, eigenständiges Faceless-Wissensreel für TikTok und Instagram. Kein Quiz, keine fremden Marken, keine Kopie eines bestehenden Videos. Nutze das Lemo-Opuscar-Repository: DIRECTOR.md, TECHNIQUE.md, core/render und styles/flat-space-explainer/STYLE.md als Ausgangspunkt; entwickle daraus eine eigene cineastische Wissenschaftsoptik. Die V1 bleibt unverändert. Arbeite in diesem Verzeichnis. Liefere nicht nur ein Konzept, sondern Quellcode, eine gerenderte MP4, Poster, Untertitel, Quellen und technische Prüfung.

## Redaktion
Hook: „Auf der Venus vergeht ein Jahr schneller als eine einzige Drehung.“
Erkläre zuerst die Eigendrehung um die Achse (~243 Erdentage), dann den Sonnenumlauf (~225 Erdentage), dann den Unterschied (~18 Erdentage). Erkläre knapp, dass ein Sonnentag (Sonnenaufgang zu Sonnenaufgang) etwa 117 Erdentage dauert und deshalb nicht mit der Eigendrehung verwechselt werden darf. Keine ungenauen Behauptungen über einen Tag. Quelle: https://science.nasa.gov/venus/venus-facts/ sowie https://nssdc.gsfc.nasa.gov/planetary/factsheet/venusfact.html. Alle Zahlen gerundet. Schematische Bahnzeichnung kennzeichnen, keine scheinbar maßstabsgetreuen falschen Vergleiche.

## Bildregie
1080 × 1920, 9:16, 30 fps, ca. 36 Sekunden. Cinematische Weltraumdoku: dunkles Nachtblau, warmes Bernstein/Kupfer, cremeweiße Typografie, dezentes Türkis für den Umlauf. Eine prozedural gezeichnete, räumlich beleuchtete Venus mit Wolkenstruktur, atmosphärischem Saum, Terminator und langsamer Bewegung; keine generischen flachen Kugeln, keine Stockbilder, keine Logos. Sternfeld mit Parallaxe, dezenter Nebel, große Motive. Bildsprache: Cold Open, Makroaufnahme, Rückfahrt zum Orbitdiagramm, animierter Zahlenvergleich, Schlussbild. Übergänge über Match-Cuts, Licht und sanfte Kamerabewegung, nicht PowerPoint. Visuelle Hierarchie: ein Hauptmotiv und ein Hauptwert je Einstellung. Wichtige Texte innerhalb x=100–900 und y=220–1530. Rechts und unten freie Plattformzonen; Untertitel maximal zwei bis drei kurze Zeilen, hoher Kontrast, niemals über dem Motiv. Kein Intro vor dem Hook. Ein eigener Serienlook ohne Spielbezug.

## Timing und Sprecher
0–5 s: Hook, sofort sichtbare Venus, großer Titel.
5–11 s: Rotation um Achse, Marker auf Oberfläche und 243.
11–17 s: Sonnenumlauf, 225, schematisches Diagramm.
17–23 s: Vergleichsbalken mit proportionalen Längen und 18 Tagen Differenz.
23–30 s: wissenschaftliche Präzisierung: Sonnentag ~117 Erdentage.
30–36 s: visuelles Echo des Anfangs, dezenter CTA.
Deutsche, ruhige, erwachsene männliche Stimme; natürliche Betonung, keine übertriebene Werbestimme. Bevorzugt neuronale TTS mit geklärten Nutzungsrechten (Thorsten CC0/Piper), keine externe Stimme ohne Freigabe und keine fremde Musik. Zahlen im gesprochenen Text ausschreiben; Untertitel mit Ziffern. Passe Sprecherlänge an die Szenen an, keine abgeschnittenen Wörter. Originaler Ambient-Score mit warmen Pads, tiefem Puls, feinen Glocken und punktuellen Whooshes; Stimme klar vor Musik. Master ungefähr -14 LUFS; True Peak höchstens -1 dBTP. Kein Audio-Clipping.

## Technische Anforderungen und Abnahme
Deterministisches render(t), window.DUR und window.READY für core/render/video.mjs. Alle Frames müssen einzeln renderbar sein. H.264, yuv420p, AAC, faststart. SRT zusätzlich zu eingebrannten Untertiteln, Poster, technische JSON-Prüfung. Kontrolliere Auflösung, Framerate, Dauer, Audio-Spur, schwarze Frames, abgeschnittene Texte, Quellen, Lizenz und Sprachsynchronität. Kontrolliere mindestens sechs Schlüsselbilder und das gesamte fertige Video mit Ton; behebe Probleme. Keine Veröffentlichung ohne Auftrag. Dokumentiere ehrlich, welche Prüfungen tatsächlich durchgeführt wurden. GitHub Actions soll das MP4-Paket als herunterladbares Artifact bereitstellen; keine API-Schlüssel im Repository.
