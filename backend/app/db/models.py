# This module defines the database models for the application.
# It includes tables for objects, keywords, in_refs, pt_refs, and principles.

from sqlalchemy import Table, Column, Integer, String, Text, Boolean, ForeignKey, DateTime, func, Enum as SqlEnum

from app.db.database import metadata
import enum


# definitions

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


# users
# Define the Python enum (so SQLAlchemy can emit a DB ENUM type)

class UserRole(enum.Enum):
    utilisateur   = "utilisateur"
    contributeur  = "contributeur"
    admin         = "admin"

users = Table(
    "users",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("first", String(100), nullable=False),
    Column("last", String(100), nullable=False),
    Column("email", String(255), nullable=False, unique=True, index=True),
    Column("password_hash", String(255), nullable=False),  # store your bcrypt/argon2 hashes
    Column(
        "role",
        SqlEnum(UserRole, name="user_role"),               # references DB ENUM
        nullable=False,
        server_default=UserRole.utilisateur.value
    ),
    Column("created_at", DateTime(timezone=True), server_default=func.now()),
    Column("metier", String(100), nullable=True),
    Column("verified", Boolean, nullable=False, default=False))

# Learning
# app/db/models.py

from sqlalchemy import (
    Table, Column, Integer, Text, Boolean,
    TIMESTAMP, func, MetaData
)


modules = Table(
    "modules",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("title", Text, nullable=False, unique=True),
    Column("description", Text, nullable=True),
    Column("is_restricted", Boolean, nullable=False, default=False),
    Column("folder_name", Text, nullable=False, unique=True),
    Column("created_at", TIMESTAMP, nullable=False, server_default=func.now()),
    Column("updated_at", TIMESTAMP, nullable=False,
           server_default=func.now(), onupdate=func.now()),
)

# app/db/models.py
from sqlalchemy import (
    Table, Column, Integer, ForeignKey, CheckConstraint, MetaData
)
# … existing tables …

module_prerequisites = Table(
    "module_prerequisites",
    metadata,
    Column(
        "module_id",
        Integer,
        ForeignKey("modules.id", ondelete="CASCADE"),
        primary_key=True
    ),
    Column(
        "required_module_id",
        Integer,
        ForeignKey("modules.id", ondelete="CASCADE"),
        primary_key=True
    ),
    # Prevent a module from being its own prerequisite
    CheckConstraint(
        "module_id <> required_module_id",
        name="ck_no_self_prerequisite"
    )
)

from sqlalchemy import (
    Table, Column, Integer, ForeignKey, CheckConstraint, MetaData
)

metadata = MetaData()

# … other table definitions …

module_metiers = Table(
    "module_metiers",
    metadata,
    Column(
        "module_id",
        Integer,
        ForeignKey("modules.id", ondelete="CASCADE"),
        primary_key=True
    ),
    Column(
        "metier_id",
        Integer,
        ForeignKey("metier.id", ondelete="CASCADE"),
        primary_key=True
    ),
    # Prevent duplicate or self‐assignment beyond the composite PK
    CheckConstraint(
        "module_id IS NOT NULL AND metier_id IS NOT NULL",
        name="ck_module_metier_not_null"
    )
)

# app/db/models.py

from sqlalchemy import Table, Column, Integer, Text, MetaData

metadata = MetaData()

# … existing table definitions …

metier = Table(
    "metier",
    metadata,
    Column(
        "id",
        Integer,
        primary_key=True,
        autoincrement=True
    ),
    Column(
        "name",
        Text,
        nullable=False,
        unique=True,
        comment="Human-readable métier name (e.g. 'Engineering', 'Design')"
    )
)

# ---- app/db/models.py ----
from sqlalchemy import (
    Table, Column, Integer, Text,
    ForeignKey, TIMESTAMP, func, MetaData
)

metadata = MetaData()

# … other table definitions …

user_assignments = Table(
    "user_assignments",
    metadata,
    Column(
        "id",
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="Surrogate PK for each submission"
    ),
    Column(
        "user_id",
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="ID of the submitting user"
    ),
    Column(
        "module_id",
        Integer,
        ForeignKey("modules.id", ondelete="CASCADE"),
        nullable=False,
        comment="ID of the module being submitted"
    ),
    Column(
        "file_path",
        Text,
        nullable=False,
        comment="Server‐side path to the uploaded file"
    ),
    Column(
        "submitted_at",
        TIMESTAMP,
        nullable=False,
        server_default=func.now(),
        comment="Timestamp when the file was uploaded"
    ),
)

# … above imports …
from sqlalchemy import (
    Table, Column, Integer, Enum, ForeignKey, TIMESTAMP, Text, MetaData
)

metadata = MetaData()

# … existing tables …

# Enum type for status: started, submitted, validated
progress_status = Enum(
    "started", "submitted", "validated",
    name="progress_status"
)

user_progress = Table(
    "user_progress",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("user_id", Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
    Column("module_id", Integer, ForeignKey("modules.id", ondelete="CASCADE"), nullable=False),
    Column("status", progress_status, nullable=False, server_default="started"),
    Column("submitted_at", TIMESTAMP, nullable=True),
    Column("validated_by", Integer, ForeignKey("users.id"), nullable=True),
    Column("date_of_validation", TIMESTAMP, nullable=True),
    Column("started_at", TIMESTAMP, nullable=True),

    # Optionally enforce unique per (user_id, module_id)
    # UniqueConstraint('user_id', 'module_id', name='uq_user_module_progress')
)
