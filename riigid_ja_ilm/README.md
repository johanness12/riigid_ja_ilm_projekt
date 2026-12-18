# Riigid ja ilm: andmeanalüüs avalike API-de põhjal

## 1. Töö eesmärk

Töö eesmärk on uurida, kas suurema rahvastikutihedusega riikide pealinnades on kõrgem temperatuur. Selleks kogub programm andmeid kahest avalikust API-st, ühendab need ning analüüsib nendevahelist seost.

## 2. Uurimisküsimused

1. Milline on valitud riikide pealinnade keskmine hetketemperatuur?
2. Millises pealinnas on päringu tegemise hetkel kõige kõrgem ja kõige madalam temperatuur?
3. Kas rahvastikutiheduse ja pealinna temperatuuri vahel esineb seos?

## 3. Kasutatud API-d

- **REST Countries API v5**: https://restcountries.com/
  - Riigi nimi
  - Pealinn
  - Rahvaarv
  - Riigi pindala
- **Open-Meteo API**: https://open-meteo.com/
  - Geocoding API leiab pealinna koordinaadid.
  - Forecast API annab pealinna hetketemperatuuri.

REST Countries API v5 kasutamiseks on vaja API-võtit. Open-Meteo API-d ei vaja
API-võtit.

## 4. Andmete töötlemine ja ühendamine

REST Countries API-st saadakse riigi rahvaarv ja pindala. Nende põhjal arvutatakse rahvastikutihedus:

`rahvastikutihedus = rahvaarv / pindala`

Open-Meteo geokodeerimise API abil leitakse pealinna laius- ja pikkuskraad. Nende koordinaatide põhjal päritakse Open-Meteo ilma-API-st temperatuur.

Seejärel ühendatakse ühe riigi rahvastikuandmed ja pealinna ilmaandmed samasse andmereasse. Kombineeritud andmed salvestatakse faili `data.csv`.

## 5. Analüüsi tulemused

Programm arvutab automaatselt:
- pealinnade keskmise temperatuuri;
- kõige soojema ja kõige külmema pealinna;
- viie suurima rahvastikutihedusega riigi järjestuse;
- rahvastikutiheduse ja temperatuuri korrelatsioonikordaja.

Tulemused sõltuvad programmi käivitamise ajast, sest ilmaandmed on hetkeandmed. Käivita programm ning lisa siia terminalis kuvatud konkreetsed tulemused.

## 6. Diagrammid

- `diagram1.png`: valitud pealinnade hetketemperatuurid.
- `diagram2.png`: rahvastikutiheduse ja temperatuuri hajuvusdiagramm.

Diagrammid luuakse automaatselt programmi käivitamisel.

## 7. Järeldused

Täida see osa pärast programmi käivitamist, kasutades saadud tulemusi.

1. Keskmise temperatuuri põhjal saab kirjeldada valimisse kuulunud pealinnade ilmastikku päringu tegemise hetkel.
2. Kõige soojema ja kõige külmema pealinna võrdlus näitab, kui erinev võib temperatuur valitud riikides olla.
3. Korrelatsioonikordaja näitab, kas rahvastikutiheduse ja temperatuuri vahel esineb selles valimis positiivne, negatiivne või nõrk seos.

**Piirangud:** valim sisaldab ainult 15 valitud riiki ning kasutab pealinnade hetketemperatuuri, mitte pikaajalist kliima keskmist. Tulemusi mõjutavad aastaaeg, kellaaeg ja geograafiline asukoht. Korrelatsioon ei tähenda automaatselt põhjuslikku seost. Seetõttu ei saa selle väikese valimi põhjal teha järeldusi kõigi maailma riikide kohta.

## 8. Programmi käivitamine

Vajalik on Python 3 ja internetiühendus.

Ava terminal projekti kaustas ning paigalda teegid:

```bash
pip install -r requirements.txt
```

Loo REST Countries API konto aadressil https://restcountries.com/sign-up ning
määra API-võti PowerShellis:

```powershell
$env:REST_COUNTRIES_API_KEY = "SINU_API_VÕTI"
```

See keskkonnamuutuja kehtib avatud terminaliaknas. Ära lisa API-võtit
lähtekoodi ega jaga seda avalikult.

Käivita programm:

```bash
python main.py
```

Programm loob automaatselt:
- `data.csv`
- `diagram1.png`
- `diagram2.png`

## 9. Projekti failid

- `main.py` – programmi lähtekood
- `data.csv` – API-dest kogutud ja ühendatud andmed (tekib käivitamisel)
- `diagram1.png` – esimene diagramm (tekib käivitamisel)
- `diagram2.png` – teine diagramm (tekib käivitamisel)
- `README.md` – töö kirjeldus ja järeldused
- `requirements.txt` – vajalikud Pythoni teegid
