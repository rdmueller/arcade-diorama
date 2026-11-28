// Testring für das IKEA-Glas (Flynn's-Arcade-Diorama)
// Ein Ring prüft drei Maße, bevor Sockel und Deckel gedruckt werden:
//   A) Innenlippe   -> passt in den offenen Glasrand (Innendurchmesser)
//   B) untere Stufe -> nimmt den offenen Glasrand auf (Außendurchmesser)
//   C) obere Stufe  -> passt über die Wulst am geschlossenen Ende (Deckel)
// Alle Maße in mm. Zum Anpassen nur die Parameter ändern.

glas_aussen_d = 140.0;  // offener Rand, außen
glas_innen_d  = 135.0;  // offener Rand, innen
wulst_d       = 141.0;  // Wulst am geschlossenen Ende
spiel         = 0.4;    // Luft je Seite (radial)

boden_h   = 0.8;        // Bodenstärke des Rings
stufe_h   = 3.0;        // Höhe von Innenlippe und unterer Stufe
wand_h    = 3.0;        // zusätzliche Höhe der oberen Stufe
lippe_b   = 2.0;        // Breite der Innenlippe
wand_b    = 2.0;        // Wandstärke außen

$fn = 240;

r_lippe_aussen = glas_innen_d / 2 - spiel;   // A
r_lippe_innen  = r_lippe_aussen - lippe_b;
r_stufe        = glas_aussen_d / 2 + spiel;  // B
r_wulst        = wulst_d / 2 + spiel;        // C
r_aussen       = r_wulst + wand_b;

rotate_extrude()
    polygon([
        [r_lippe_innen,  0],
        [r_aussen,       0],
        [r_aussen,       boden_h + stufe_h + wand_h],
        [r_wulst,        boden_h + stufe_h + wand_h],
        [r_wulst,        boden_h + stufe_h],
        [r_stufe,        boden_h + stufe_h],
        [r_stufe,        boden_h],
        [r_lippe_aussen, boden_h],
        [r_lippe_aussen, boden_h + stufe_h],
        [r_lippe_innen,  boden_h + stufe_h],
    ]);
