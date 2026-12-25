"""Run metadata and note lookups on a synthetic, disposable library."""
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

script = Path(__file__).with_name("reference.py")
with tempfile.TemporaryDirectory() as folder:
    db = sqlite3.connect(Path(folder) / "zotero.sqlite")
    db.executescript("""
    CREATE TABLE libraries(libraryID, type);
    CREATE TABLE items(itemID, libraryID, key);
    CREATE TABLE deletedItems(itemID);
    CREATE TABLE itemData(itemID, fieldID, valueID);
    CREATE TABLE itemDataValues(valueID, value);
    CREATE TABLE fields(fieldID, fieldName);
    CREATE TABLE creators(creatorID, firstName, lastName);
    CREATE TABLE creatorTypes(creatorTypeID, creatorType);
    CREATE TABLE itemCreators(itemID, creatorID, creatorTypeID, orderIndex);
    CREATE TABLE itemAttachments(itemID, parentItemID, contentType, path);
    CREATE TABLE itemAnnotations(itemID, parentItemID, text, comment, pageLabel);
    CREATE TABLE itemNotes(itemID, parentItemID, note);
    INSERT INTO libraries VALUES (1,'user');
    INSERT INTO items VALUES (1,1,'EXAMPLE1'),(2,1,'EXAMPLE2'),(3,1,'EXAMPLE3'),(4,1,'EXAMPLE4');
    INSERT INTO fields VALUES (1,'title');
    INSERT INTO itemData VALUES (1,1,1);
    INSERT INTO itemDataValues VALUES (1,'Demo only - Policy mix');
    INSERT INTO itemAttachments VALUES (2,1,'application/pdf','storage:demo.pdf');
    INSERT INTO itemNotes VALUES (3,1,'<p>Check the sample.</p>');
    INSERT INTO itemAnnotations VALUES (4,2,'Demo highlight','Check city codes','7');
    """)
    db.close()
    env = dict(os.environ, ZOTERO_STORAGE=str(Path(folder) / "storage"))
    for args in [["lookup","policy mix"],["notes","--key","EXAMPLE1"]]:
        subprocess.run([sys.executable, str(script), *args], env=env, check=True)
