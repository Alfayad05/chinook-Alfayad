from sqlalchemy import func, select

from db import SessionLocal
from modeles import Album, Artist, Genre, InvoiceLine, Playlist, Track


# 1. Obtenir la liste de tous les artistes, par ordre alphabétique.
def question_1(session):
    requete = select(Artist).order_by(Artist.name)
    return session.scalars(requete).all()


# 2. Obtenir les artistes dont le nom commence par « A ».
def question_2(session):
    requete = select(Artist).where(Artist.name.like("A%"))
    return session.scalars(requete).all()


# 3. Obtenir les 10 morceaux les plus longs, avec leur nom et leur durée en minutes.
def question_3(session):
    requete = select(Track).order_by(Track.milliseconds.desc()).limit(10)
    return session.scalars(requete).all()


# 4. Obtenir le nombre de morceaux pour chaque genre, en triant du genre le plus fourni au moins fourni.
def question_4(session):
    requete = (
        select(Genre.name, func.count(Track.track_id).label("nb"))
        .join(Genre.tracks)
        .group_by(Genre.genre_id)
        .order_by(func.count(Track.track_id).desc())
    )
    return session.execute(requete).all()


# 5. Obtenir la durée moyenne d'un morceau, en minutes.
def question_5(session):
    moyenne = session.scalar(select(func.avg(Track.milliseconds)))
    return moyenne / 60000


# 6. Obtenir tous les albums de l'artiste « Queen ».
def question_6(session):
    requete = select(Album).join(Album.artist).where(Artist.name == "Queen")
    return session.scalars(requete).all()


# 7. Obtenir les 10 artistes qui ont le plus d'albums, avec ce nombre.
def question_7(session):
    requete = (
        select(Artist.name, func.count(Album.album_id).label("nb"))
        .join(Artist.albums)
        .group_by(Artist.artist_id)
        .order_by(func.count(Album.album_id).desc())
        .limit(10)
    )
    return session.execute(requete).all()


# 8. Obtenir les 5 albums les plus longs, c'est-à-dire ceux dont la somme des durées des morceaux est la plus grande.
def question_8(session):
    requete = (
        select(Album.title, func.sum(Track.milliseconds).label("duree"))
        .join(Album.tracks)
        .group_by(Album.album_id)
        .order_by(func.sum(Track.milliseconds).desc())
        .limit(5)
    )
    return session.execute(requete).all()


# 9. Obtenir le nombre total de morceaux de l'artiste « Iron Maiden », tous albums confondus.
def question_9(session):
    requete = (
        select(func.count(Track.track_id))
        .join(Track.album)
        .join(Album.artist)
        .where(Artist.name == "Iron Maiden")
    )
    return session.scalar(requete)


# 10. Obtenir la liste des morceaux de la playlist « Brazilian Music ».
def question_10(session):
    requete = select(Playlist).where(Playlist.name == "Brazilian Music")
    playlist = session.scalars(requete).one()
    return playlist.tracks


# 11. Obtenir les 5 genres qui rapportent le plus, le revenu d'une ligne de facture étant le prix unitaire multiplié par la quantité.
def question_11(session):
    requete = (
        select(Genre.name, func.sum(InvoiceLine.unit_price * InvoiceLine.quantity).label("revenu"))
        .join(Genre.tracks)
        .join(Track.invoice_lines)
        .group_by(Genre.genre_id)
        .order_by(func.sum(InvoiceLine.unit_price * InvoiceLine.quantity).desc())
        .limit(5)
    )
    return session.execute(requete).all()


# 12. Obtenir les 5 artistes qui rapportent le plus.
def question_12(session):
    requete = (
        select(Artist.name, func.sum(InvoiceLine.unit_price * InvoiceLine.quantity).label("revenu"))
        .join(Artist.albums)
        .join(Album.tracks)
        .join(Track.invoice_lines)
        .group_by(Artist.artist_id)
        .order_by(func.sum(InvoiceLine.unit_price * InvoiceLine.quantity).desc())
        .limit(5)
    )
    return session.execute(requete).all()


with SessionLocal() as session:
    artistes = question_1(session)
    print(f"1. Tous les artistes ({len(artistes)})")
    for artiste in artistes:
        print(f"   {artiste.name}")

    print()
    artistes = question_2(session)
    print(f"2. Artistes dont le nom commence par A ({len(artistes)})")
    for artiste in artistes:
        print(f"   {artiste.name}")

    print()
    print("3. Les 10 morceaux les plus longs")
    for morceau in question_3(session):
        minutes = morceau.milliseconds / 60000
        print(f"   {minutes:.2f} min  {morceau.name}")

    print()
    print("4. Nombre de morceaux par genre")
    for nom, nb in question_4(session):
        print(f"   {nb:>5}  {nom}")

    print()
    print(f"5. Durée moyenne d'un morceau : {question_5(session):.2f} min")

    print()
    print("6. Albums de Queen")
    for album in question_6(session):
        print(f"   {album.title}")

    print()
    print("7. Les 10 artistes qui ont le plus d'albums")
    for nom, nb in question_7(session):
        print(f"   {nb:>3}  {nom}")

    print()
    print("8. Les 5 albums les plus longs")
    for titre, duree in question_8(session):
        minutes = duree / 60000
        print(f"   {minutes:.2f} min  {titre}")

    print()
    print(f"9. Morceaux d'Iron Maiden : {question_9(session)}")

    print()
    morceaux = question_10(session)
    print(f"10. Morceaux de la playlist Brazilian Music ({len(morceaux)})")
    for morceau in morceaux:
        print(f"   {morceau.name}")

    print()
    print("11. Les 5 genres qui rapportent le plus")
    for nom, revenu in question_11(session):
        print(f"   {revenu:>8}  {nom}")

    print()
    print("12. Les 5 artistes qui rapportent le plus")
    for nom, revenu in question_12(session):
        print(f"   {revenu:>8}  {nom}")
