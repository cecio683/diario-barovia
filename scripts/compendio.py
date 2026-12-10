"""Genera personaggi.html e quest.html dai dati qui sotto.

Regola d'oro: solo quello che il gruppo sa, niente dal manuale.
Aggiorna i dati a ogni puntata e lancia: python scripts/compendio.py
Ogni voce ha "p": l'elenco dei numeri delle puntate in cui compare.
"""
import html
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
AGGIORNATO = "Aggiornato alla Puntata X"

# ---------------------------------------------------------------- personaggi
# stato: vivo | morto | non-morto | ignoto
PERSONAGGI = [
    ("Strahd e la sua ombra", [
        dict(n="Strahd", r="Signore di Barovia", s="non-morto", p=[6, 7, 8, 10],
             t="Un vampiro, a sentire i Custodi della Piuma: soffre la luce del sole e l'acqua corrente, ma domina "
               "gli elementi naturali. Ha invitato il gruppo a cena con una lettera lasciata su una carrozza nera, "
               "poi si è presentato tra i lupi sui Monti Balinok: vuole Ireena e la chiama Tatiana. Ha preso il "
               "controllo di Logan, ha morso Zane e si è preso una sberla da Ireena. Forse spia Zane con Scrutare. "
               "Secondo Van Richten non va mai affrontato nel suo castello."),
        dict(n="Tatiana", r="Il grande amore di Strahd", s="ignoto", p=[6, 7],
             t="Per i Vistani, la donna che Strahd ha amato più di ogni altra. È il nome con cui Strahd chiama Ireena."),
        dict(n="La sposa elfa", r="Elfa del crepuscolo", s="morto", p=[10],
             t="Divenne la sposa di Strahd. Il suo popolo la uccise per liberarla, e Strahd per vendetta sterminò le "
               "donne e i bambini degli elfi del crepuscolo. Van Richten vuole sapere cosa pensano i Vistani di suo fratello."),
    ]),
    ("Villaggio di Barovia", [
        dict(n="Ireena", r="Viaggia con il gruppo", s="vivo", p=[4, 5, 6, 7, 8, 9, 10],
             t="Sorella di Ismark, capelli ramati, morsa tre volte. Strahd la chiama Tatiana e lei gli ha tirato una "
               "sberla. Ha chiesto a Bastian di insegnarle la spada, e i due ora stanno insieme. A Vallaki qualcuno "
               "colleziona bambole identiche a lei. Teme che Izek sia suo fratello. Vuole andare a Krezk."),
        dict(n="Ismark", r="Fratello di Ireena", s="vivo", p=[4, 5],
             t="Ha chiesto al gruppo di portare Ireena a Vallaki. Graffiato da pipistrelli mentre sorvegliava una "
               "casa con i fratelli Alexei. Ha regalato al gruppo due tende."),
        dict(n="Il vecchio Borgomastro", r="Padre di Ismark e Ireena", s="morto", p=[4],
             t="Sepolto dal gruppo nel camposanto del villaggio."),
        dict(n="Padre Donavich", r="Prete del villaggio", s="vivo", p=[4, 5],
             t="Teneva nascosto sotto la chiesa il figlio diventato vampiro. Ha consigliato di portare Ireena "
               "all'abbazia di Santa Markovia, a Krezk."),
        dict(n="Doru", r="Figlio di padre Donavich", s="morto", p=[4, 5],
             t="Trasformato in vampiro, chiedeva cibo dal sottosuolo. Ucciso da Bastian su richiesta del padre."),
        dict(n="Bildrath e Parriwimple", r="Emporio", s="vivo", p=[4],
             t="Prezzi fuori portata. Bildrath ha ceduto mezza mappa; Parriwimple è il fratello gigante."),
        dict(n="Mary la Matta", r="Il singhiozzo", s="ignoto", p=[4],
             t="Ismark ha consigliato di parlarle per saperne di più sul pianto che si sente in paese."),
        dict(n="Lucian", r="Bambino", s="vivo", p=[5],
             t="Rapito dalla vecchina del carretto e liberato per quattro monete d'oro. I genitori sono schiavi dei suoi pasticcini."),
        dict(n="La vecchina del carretto", r="Rapitrice di bambini", s="vivo", p=[5],
             t="Forte come nessuna nonna, porta pasticcini che danno dipendenza. I bambini presi finiscono al "
               "mulino macina ossa. Dietro, si dice, ci sono delle streghe."),
    ]),
    ("Casa Durst", [
        dict(n="La bambinaia", r="Spettro", s="morto", p=[2],
             t="Violentata dai padroni, che poi la uccisero a coltellate. Aveva dato alla luce Walter, il bambino che manca."),
        dict(n="Rose e Thorn", r="Fantasmi bambini", s="morto", p=[2, 3],
             t="I figli dei Durst. Hanno posseduto Chirrut e Bastian, e Rose ha guidato il corpo di Floki fino alla loro bara."),
        dict(n="I Durst", r="Padroni di casa", s="morto", p=[2],
             t="Torturavano persone e veneravano un uomo alto, pallido, elegantissimo, con mantello e bastone, che alla fine li uccise."),
        dict(n="Lorghoth il Putrido", r="Cumulo strisciante", s="ignoto", p=[3],
             t="Il mucchio di rifiuti vivo sotto la casa, al centro della cantilena «qualcuno deve morire»."),
    ]),
    ("Vistani e terre selvagge", [
        dict(n="Madame Eva", r="Veggente delle Pozze di Tser", s="vivo", p=[4, 6, 8, 10],
             t="Aspettava il gruppo e ha letto le carte. Appare nei sogni di Floki: doma il caos o lasciati consumare. "
               "A Van Richten non piace affatto."),
        dict(n="I druidi di Yester Hill", r="Nemici", s="vivo", p=[5, 6, 7],
             t="Guardano la loro terra con arbusti animati e si travestono da lupi al servizio di Strahd. Floki ne ha bruciato uno, Zane ne ha ucciso un altro."),
        dict(n="Franz Goza", r="Capo dei Toranescu esiliati", s="vivo", p=[8],
             t="Lupo mannaro, ha fatto buttare la spada d'argento nel fuoco. Cerca Emil."),
        dict(n="Emil", r="Lupo mannaro scomparso", s="ignoto", p=[8],
             t="Franz lo cerca; sua moglie è prigioniera del branco di Kiril."),
        dict(n="Kiril", r="Capo dell'altra fazione dei lupi", s="vivo", p=[8],
             t="Il suo branco prende i bambini e li fa combattere finché ne resta uno, che entra nel branco. I lupi fedeli a Strahd stanno a ovest, in fondo alle montagne."),
        dict(n="Baratok", r="Il mago ribelle", s="ignoto", p=[4],
             t="Si ribellò a Strahd e fece una brutta fine alle cascate di Tser. Il suo fantasma vivrebbe sui monti che portano il suo nome."),
        dict(n="Il mago folle", r="Avvistato da molti", s="vivo", p=[6, 10],
             t="Forse è lui l'alleato che Eva ha predetto a Floki: un mago dalla mente a pezzi ma dagli incantesimi potenti. Per raggiungerlo, il lago va attraversato in barca, mai aggirato."),
        dict(n="Argynvost", r="Il drago", s="ignoto", p=[10],
             t="Fuori Vallaki sorge la sua villa, piena di cavalieri."),
    ]),
    ("Vallaki", [
        dict(n="Vargas Vallakovich", r="Il Borgomastro", s="vivo", p=[8, 9, 10],
             t="A Vallaki si deve essere felici per decreto: l'infelicità dolosa si paga cara. Vuole morta Lady Wachter, "
               "ma non alla luce del sole, altrimenti dovrà impiccare il gruppo. Ha dato al gruppo una camera con uno specchio magico."),
        dict(n="Lydia Petrovna", r="Moglie del Borgomastro", s="vivo", p=[9, 10],
             t="Ha consigliato Blinsky. Le sue iniziali, LP, sono ricamate sull'abito da sposa nella camera dello specchio."),
        dict(n="Victor", r="Figlio del Borgomastro", s="vivo", p=[10],
             t="Ha rifiutato Stella Wachter. Chiuso in camera; dalle sue finestre si è visto un bagliore blu."),
        dict(n="Izek Strazni", r="Braccio destro del Borgomastro", s="vivo", p=[8, 9, 10],
             t="Gigantesco, con l'ascia. Ha fracassato il cranio a un contadino davanti al gruppo. Ha fissato Ireena "
               "come un fantasma. Da piccolo si perse nel bosco. Cliente di Blinsky."),
        dict(n="Lady Fiona Wachter", r="Rivale del Borgomastro", s="vivo", p=[9, 10],
             t="Il bersaglio della missione del Borgomastro. Secondo il vecchio del vicolo serve Strahd, guida una setta "
               "di incappucciati e dorme da tre anni con il marito morto. Per Van Richten è una pedina di Strahd. Tiene con sé uno strano animaletto."),
        dict(n="Stella Wachter", r="Figlia di Lady Wachter", s="vivo", p=[10],
             t="Impazzita dopo il rifiuto di Victor, la madre la tiene rinchiusa in casa."),
        dict(n="I fratelli Wachter", r="Figli di Lady Wachter", s="vivo", p=[10],
             t="Due ubriaconi, di casa alla Locanda dell'Acqua Blu. Hanno invitato Logan al loro tavolo."),
        dict(n="Larnak", r="Spia di Lady Wachter", s="morto", p=[9, 10],
             t="Il vecchio che seguiva il gruppo. Ha venduto informazioni per cento monete, poi ha provato a ricattarlo. Strangolato da Logan e bruciato da Floki."),
        dict(n="Rictavio · Rudolph van Richten", r="Cacciatore di vampiri", s="vivo", p=[8, 10],
             t="Si spaccia per un mezzelfo bardo venuto da Waterdeep, con un carro che nasconde una tigre dai denti a "
               "sciabola. Ha un anello che protegge la mente e uno da prestare. Per uccidere Strahd servono la Spada del "
               "Sole e un amuleto. Nessuno deve sapere che è qui."),
        dict(n="Ezmeralda d'Avenir", r="Protetta di Van Richten", s="ignoto", p=[10],
             t="Guerriera che vuole la testa di Strahd. Van Richten teme sia entrata nel castello."),
        dict(n="Urwin e Danika Martikov", r="Locanda dell'Acqua Blu", s="vivo", p=[9, 10],
             t="Si trasformano in corvi e seguono il gruppo da quando è a Barovia. Fanno parte dei Custodi della Piuma, che vogliono liberare la terra da Strahd."),
        dict(n="Il padre di Urwin", r="La vigna", s="ignoto", p=[10],
             t="La famiglia che gestisce la vigna non ha sue notizie da un po'."),
        dict(n="Padre Lucian Petrovich", r="Chiesa di Sant'Andral", s="vivo", p=[8, 9],
             t="Le ossa del santo erano state rubate; il gruppo le ha riportate e la chiesa è tornata protetta."),
        dict(n="Milivoj e Yeska", r="Il giardiniere e il chierichetto", s="vivo", p=[8],
             t="Yeska sapeva delle ossa, Milivoj ha venduto l'informazione al becchino per sfamare i fratelli."),
        dict(n="Henrik van der Voort", r="Il becchino", s="morto", p=[8, 9],
             t="Ha rubato le ossa su commissione e nascondeva progenie vampiriche nelle casse. Il suo cadavere è stato portato verso nord."),
        dict(n="Vasili von Holtz", r="Il committente", s="ignoto", p=[8, 9],
             t="Ha commissionato il furto delle ossa. «Abbiate paura dei servi di Vasili». Cliente di Blinsky."),
        dict(n="Blinsky", r="Il giocattolaio", s="vivo", p=[9, 10],
             t="Tra i suoi clienti abituali Strahd, Izek e Vasili. Ha una bambola identica a Ireena."),
        dict(n="Villemina e Udo", r="Madre e figlio", s="vivo", p=[8],
             t="Villemina prega per il figlio Udo, imprigionato dal Borgomastro."),
    ]),
]

