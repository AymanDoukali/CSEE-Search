# This module defines the database models for the application.
# It includes tables for objects, keywords, in_refs, pt_refs, and principles.

from sqlalchemy import Table, Column, Integer, Text, Boolean, ForeignKey
from .database import metadata

objets = Table(
    "objets",
    metadata,
    Column("id_objet",  Integer, primary_key=True, autoincrement=True),
    Column("objet",     Text,    nullable=False, unique=True),
    Column("definition",Text,    nullable=False),
    Column("dossier",   Boolean, nullable=False, default=False),
)

mots_cles = Table(
    "mots_cles",
    metadata,
    Column("id_mot_cle", Integer, primary_key=True, autoincrement=True),
    Column("mot_cle",    Text,    nullable=False),
    Column("id_objet",   Integer, ForeignKey("objets.id_objet", ondelete="CASCADE"), nullable=False),
)

in_refs = Table(
    "in_refs",
    metadata,
    Column("id_in_ref", Integer, primary_key=True, autoincrement=True),
    Column("in_ref",    Text,    nullable=False),
    Column("id_objet",  Integer, ForeignKey("objets.id_objet", ondelete="CASCADE"), nullable=False),
)

pt_refs = Table(
    "pt_refs",
    metadata,
    Column("id_pt_ref", Integer, primary_key=True, autoincrement=True),
    Column("pt_ref",    Text,    nullable=False),
    Column("id_objet",  Integer, ForeignKey("objets.id_objet", ondelete="CASCADE"), nullable=False),
)

principes = Table(
    "principes",
    metadata,
    Column("id_principe_ref", Integer, primary_key=True, autoincrement=True),
    Column("principe_ref",    Text,    nullable=False),
    Column("id_objet",        Integer, ForeignKey("objets.id_objet", ondelete="CASCADE"), nullable=False),
)
