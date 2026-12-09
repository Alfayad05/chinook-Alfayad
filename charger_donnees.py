import pandas as pd
from sqlalchemy import create_engine, text

from db import SessionLocal, engine
from modeles import Album, Artist, Base, Genre, InvoiceLine, Playlist, Track

# créer la base : URL sans nom de base
serveur = create_engine("mysql+pymysql://root:@localhost")
with serveur.begin() as connexion:
    connexion.execute(text("CREATE DATABASE IF NOT EXISTS chinook CHARACTER SET utf8mb4"))

# supprimer puis recréer les tables : on repart de zéro à chaque lancement
Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

artistes = pd.read_csv("data/artists.csv")
genres = pd.read_csv("data/genres.csv")
albums = pd.read_csv("data/albums.csv")
morceaux = pd.read_csv("data/tracks.csv")
playlists = pd.read_csv("data/playlists.csv")
factures = pd.read_csv("data/invoice_line.csv")
liens = pd.read_csv("data/playlist_track.csv")

morceaux["composer"] = morceaux["composer"].fillna("")

with SessionLocal() as session, session.begin():
    nb_lignes, nb_colonnes = artistes.shape
    for i in range(nb_lignes):
        session.add(Artist(artist_id=artistes["artist_id"][i], name=artistes["name"][i]))

    nb_lignes, nb_colonnes = genres.shape
    for i in range(nb_lignes):
        session.add(Genre(genre_id=genres["genre_id"][i], name=genres["name"][i]))

    nb_lignes, nb_colonnes = albums.shape
    for i in range(nb_lignes):
        session.add(Album(album_id=albums["album_id"][i], title=albums["title"][i],
                          artist_id=albums["artist_id"][i]))

    nb_lignes, nb_colonnes = morceaux.shape
    for i in range(nb_lignes):
        compositeur = morceaux["composer"][i]
        if compositeur == "":
            compositeur = None
        session.add(Track(track_id=morceaux["track_id"][i], name=morceaux["name"][i],
                          album_id=morceaux["album_id"][i], genre_id=morceaux["genre_id"][i],
                          composer=compositeur, milliseconds=morceaux["milliseconds"][i],
                          unit_price=morceaux["unit_price"][i]))

    nb_lignes, nb_colonnes = playlists.shape
    for i in range(nb_lignes):
        session.add(Playlist(playlist_id=playlists["playlist_id"][i], name=playlists["name"][i]))

    nb_lignes, nb_colonnes = factures.shape
    for i in range(nb_lignes):
        session.add(InvoiceLine(invoice_line_id=factures["invoice_line_id"][i],
                                invoice_id=factures["invoice_id"][i],
                                track_id=factures["track_id"][i],
                                unit_price=factures["unit_price"][i],
                                quantity=factures["quantity"][i]))

# playlists et morceaux sont maintenant dans la base : on les relie
with SessionLocal() as session, session.begin():
    nb_lignes, nb_colonnes = liens.shape
    for i in range(nb_lignes):
        playlist = session.get(Playlist, liens["playlist_id"][i])
        morceau = session.get(Track, liens["track_id"][i])
        playlist.tracks.append(morceau)

print("Données chargées dans la base chinook.")