# ---------------------------------------------------------------- quest
QUEST = [
    ("Incarichi aperti", [
        dict(n="Ireena al sicuro", da="Ismark", p=[4, 9],
             t="Portarla a Vallaki: fatto. Ma lei non vuole restare e vuole andare a Krezk, dove padre Donavich consigliava l'abbazia di Santa Markovia."),
        dict(n="Lady Wachter", da="Il Borgomastro", p=[10],
             t="Ucciderla, ma mai alla luce del sole. Van Richten lo sconsiglia: è una pedina di Strahd. Logan propone di "
               "uccidere invece il Borgomastro e far ricadere la colpa su di lei. Il vecchio del vicolo suggeriva di invitarla di notte, in segreto."),
        dict(n="Il maggiordomo e il cuoco", da="Il Borgomastro", p=[9],
             t="Spariti da qualche giorno. Ritrovarli era il patto per riavere le armi."),
        dict(n="Lo specchio", da="Il Borgomastro", p=[9, 10],
             t="Il gruppo si è offerto di studiarlo. Le scritte compaiono e scompaiono; evocano un assassino legato a chi lo chiama. Floki ne è attratto."),
        dict(n="Ezmeralda d'Avenir", da="Van Richten", p=[10], t="Proteggerla. Forse è già nel castello."),
        dict(n="Gli elfi del crepuscolo", da="Van Richten", p=[10],
             t="Chiedere ai Vistani degli elfi del crepuscolo e di cosa pensano del fratello della donna uccisa."),
        dict(n="Il segreto di Van Richten", da="Van Richten", p=[10], t="Non ostacolarlo, e che Strahd non sappia che è a Vallaki."),
        dict(n="La vigna", da="I Martikov", p=[10], t="Andare a vedere cosa è successo al padre di Urwin. È molto lontano."),
        dict(n="Emil", da="Franz Goza", p=[8], t="Se lo trovate, portatelo alla tana a ovest."),
    ]),
    ("Per uccidere Strahd", [
        dict(n="La Spada del Sole e l'amuleto", da="Van Richten", p=[10],
             t="Le due armi che servono. Secondo Van Richten, Chirrut dovrebbe sapere dove si trova l'amuleto."),
        dict(n="Le carte di Madame Eva", da="Madame Eva", p=[6],
             t="Il passato: una bambina scomparsa ha la chiave del tesoro. Il simbolo sacro di ardente speranza: in un "
               "mulino solitario accanto a uno strapiombo. La spada di luce solare: in un giardino innevato sorvegliato "
               "da uno spaventapasseri, guardate il guardiano. L'alleato: un mago dalla mente a pezzi. Il nemico: guardate la tomba della madre."),
        dict(n="Come si combatte", da="Custodi della Piuma e Van Richten", p=[10],
             t="Luce del sole e acqua corrente, come le cascate. Mai nel suo castello."),
    ]),
    ("Fili personali", [
        dict(n="Il cimelio dei Wick", da="Chirrut", p=[8, 10],
             t="Il motivo del viaggio. In sogno Chirrut vede lo scrigno del padre, il servetto che lo ruba e lo nasconde "
               "in cima a un mulino, e una vecchietta che ride."),
        dict(n="Il caos di Floki", da="Floki", p=[3, 8, 10],
             t="Tornato dalla morte con gli occhi neri. Eva in sogno: trova il tomo e metti ordine al caos, o lascialo andare."),
        dict(n="Il lupo nero", da="Logan", p=[8], t="Nei sogni corre con un grosso lupo nero e i druidi si inchinano a lui."),
        dict(n="Il frate con le ali", da="Bastian", p=[8], t="In sogno una spada di luce, un'orda che lo seppellisce e un frate con ali di luce dentro un'abbazia."),
        dict(n="L'occhio di Strahd", da="Zane", p=[7, 8, 10],
             t="Dopo il morso, Strahd potrebbe spiarlo con Scrutare: Zane ha sognato la locanda prima di entrarci."),
    ]),
    ("Misteri", [
        dict(n="Chi bussa alla porta?", p=[10], t="L'ultima scena della puntata X."),
        dict(n="Il volto sulla forca", p=[5], t="Al bivio per Tser Chirrut ha visto il proprio volto sull'impiccato."),
        dict(n="Le bambole di Ireena", p=[9], t="Una stanza intera dal Borgomastro, e una da Blinsky."),
        dict(n="Izek", p=[9], t="Perso nel bosco da piccolo; Ireena teme sia suo fratello."),
        dict(n="Il bagliore blu", p=[10], t="Dalle finestre di Victor."),
        dict(n="Il mulino macina ossa", p=[5, 6, 7], t="Dove finiscono i bambini della vecchina. I Vistani dicono di starne lontani; Eva vi colloca il simbolo sacro."),
        dict(n="Il cubo di metallo", p=[5], t="Raccolto da Zane vicino a un ponte."),
        dict(n="La setta degli incappucciati", p=[9, 10], t="Un club del libro e un ritrovo del culto del diavolo."),
    ]),
    ("Concluse", [
        dict(n="Uscire dalla Casa Durst", p=[3], t="Fatto, a fatica."),
        dict(n="Il funerale del Borgomastro di Barovia", p=[4], t="Sepolto nel camposanto."),
        dict(n="Doru", p=[5], t="Ucciso da Bastian, su richiesta del padre."),
        dict(n="Lucian", p=[5], t="Liberato dalla vecchina per quattro monete."),
        dict(n="Le ossa di Sant'Andral", p=[8, 9], t="Riportate in chiesa: Sant'Andral è di nuovo protetta."),
    ]),
]

# ---------------------------------------------------------------- html
ROM = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV",
       "XV", "XVI", "XVII", "XVIII", "XIX", "XX"]
STATO = {"vivo": "vivo", "morto": "morto", "non-morto": "non morto", "ignoto": "sorte ignota"}
e = html.escape


def rif(p):
    return " ".join(f'<a href="puntata-{n:02d}.html">{ROM[n]}</a>' for n in p)


def pagina(titolo, intro, corpo):
    return f'''<!doctype html>
<html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titolo)} · Diario di Barovia</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IM+Fell+English:ital@0;1&family=IM+Fell+English+SC&family=UnifrakturMaguntia&family=Spectral:ital,wght@0,400;0,600;1,400&display=swap">
<link rel="stylesheet" href="css/stile.css">
</head><body>
<div class="wrap">
  <div class="topbar"><a href="index.html">← Diario di Barovia</a><span>{AGGIORNATO}</span></div>
  <header class="comp-head"><h1>{e(titolo)}</h1><p class="sub">{e(intro)}</p></header>
{corpo}
  <footer>Solo quello che la compagnia sa. Niente di più.</footer>
</div>
</body></html>
'''


def personaggi():
    out = []
    for gruppo, voci in PERSONAGGI:
        out.append(f'  <section class="comp"><h2>{e(gruppo)}</h2>\n    <div class="schede">')
        for v in voci:
            out.append(
                f'      <article class="scheda {v["s"]}"><h3>{e(v["n"])}</h3>'
                f'<div class="ruolo">{e(v["r"])} · <span class="stato">{STATO[v["s"]]}</span></div>'
                f'<p>{e(v["t"])}</p><div class="rif">Puntate {rif(v["p"])}</div></article>')
        out.append('    </div></section>')
    return pagina("Personaggi", "Chi la compagnia ha incontrato nella nebbia, e cosa ne sa.", "\n".join(out))


def quest():
    out = []
    for gruppo, voci in QUEST:
        cls = " chiuse" if gruppo == "Concluse" else ""
        out.append(f'  <section class="comp{cls}"><h2>{e(gruppo)}</h2>\n    <ul class="quest">')
        for v in voci:
            da = f'<span class="da">{e(v["da"])}</span>' if v.get("da") else ""
            out.append(f'      <li><h3>{e(v["n"])}</h3>{da}<p>{e(v["t"])}</p><div class="rif">Puntate {rif(v["p"])}</div></li>')
        out.append('    </ul></section>')
    return pagina("Quest e misteri", "Promesse fatte, indizi raccolti, domande senza risposta.", "\n".join(out))


(RADICE / "personaggi.html").write_text(personaggi(), encoding="utf-8")
(RADICE / "quest.html").write_text(quest(), encoding="utf-8")
print("personaggi.html e quest.html aggiornati")
